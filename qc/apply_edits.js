// Apply an annotation edit spec (JSON) to a CVAT for video 1.1 XML.
// Usage: node qc/apply_edits.js <edits.json> <out.xml> <log.csv>
// Geometry is copied unchanged; the script only merges tracks, relabels,
// rewrites attributes and drops deleted tracks.
'use strict';
const fs = require('fs');
const path = require('path');

const [, , specPath, outPath, logPath] = process.argv;
if (!specPath || !outPath || !logPath) {
  console.error('usage: node qc/apply_edits.js <edits.json> <out.xml> <log.csv>');
  process.exit(2);
}
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const root = path.resolve(path.dirname(specPath), '..', '..');
const xml = fs.readFileSync(path.join(root, spec.base), 'utf8');

const headEnd = xml.indexOf('  <track ');
const head = xml.slice(0, headEnd);
const tail = '</annotations>\n';

// Parse tracks.
const tracks = new Map();
const trackRe = /<track id="(\d+)" label="(\w+)"[^>]*>([\s\S]*?)<\/track>/g;
let m;
while ((m = trackRe.exec(xml))) {
  const id = +m[1];
  const shapes = [];
  const shRe = /<(box|polyline|polygon) ([^>]*?)>([\s\S]*?)<\/\1>/g;
  let k;
  while ((k = shRe.exec(m[3]))) {
    const a = {};
    k[2].replace(/(\w+)="([^"]*)"/g, (_, n, v) => (a[n] = v));
    if (a.outside === '1') continue;
    const attrs = {};
    k[3].replace(/<attribute name="(\w+)">([^<]*)<\/attribute>/g, (_, n, v) => (attrs[n] = v));
    shapes.push({ type: k[1], frame: +a.frame, a, attrs });
  }
  tracks.set(id, { id, label: m[2], shapes, source: 'auto', origLabel: m[2] });
}

const log = [];
const note = (track, label, action, detail) => log.push({ track, label, action, detail });
const used = new Set();
const check = (id) => {
  if (!tracks.has(id)) throw new Error(`track ${id} not found`);
  if (used.has(id)) throw new Error(`track ${id} used twice in spec`);
  used.add(id);
};

for (const r of spec.relabel || []) {
  check(r.track);
  const t = tracks.get(r.track);
  note(t.id, t.label, 'relabel', `${t.label} -> ${r.label}: ${r.reason}`);
  t.label = r.label;
  for (const s of t.shapes) s.attrs = { ...r.attrs };
  t.source = 'manual';
}

for (const g of spec.merge || []) {
  check(g.target);
  const t = tracks.get(g.target);
  const frames = new Set(t.shapes.map((s) => s.frame));
  for (const sid of g.sources) {
    check(sid);
    const src = tracks.get(sid);
    let added = 0;
    for (const s of src.shapes) {
      if (frames.has(s.frame)) continue;
      if (s.type !== t.shapes[0].type) throw new Error(`shape type mismatch merging ${sid} into ${g.target}`);
      frames.add(s.frame);
      t.shapes.push(s);
      added++;
    }
    note(sid, src.origLabel, 'merge', `-> track ${g.target} (${added} frame): ${g.reason}`);
    tracks.delete(sid);
  }
  t.shapes.sort((x, y) => x.frame - y.frame);
  t.source = 'manual';
  note(t.id, t.label, 'merge_target', g.reason);
}

for (const [id, attrs] of Object.entries(spec.attrs || {})) {
  const t = tracks.get(+id);
  if (!t) throw new Error(`attrs: track ${id} not found`);
  const before = JSON.stringify(t.shapes[0].attrs);
  for (const s of t.shapes) s.attrs = { ...attrs };
  if (before !== JSON.stringify(attrs)) {
    note(t.id, t.label, 'attr', `${before} -> ${JSON.stringify(attrs)}`);
    t.source = 'manual';
  }
}

for (const [label, ids] of Object.entries(spec.delete || {})) {
  for (const [id, reason] of Object.entries(ids)) {
    check(+id);
    const t = tracks.get(+id);
    if (t.origLabel !== label) throw new Error(`delete: track ${id} is ${t.origLabel}, spec says ${label}`);
    note(t.id, label, 'delete', reason);
    tracks.delete(+id);
  }
}

for (const t of tracks.values()) {
  if (!used.has(t.id) && !log.some((l) => l.track === t.id)) note(t.id, t.label, 'keep', '');
}

// Serialise.
const esc = (v) => String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const shapeXml = (s, frame, outside) => {
  const a = { ...s.a, frame: String(frame), outside: outside ? '1' : '0', keyframe: '1' };
  const order = ['frame', 'outside', 'occluded', 'keyframe', 'z_order', 'xtl', 'ytl', 'xbr', 'ybr', 'points'];
  const attrStr = order.filter((n) => a[n] !== undefined).map((n) => `${n}="${a[n]}"`).join(' ');
  const inner = Object.entries(s.attrs).map(([n, v]) => `      <attribute name="${n}">${esc(v)}</attribute>\n`).join('');
  return `    <${s.type} ${attrStr}>\n${inner}    </${s.type}>\n`;
};
const lastFrame = 19;
let body = '';
for (const t of [...tracks.values()].sort((x, y) => x.id - y.id)) {
  body += `  <track id="${t.id}" label="${t.label}" source="${t.source}">\n`;
  const frames = new Set(t.shapes.map((s) => s.frame));
  for (const s of t.shapes) {
    body += shapeXml(s, s.frame, false);
    if (s.frame < lastFrame && !frames.has(s.frame + 1)) body += shapeXml(s, s.frame + 1, true);
  }
  body += '  </track>\n';
}
fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, head + body + tail);

const csv = ['track_id,label,action,detail', ...log.sort((x, y) => x.track - y.track).map((l) => `${l.track},${l.label},${l.action},"${l.detail.replace(/"/g, '""')}"`)];
fs.writeFileSync(logPath, '﻿' + csv.join('\n') + '\n');

const count = (a) => log.filter((l) => l.action === a).length;
console.log(JSON.stringify({
  tracks_in: tracks.size + count('merge') + count('delete'),
  tracks_out: tracks.size,
  keep: count('keep'), merge_target: count('merge_target'), merged_away: count('merge'),
  relabel: count('relabel'), attr: count('attr'), delete: count('delete'),
  shapes_out: [...tracks.values()].reduce((n, t) => n + t.shapes.length, 0),
}));
