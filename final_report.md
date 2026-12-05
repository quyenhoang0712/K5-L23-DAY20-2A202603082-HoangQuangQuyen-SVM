# Báo cáo Lab Day 20 Road/SVM · Bộ Tứ Siêu Đẳng

**Hold.** QCD-25 thiếu hồ sơ của 10 clip. [Memo](decision.md).

## Dữ liệu và phân nhóm

Có 10 clip và 200 JPG đã kiểm chiều rộng, thứ tự và SHA-256. QCD-27 đạt trên `frames_std/`. Xem `rename_map.csv` và `frame_map_assigned.csv`. Overlap là c02 và c08. c08 có 10 track lane, 6 road_curb và 0 đèn, 0 biển. Ở c08 f9 và f16, vạch mòn và có xe che. Xem bằng chứng ở cột note trong sources.csv.

Thiếu hồ sơ nguồn ở 10/10 clip. Hoàng Kim Chi kiểm tra 9 video ứng viên dùng Standard YouTube License. Mục 3 của đề yêu cầu nguồn hợp lệ. Cần loại các nguồn này và đối chiếu URL với clip trước khi cập nhật sổ nguồn. `start_time` dạng hh:mm:ss, tính từ chỉ số frame gốc với giả định trích 5 fps. Xem `sources.csv` và bảng thiếu cảnh.

| Cảnh | Đã xác minh | Yêu cầu | Thiếu |
| --- | --- | --- | --- |
| giao lộ có đèn | 6 | 2 | 0 |
| vạch rõ | 3 | 2 | 0 |
| hẻm–vạch mờ | 2 | 2 | 0 |
| nhiều biển | 2 | 2 | 0 |

## Nhãn, đồng thuận và thay đổi

c02 ann1 giữ 4, sửa 19, gộp 60, xóa 55 trên 138 track. Nhật ký ghi 3 ca bỏ sót. [Pre-label](prelabel_report.md).

3 form chính chờ quy trình duyệt. Có 3 form chưa có quyết định và 73 ca chưa chốt. Xem [form](forms/) và [đồng thuận v0/v1, team-gold](iaa_report.md).

Các thay đổi c02 và hai phương án c08 nằm trong [bản rà overlap](cvat_export/review/). Theo Hoàng Kim Chi, cả 4 thành viên đã tham gia gán độc lập và thống nhất gold cho c02 và c08. Chỉ số v0 phản ánh đối chiếu các lượt rà kỹ thuật. Hai lượt c08 dùng cùng bản làm việc, và lượt thứ hai của c02 dựa trên ann1.

## Kiểm chất lượng

Working labels có 2872 lượt nhãn visible và 0 lỗi tự động. V4 có 7 bản ghi `INVALID_GEOMETRY`. Căn cứ: `results/final_qc/findings.csv` và `results/package_stats.json`.

QC2 mẫu mới: 64 nhãn từ 8 clip riêng. Seed 20. Phân lớp: traffic_light 13, drivable 14, traffic_sign 13, lane 12, road_curb 12. Đã rà ảnh 64/64 dòng. Kết luận QC2: cần sửa nhãn. Trong 64 dòng có 5 PASS, 52 FAIL và 7 REVIEW. Có 35 lỗi chính trên 64 nhãn (54.7%), vượt ngưỡng 5%. Mã LOCAL dùng để phân loại tạm vì chưa có bảng mã chi tiết của phiếu lớp. Phiếu lịch sử có 80 dòng. Lọc được 46 dòng từng ghi PASS với thuộc tính mặc định. Còn 45 dòng lịch sử chờ rà. Xem `results/qc2_recheck.csv`. Tại c05 f5 track 19, ảnh đã được đối chiếu là đèn xanh, XML ghi unknown.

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
python -X utf8 qc/render_package.py --date 05/12/2026
python -X utf8 qc/validate_package.py
```

Nguồn trực tiếp: `results/package_stats.json`, `results/source_scene_gaps.csv`, `results/prelabel_acceptance_c02.json`, `results/iaa_video.json` và `results/gold_compare.json`. [Việc cần người làm](TODO_NGUOI.md).
