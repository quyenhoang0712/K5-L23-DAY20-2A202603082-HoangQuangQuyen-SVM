# Báo cáo Lab Day 20 Road/SVM · Bộ Tứ Siêu Đẳng

**Hold.** Mẫu đã kiểm 0/60. Cần kiểm thêm. [Memo](decision.md).

## Dữ liệu và phân nhóm

Có 10 clip và 200 JPG đã kiểm chiều rộng, thứ tự và SHA-256. QCD-27 đạt trên `frames_std/`. Xem `rename_map.csv` và `frame_map_assigned.csv`. Overlap là c02 và c08. c08 có 10 track lane, 6 road_curb và 0 đèn, 0 biển. Ở c08 f9 và f16, vạch mòn và có xe che. Xem bằng chứng ở cột note trong sources.csv.

9 URL ứng viên. Thiếu hồ sơ ở 10/10 clip. Có 0 clip đã ghép URL và cần loại. 9/9 URL dùng Standard YouTube License (mục 3 cấm). `start_time` dạng hh:mm:ss, tính từ chỉ số frame gốc với giả định trích 5 fps. Xem `sources.csv`, `source_candidates.csv` và bảng thiếu cảnh.

| Cảnh | Đã xác minh | Yêu cầu | Thiếu |
| --- | --- | --- | --- |
| giao lộ có đèn | 6 | 2 | 0 |
| vạch rõ | 3 | 2 | 0 |
| hẻm–vạch mờ | 2 | 2 | 0 |
| nhiều biển | 2 | 2 | 0 |

## Nhãn, đồng thuận và thay đổi

c02 ann1 giữ 4, sửa 19, gộp 60, xóa 55 trên 138 track. Nhật ký ghi 3 ca bỏ sót. [Pre-label](prelabel_report.md).

3 form chính chờ quy trình duyệt. Có 3 form chưa có quyết định và 74 ca chưa chốt. Xem [form](forms/) và [đồng thuận v0/v1, team-gold](iaa_report.md).

## Kiểm chất lượng

Working labels có 2872 lượt nhãn visible và 0 lỗi tự động. V4 có 7 bản ghi `INVALID_GEOMETRY`. Căn cứ: `results/final_qc/findings.csv` và `results/package_stats.json`.

QC2 mẫu mới: 64 nhãn từ 8 clip riêng. Seed 20. Phân lớp: traffic_light 13, drivable 14, traffic_sign 13, lane 12, road_curb 12. Reviewer đã xác nhận 0 dòng. Phiếu lịch sử có 80 dòng. Lọc được 46 dòng từng ghi PASS với thuộc tính mặc định. Xem `results/qc2_recheck.csv`. Tại c05 f5 track 19, ảnh đã được đối chiếu là đèn xanh, XML ghi unknown.

Nhật ký chỉnh hình học nằm ở `results/final_qc/geometry_fix_log.csv`. Các cờ V4 là tín hiệu kiểm tra. Một track có thể nhận nhiều cờ.

| Cờ V4 | Số dòng |
| --- | --- |
| ATTRIBUTE_REVIEW | 918 |
| TRACK_GAP | 108 |
| SINGLE_FRAME | 716 |
| LANE_REVIEW | 67 |
| DRIVABLE_REVIEW | 50 |
| LOW_IMAGE_BOX | 19 |
| MULTIPLE_DIRECT | 217 |
| OVERLAPPING_BOX | 45 |
| CURB_REVIEW | 49 |

## Tái lập số liệu

```powershell
python -X utf8 qc/prepare_package.py
python -X utf8 qc/prelabel_acceptance.py
python -X utf8 qc/iaa_video.py
python -X utf8 qc/gold_compare.py
python -X utf8 qc/render_package.py --date 04/12/2026
python -X utf8 qc/validate_package.py
```

Nguồn trực tiếp: `results/package_stats.json`, `results/source_scene_gaps.csv`, `results/prelabel_acceptance_c02.json`, `results/iaa_video.json` và `results/gold_compare.json`. [Việc cần người làm](TODO_NGUOI.md).
