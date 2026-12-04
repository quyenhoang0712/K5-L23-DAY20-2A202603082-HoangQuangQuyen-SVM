"""Repair verified self-intersecting drivable polygons on a working copy without modifying raw V4 outputs."""
import argparse
import csv
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from shapely.geometry import Polygon
from shapely.validation import explain_validity, make_valid

CLIPS = tuple(f'c{i}' for i in range(1, 11))

REPAIRS = {
    ('c1', '6', '13'): {
        'ec_id': 'EC-09',
        'rule': 'DROP_SIDEWALK_SPIKE_VERTICES_23_24_25',
        'evidence_note': 'Removed vertices 23,24,25 looping onto sidewalk/pedestrians above curb; keeps continuous curb boundary matching f12/f14.',
        'fn': lambda pts: [p for i, p in enumerate(pts) if i not in (23, 24, 25)],
    },
    ('c3', '6', '9'): {
        'ec_id': 'EC-10',
        'rule': 'DROP_OVERSHOOT_VERTEX_15',
        'evidence_note': 'Removed overshoot vertex 15 (727.00,347.00) crossing edge 13-14 behind motorbike; preserves exact road boundary.',
        'fn': lambda pts: [p for i, p in enumerate(pts) if i != 15],
    },
    ('c3', '42', '15'): {
        'ec_id': 'EC-11',
        'rule': 'DROP_BEHIND_BOLLARD_LOBE_0_1_2_3',
        'evidence_note': 'Removed 55 px^2 pinched lobe (vertices 0..3) behind black bollard causing collinear ring self-intersection at (1085,387).',
        'fn': lambda pts: [p for i, p in enumerate(pts) if i not in (0, 1, 2, 3)],
    },
    ('c5', '29', '1'): {
        'ec_id': 'EC-12',
        'rule': 'DROP_PINCHED_RIGHT_LOBE_12_TO_16',
        'evidence_note': 'Removed pinched right lobe (vertices 12..16, 1040 px^2) in grass/parked car area beyond signpost (1094,523); aligns with f00/f02/f03 (x<=1098).',
        'fn': lambda pts: [p for i, p in enumerate(pts) if i not in (12, 13, 14, 15, 16)],
    },
    ('c8', '14', '16'): {
        'ec_id': 'EC-13',
        'rule': 'UNCROSS_NECK_VERTICES_2_AND_15',
        'evidence_note': 'Adjusted pinched hourglass neck vertices 2 (463,513)->(463,511) and 15 (465,512)->(465,513) to uncross strip edges cleanly.',
        'fn': lambda pts: [(463.0, 511.0) if i == 2 else (465.0, 513.0) if i == 15 else p for i, p in enumerate(pts)],
    },
    ('c8', '14', '17'): {
        'ec_id': 'EC-13',
        'rule': 'SYNC_OUTSIDE_MARKER_WITH_F16',
        'evidence_note': 'Synchronized closing outside=1 marker geometry at f17 with repaired f16 polygon.',
        'fn': lambda pts: [(463.0, 511.0) if i == 2 else (465.0, 513.0) if i == 15 else p for i, p in enumerate(pts)],
    },
    ('c10', '12', '9'): {
        'ec_id': 'EC-14',
        'rule': 'DROP_VERTICAL_SPIKE_VERTEX_19',
        'evidence_note': 'Removed vertical spike vertex 19 (647.00,384.00) behind motorbike elbow crossing edge 20-21.',
        'fn': lambda pts: [p for i, p in enumerate(pts) if i != 19],
    },
}

LOG_FIELDS = [
    'ec_id', 'clip', 'track_id', 'frame', 'outside', 'before_valid', 'before_error',
    'before_n_pts', 'before_area', 'after_valid', 'after_n_pts', 'after_area',
    'iou_vs_make_valid', 'repair_rule', 'evidence_note', 'before_points', 'after_points',
]


def parse_points(raw: str):
    return [tuple(map(float, p.split(','))) for p in raw.split(';')]


def format_points(pts):
    return ';'.join(f'{x:.2f},{y:.2f}' for x, y in pts)


