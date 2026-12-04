"""Compare CVAT video exports with frame-local, one-to-one geometry matching."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from shapely.geometry import LineString, Polygon, box

ATTRS = {
    'lane': ('position', 'style', 'color', 'kind'),
    'drivable': ('area_type',),
    'traffic_light': ('color', 'type'),
    'traffic_sign': ('group',),
}
CLASSES = (*ATTRS, 'road_curb')
OVERLAP = ('c02', 'c08')


def shapes(path):
    root = ET.parse(path).getroot()
    if root.findtext('version') != '1.1':
        raise ValueError(f'{path}: cần CVAT XML 1.1')
    stop = int(root.findtext('./meta/task/stop_frame', '19'))
    result = defaultdict(dict)
    ids = set()
    for track in root.findall('track'):
        label, track_id = track.attrib['label'], track.attrib['id']
        if label not in CLASSES or track_id in ids:
            raise ValueError(f'{path}: lớp hoặc ID không hợp lệ: {label}/{track_id}')
        ids.add(track_id)
        keys = sorted(track, key=lambda s: int(s.attrib['frame']))
        attrs = {}
        for i, shape in enumerate(keys):
            start = int(shape.attrib['frame'])
            nxt = keys[i+1] if i+1 < len(keys) else None
            end = int(nxt.attrib['frame']) if nxt is not None else stop+1
            if not 0 <= start < end <= stop+1:
                raise ValueError(f'{path}: frame sai hoặc trùng trong track {track_id}')
            attrs.update((a.attrib['name'], a.text) for a in shape.findall('attribute'))
            if shape.get('outside') == '1':
                continue
            left = coordinates(shape)
            right = coordinates(nxt) if nxt is not None and nxt.tag == shape.tag else left
            if len(left) != len(right) or (nxt is not None and nxt.get('outside') == '1' and shape.tag != 'box'):
                right = left
            for f in range(start, end):
                t = (f-start)/(end-start)
                points = [a+t*(b-a) for a, b in zip(left, right)]
                result[label, f][track_id] = (geometry(shape.tag, points), attrs.copy(), shape.tag)
    return result


def coordinates(s):
    if s.tag == 'box':
        return [float(s.attrib[k]) for k in ('xtl','ytl','xbr','ybr')]
    return [float(n) for n in re.split('[,;]', s.attrib['points'])]


def geometry(kind, points):
    if not all(map(math.isfinite, points)):
        raise ValueError('Tọa độ không hữu hạn')
    if kind == 'box':
        if points[0] >= points[2] or points[1] >= points[3]:
            raise ValueError('BBox không hợp lệ')
        return box(*points)
    xy = list(zip(points[::2], points[1::2]))
    if kind == 'polyline':
        return LineString(xy)
    if kind == 'polygon':
        polygon = Polygon(xy)
        if not polygon.is_valid or not polygon.area:
            raise ValueError('Polygon không hợp lệ')
        return polygon
    raise ValueError(f'Hình học không hỗ trợ: {kind}')


def deviation(a, b):
    def directed(line, target):
        intervals = max(1, math.ceil(line.length / 2))
        return sum(line.interpolate(i/intervals, normalized=True).distance(target)
                   for i in range(intervals+1))/(intervals+1)
    return (directed(a, b) + directed(b, a))/2


def match(left, right):
    candidates = {}
    for x, (a, _, kind) in left.items():
        ties = []
        for y, (b, _, other_kind) in right.items():
            if kind != other_kind:
                continue
            if kind == 'polyline':
                distance = deviation(a, b)
                if distance <= 5:
                    ties.append((distance, y))
            else:
                union = a.union(b).area
                iou = a.intersection(b).area / union if union else 0
                if iou >= .5:
                    ties.append((-iou, y))
        candidates[x] = sorted(ties)
    assigned = {}

    def augment(x, seen):
        for score, y in candidates[x]:
            if y in seen:
                continue
            seen.add(y)
            if y not in assigned or augment(assigned[y][0], seen):
                assigned[y] = (x, score)
                return True
        return False

    for x in sorted(candidates, key=lambda x: (len(candidates[x]), candidates[x], x)):
        augment(x, set())
    return [(x, y, score) for y, (x, score) in sorted(assigned.items())]


def kappa(pairs):
    if not pairs:
        return None
    left, right = map(Counter, zip(*pairs))
    n = len(pairs)
    expected = sum(left[k]*right[k] for k in left)
    agreement = sum(a == b for a, b in pairs)
    return (agreement*n-expected)/(n*n-expected) if expected != n*n else None


def ratio(a, b):
    return a/b if b else None


def compare(a, b):
    classes = {}
    for label in CLASSES:
        n_a = n_b = tp = 0
        distances = []
        switches = Counter({'a': 0, 'b': 0})
        previous_a, previous_b = {}, {}
        previous_pairs = set()
        last_frame = None
        attributes = defaultdict(list)
        flicker = dict(a=[], b=[])
        for _, frame in sorted(key for key in a.keys() | b.keys() if key[0] == label):
            left, right = a.get((label, frame), {}), b.get((label, frame), {})
            n_a += len(left)
            n_b += len(right)
            matches = match(left, right)
            for x, y, score in matches:
                tp += 1
                if left[x][2] == 'polyline':
                    distances.append(score)
                for own, other, history, side in ((x,y,previous_a,'b'), (y,x,previous_b,'a')):
                    if own in history and history[own][1] == frame-1 and history[own][0] != other:
                        switches[side] += 1
                    history[own] = (other, frame)
                for key in ATTRS.get(label, ()):
                    av, bv = left[x][1].get(key), right[y][1].get(key)
                    if av is not None and bv is not None:
                        attributes[key].append((av, bv))
                    if last_frame != frame-1 or (x,y) not in previous_pairs:
                        continue
                    for side, own_id, stable_id, own, stable in (
                        ('a', x, y, a, b), ('b', y, x, b, a)
                    ):
                        past = own.get((label, frame-1), {}).get(own_id)
                        ref_past = stable.get((label, frame-1), {}).get(stable_id)
                        now, ref_now = (av,bv) if side == 'a' else (bv,av)
                        if past and ref_past and now is not None and ref_now is not None:
                            was, ref_was = past[1].get(key), ref_past[1].get(key)
                            if was is not None and was != now and ref_was == ref_now:
                                flicker[side].append(dict(frame=frame, track=own_id, attribute=key,
                                                         before=was, after=now))
            previous_pairs = {(x,y) for x,y,_ in matches}
            last_frame = frame
        classes[label] = dict(a=n_a, b=n_b, matched=tp, precision=ratio(tp,n_a),
                              recall=ratio(tp,n_b), f1=ratio(2*tp,n_a+n_b),
                              polyline_mean_px=ratio(sum(distances),len(distances)),
                              kappa={key: dict(n=len(attributes[key]), value=kappa(attributes[key]))
                                     for key in ATTRS.get(label, ())},
                              id_switch=dict(switches), flicker=flicker)
    return classes


def measure(root):
    rounds = {}
    for round_id in ('v0','v1'):
        base = root/'cvat_export'
        if round_id == 'v1':
            base /= 'v1'
        rounds[round_id] = {}
        for clip in OVERLAP:
            paths = [base/clip/f'{clip}_ann{i}.xml' for i in (1,2)]
            additional = sorted(p for p in (base/clip).glob(f'{clip}_ann*.xml')
                                if p not in paths and re.fullmatch(rf'{clip}_ann[1-9][0-9]*\.xml', p.name))
            missing = [p.relative_to(root).as_posix() for p in paths if not p.is_file()]
            if missing:
                rounds[round_id][clip] = {'missing': missing}
            else:
                from itertools import combinations
                inputs = {p.stem: shapes(p) for p in paths + additional}
                rounds[round_id][clip] = {
                    f'{a}/{b}': compare(inputs[a], inputs[b]) for a,b in combinations(inputs, 2)}
    return rounds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = measure(args.root)
    out = args.root/'results/iaa_video.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for version, clips in result.items():
        for clip, row in clips.items():
            if 'missing' in row:
                print(f'{version} {clip} TODO(người) — thiếu ' + ', '.join(row['missing']))
    print(out)


if __name__ == '__main__':
    main()
