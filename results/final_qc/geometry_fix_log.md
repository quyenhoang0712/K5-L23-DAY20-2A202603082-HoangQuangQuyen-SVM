# Nhật ký sửa lỗi hình học Polygon (Working Copy)

Nhật ký ghi nhận trước/sau khi sửa 6 polygon `drivable` visible tự giao và 1 mốc `outside=1` kế thừa hình lỗi trên bản sao làm việc (`results/working_labels/{clip}/{clip}_remediated.xml`). Dữ liệu gốc tại `results/prelabel_v4/` và `frames/` được giữ nguyên hoàn toàn.

| Ca | Clip | Track | Frame | Outside | Lỗi trước sửa | Số đỉnh | Diện tích (px²) | IoU vs make_valid | Quy tắc sửa |
|---|---|---:|---:|---:|---|---:|---:|---:|---|
| EC-09 | c1 | 6 | 13 | 0 | `Self-intersection[605.183783783784 429.118918918919]` | 30 → 27 | 310093.00 → 310014.00 | 0.9994 | `DROP_SIDEWALK_SPIKE_VERTICES_23_24_25` |
| EC-10 | c3 | 6 | 9 | 0 | `Self-intersection[707.980263157895 346.355263157895]` | 35 → 34 | 240369.00 → 240379.50 | 1.0000 | `DROP_OVERSHOOT_VERTEX_15` |
| EC-11 | c3 | 42 | 15 | 0 | `Ring Self-intersection[1085 387]` | 18 → 14 | 2048.50 → 1986.00 | 0.9695 | `DROP_BEHIND_BOLLARD_LOBE_0_1_2_3` |
| EC-12 | c5 | 29 | 1 | 0 | `Ring Self-intersection[1094 523]` | 31 → 26 | 7552.50 → 6512.50 | 0.8623 | `DROP_PINCHED_RIGHT_LOBE_12_TO_16` |
| EC-13 | c8 | 14 | 16 | 0 | `Self-intersection[462.521939953811 513.13856812933]` | 17 → 17 | 2490.00 → 2619.50 | 0.9508 | `UNCROSS_NECK_VERTICES_2_AND_15` |
| EC-13 | c8 | 14 | 17 | 1 | `Self-intersection[462.521939953811 513.13856812933]` | 17 → 17 | 2490.00 → 2619.50 | 0.9508 | `SYNC_OUTSIDE_MARKER_WITH_F16` |
| EC-14 | c10 | 12 | 9 | 0 | `Self-intersection[646.103448275862 395.655172413793]` | 37 → 36 | 180550.50 → 180580.50 | 0.9998 | `DROP_VERTICAL_SPIKE_VERTEX_19` |

## Diễn giải căn cứ hình học từng ca

- **EC-09 (c1 track 6 f13, outside=0)**: Removed vertices 23,24,25 looping onto sidewalk/pedestrians above curb; keeps continuous curb boundary matching f12/f14.
- **EC-10 (c3 track 6 f9, outside=0)**: Removed overshoot vertex 15 (727.00,347.00) crossing edge 13-14 behind motorbike; preserves exact road boundary.
- **EC-11 (c3 track 42 f15, outside=0)**: Removed 55 px^2 pinched lobe (vertices 0..3) behind black bollard causing collinear ring self-intersection at (1085,387).
- **EC-12 (c5 track 29 f1, outside=0)**: Removed pinched right lobe (vertices 12..16, 1040 px^2) in grass/parked car area beyond signpost (1094,523); aligns with f00/f02/f03 (x<=1098).
- **EC-13 (c8 track 14 f16, outside=0)**: Adjusted pinched hourglass neck vertices 2 (463,513)->(463,511) and 15 (465,512)->(465,513) to uncross strip edges cleanly.
- **EC-13 (c8 track 14 f17, outside=1)**: Synchronized closing outside=1 marker geometry at f17 with repaired f16 polygon.
- **EC-14 (c10 track 12 f9, outside=0)**: Removed vertical spike vertex 19 (647.00,384.00) behind motorbike elbow crossing edge 20-21.