def repair_workspace(root: Path):
    v4 = root / 'results/prelabel_v4'
    work = root / 'results/working_labels'
    log_dir = root / 'results/final_qc'
    work.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for clip in CLIPS:
        src = v4 / clip / f'{clip}_autofix.xml'
        dst_dir = work / clip
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / f'{clip}_remediated.xml'
        shutil.copy2(src, dst)

        tree = ET.parse(dst)
        xml = tree.getroot()
        changed = False
        for track in xml.findall('track'):
            tid = track.get('id', '')
            for shape in track:
                if shape.tag != 'polygon':
                    continue
                frame = shape.get('frame', '')
                key = (clip, tid, frame)
                if key not in REPAIRS:
                    continue
                spec = REPAIRS[key]
                pts_before = parse_points(shape.attrib['points'])
                poly_before = Polygon(pts_before)
                before_err = explain_validity(poly_before)
                if poly_before.is_valid:
                    raise ValueError(f'{key}: expected invalid polygon before repair')

                pts_after = spec['fn'](pts_before)
                poly_after = Polygon(pts_after)
                if not poly_after.is_valid or poly_after.area <= 0:
                    raise ValueError(f'{key}: repaired polygon invalid: {explain_validity(poly_after)}')

                mv = make_valid(poly_before)
                iou = mv.intersection(poly_after).area / mv.union(poly_after).area
                new_points_str = format_points(pts_after)

                rows.append({
                    'ec_id': spec['ec_id'],
                    'clip': clip,
                    'track_id': tid,
                    'frame': frame,
                    'outside': shape.get('outside', ''),
                    'before_valid': 'False',
                    'before_error': before_err,
                    'before_n_pts': str(len(pts_before)),
                    'before_area': f'{poly_before.area:.2f}',
                    'after_valid': 'True',
                    'after_n_pts': str(len(pts_after)),
                    'after_area': f'{poly_after.area:.2f}',
                    'iou_vs_make_valid': f'{iou:.4f}',
                    'repair_rule': spec['rule'],
                    'evidence_note': spec['evidence_note'],
                    'before_points': shape.attrib['points'],
                    'after_points': new_points_str,
                })
                shape.attrib['points'] = new_points_str
                changed = True

        if changed:
            tree.write(dst, encoding='utf-8', xml_declaration=True)

        # Verify every polygon in the saved remediated XML is valid
        check_xml = ET.parse(dst).getroot()
        for track in check_xml.findall('track'):
            for shape in track:
                if shape.tag == 'polygon':
                    p = Polygon(parse_points(shape.attrib['points']))
                    if not p.is_valid or p.area <= 0:
                        raise ValueError(f'{clip} track {track.get("id")} f{shape.get("frame")}: still invalid')

    if len(rows) != len(REPAIRS):
        raise ValueError(f'Expected {len(REPAIRS)} repairs, applied {len(rows)}')

    csv_path = log_dir / 'geometry_fix_log.csv'
    with csv_path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, LOG_FIELDS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

    md_lines = [
        '# Nhật ký sửa lỗi hình học Polygon (Working Copy)',
        '',
        'Nhật ký ghi nhận trước/sau khi sửa 6 polygon `drivable` visible tự giao và 1 mốc `outside=1` kế thừa hình lỗi trên bản sao làm việc (`results/working_labels/{clip}/{clip}_remediated.xml`). Dữ liệu gốc tại `results/prelabel_v4/` và `frames/` được giữ nguyên hoàn toàn.',
        '',
        '| Ca | Clip | Track | Frame | Outside | Lỗi trước sửa | Số đỉnh | Diện tích (px²) | IoU vs make_valid | Quy tắc sửa |',
        '|---|---|---:|---:|---:|---|---:|---:|---:|---|',
    ]
    for r in rows:
        md_lines.append(
            f"| {r['ec_id']} | {r['clip']} | {r['track_id']} | {r['frame']} | {r['outside']} | "
            f"`{r['before_error']}` | {r['before_n_pts']} → {r['after_n_pts']} | "
            f"{r['before_area']} → {r['after_area']} | {r['iou_vs_make_valid']} | `{r['repair_rule']}` |"
        )
    md_lines.extend([
        '',
        '## Diễn giải căn cứ hình học từng ca',
        '',
    ])
    for r in rows:
        md_lines.append(f"- **{r['ec_id']} ({r['clip']} track {r['track_id']} f{r['frame']}, outside={r['outside']})**: {r['evidence_note']}")
    (log_dir / 'geometry_fix_log.md').write_text('\n'.join(md_lines) + '\n', encoding='utf-8')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    rows = repair_workspace(args.root)
    print(f'Repaired {len(rows)} polygon records in results/working_labels/ (0 invalid polygons remaining).')


if __name__ == '__main__':
    main()
