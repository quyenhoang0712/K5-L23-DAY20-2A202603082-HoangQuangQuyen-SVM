"""Count documented pre-label track actions and check the export inventory."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def track_index(path):
    tracks = ET.parse(path).getroot().findall('track')
    index = {int(t.attrib['id']): t for t in tracks}
    if len(index) != len(tracks):
        raise ValueError(f'{path}: trùng ID')
    return index


def acceptance(root, clip):
    folder = root/'cvat_export'/clip
    edits = json.loads((folder/f'{clip}_ann1_edits.json').read_text(encoding='utf-8-sig'))
    original = track_index(root/edits['base'])
    final = track_index(folder/f'{clip}_ann1.xml')
    merged = [tid for group in edits['merge'] for tid in group['sources']]
    removed = [int(tid) for group in edits['delete'].values() for tid in group]
    edited = ({group['target'] for group in edits['merge']} | {int(tid) for tid in edits['attrs']}
              | {r['track'] for r in edits['relabel']})
    exclusions = merged+removed
    if (len(exclusions) != len(set(exclusions)) or not set(exclusions) <= original.keys()
        or not edited <= original.keys()-set(exclusions)
        or not original.keys()-set(exclusions) <= final.keys() or set(exclusions) & final.keys()):
        raise ValueError('IDs của edits và XML không nhất quán')
    actions = {tid:'keep' for tid in original}
    actions.update(dict.fromkeys(edited,'edit'))
    actions.update(dict.fromkeys(merged,'merge'))
    actions.update(dict.fromkeys(removed,'delete'))
    with (folder/f'{clip}_ann1_track_log.csv').open(encoding='utf-8-sig', newline='') as f:
        log = list(csv.DictReader(f))
    if {(int(r['track_id']), 'edit' if r['action'] in ('attr','relabel','merge_target') else r['action'])
        for r in log} != set(actions.items()):
        raise ValueError('Nhật ký track không khớp edits')
    count = Counter(actions.values())
    errors = {'Áo số': [], 'Đèn trang trí': [], 'Lens flare': []}
    for tid, detail in edits['delete'].get('traffic_sign', {}).items():
        for kind, needle in zip(errors, ('Ao so', 'Den trang tri', 'lens flare')):
            if needle in detail:
                errors[kind].append(int(tid))
    return dict(clip=clip, total=len(original), final_tracks=len(final), counts=dict(count),
                rates={k: round(100*n/len(original),2) for k,n in count.items()},
                deleted_by_class={k:len(v) for k,v in edits['delete'].items()},
                edits=edits['missed'], missed=len(edits['missed']), error_groups=errors,
                open_cases=edits['open_cases'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clip', default='c02')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = acceptance(args.root, args.clip)
    out = args.root/'results'/f'prelabel_acceptance_{args.clip}.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()


