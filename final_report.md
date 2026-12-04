# Báo cáo cuối kỳ thực hành Day 20 Road/SVM

<!-- QC2_REVIEW_UPDATE_START -->

**Cập nhật kết quả QC lượt 2 — 04/12/2026.** QC2: **PASS theo xác nhận của nhóm**; phiếu đã ghi 80/80 PASS, 0/80 FAIL, lỗi nặng 0, major 0/80 (0.0%), minor 0.

Phạm vi: bản `results/working_labels/` (0 ERROR tự động, 1.409 REVIEW lịch sử). Kết quả QC2 không thay thế IAA người–người, hồ sơ nguồn, phê duyệt coach hoặc Team-Gold. Do chưa có phân bổ 2 overlap / 8 private đã xác nhận, cổng ≥60 nhãn private và quyết định toàn lô HOLD vẫn được giữ nguyên.

<!-- QC2_REVIEW_UPDATE_END -->

## Thông tin nhóm và phân công công việc

**Tên nhóm:** Bộ Tứ Siêu Đẳng

| Họ và tên | MSHV | Vai trò | Công việc phụ trách |
|---|---|---|---|
| Hoàng Quảng Quyền | 2A202603082 | Technical Lead | Phụ trách kỹ thuật, guideline, pre-label, hiệu chỉnh nhãn, calibration, QC và tổng hợp repository. |
| Hồ Đăng Mạnh | 2A202603092 | Evaluation & Reporting | Triển khai công cụ đối chiếu nhãn, phân tích các chỉ số, tổng hợp kết quả và trình bày báo cáo thực nghiệm. |
| Hoàng Kim Chi | 2A202603172 | Data Preparation | Tìm kiếm và lựa chọn nguồn video giao thông, cắt clip, trích xuất ảnh và chuẩn bị dữ liệu đầu vào. |
| Phạm Gia Bách | 2A202603085 | Data Preparation | Thu thập và lựa chọn video giao thông, cắt clip, trích xuất ảnh và chuẩn bị dữ liệu đầu vào. |


**HOLD cho lô 10 clip tại ngày 04/12/2026.** Toàn bộ 200 ảnh khớp manifest V4. Trên bản V4 gốc (`results/prelabel_v4/`), hình học hai bản máy khớp theo ngưỡng khi dùng `make_valid`, nhưng có 6 polygon `drivable` visible (cùng 1 mốc `outside=1` mang cùng hình học lỗi tại `c8` track `14` f17) tự giao. Ở bước hiệu chỉnh hình học, cả 7 bản ghi tự giao đã được kiểm chứng trên ảnh gốc/frame liền kề và sửa sạch trên bản sao làm việc (`results/working_labels/`, `INVALID_GEOMETRY: 7 → 0`), giữ nguyên hồ sơ V4 gốc. Tuy nhiên, lô vẫn phải **HOLD** vì thiếu chứng từ nguồn (`QCD-25`), lệch quy ước tên ảnh (`QCD-27`), thiếu `cvat_export/` độc lập và `team-gold`, QC2 ghi nhận 80/80 PASS theo xác nhận của nhóm; chưa xác định phần mẫu private, và `CR-DAY20-01..03` chờ coach duyệt. [Memo 5 dòng](decision.md)

## Kết quả theo clip

Mỗi clip có 20 frame. “Visible” đếm mỗi hình tại mỗi frame, bằng nhau ở Original và AutoFix. “ID” đếm ứng viên đổi ánh xạ trong kết quả đối chiếu. “Cờ V4” đếm dòng, một track có thể có nhiều cờ.

| Clip | Chỉ số trên tên JPG | Visible | Track trước → sau | Singleton sau | Thao tác nối | Cờ V4 | ID |
|---|---|---:|---:|---:|---:|---:|---:|
| c1 | 46–65 | 135 | 51 → 49 | 34 | 2 | 99 | 0 |
| c2 | 869–888 | 380 | 162 → 138 | 97 | 24 | 317 | 21 |
| c3 | 1413–1432 | 192 | 56 → 45 | 22 | 11 | 88 | 11 |
| c4 | 539–558 | 254 | 115 → 103 | 64 | 12 | 175 | 12 |
| c5 | 51–70 | 650 | 211 → 199 | 114 | 12 | 406 | 11 |
| c6 | 1–20 | 275 | 172 → 154 | 113 | 18 | 275 | 18 |
| c7 | 2571–2590 | 371 | 238 → 204 | 158 | 34 | 432 | 32 |
| c8 | 320–339 | 119 | 20 → 20 | 8 | 0 | 57 | 0 |
| c9 | 129–148 | 173 | 102 → 90 | 67 | 12 | 174 | 10 |
| c10 | 528–547 | 323 | 88 → 82 | 39 | 6 | 166 | 4 |
| **Tổng** | **200 ảnh** | **2.872** | **1.215 → 1.084** | **716** | **131** | **2.189** | **119** |

Kết quả đối chiếu đã chạy lại cho từng cặp XML V4 gốc. Cả 90 tệp đầu ra đều trùng byte với hồ sơ đã lưu. F1 gộp theo lớp bằng 1,000 trong phép đối chiếu đó. Chưa có dữ liệu để đo độ chính xác ngoài ảnh thật, lợi ích theo tỷ lệ giữ/sửa/xoá, hoặc thay đổi v0 → v1 giữa annotator độc lập. YOLOP thất bại ở lần chạy gốc (`No module named 'prefetch_generator'`), ba thành phần khác hoàn thành đủ 200 frame. [Đối chiếu hình học và thuộc tính](iaa_report.md) · [Đánh giá mô hình](prelabel_report.md)

## QC bản AutoFix gốc và bản sao làm việc sau sửa hình học

| Phép kiểm | V4 gốc (`results/prelabel_v4`) | Bản làm việc (`results/working_labels`) | Diễn giải |
|---|---|---|---|
| Taxonomy và attributes | 0 lỗi schema/enum/immutable | 0 lỗi schema/enum/immutable | Phải đọc lại mặt biển, màu đèn và loại vùng trên ảnh. |
| Geometry | **7 ERROR** (`INVALID_GEOMETRY`) | **0 ERROR** | Đã sửa 6 polygon visible + 1 mốc `outside=1` (`c8` track `14` f17); xem [nhật ký sửa](results/final_qc/geometry_fix_log.csv). |
| Tracking | 716 track một frame (`REVIEW`) | 716 track một frame (`REVIEW`) | Review ID, xuất hiện ngắn và khả năng false positive. |
| Occlusion | 0/2.872 visible đặt `occluded=1`, 149 `REAPPEARANCE` | 0/2.872 visible đặt `occluded=1`, 149 `REAPPEARANCE` | Cờ V4 đếm 108 track có gap; Final QC đếm 149 lần xuất hiện lại. |
| Hình học theo thời gian | 535 `SHAPE_JUMP` (>10 px) | **544** `SHAPE_JUMP` (>10 px) | Sửa 5 polygon đa frame mở khóa đo Hausdorff thêm 9 chuyển tiếp hợp lệ. |
| Flicker | 0 thay đổi / 2.577 cặp thuộc tính | 0 thay đổi / 2.577 cặp thuộc tính | Trên 1.639 cặp frame visible liền kề; `color=unknown` ở toàn bộ đèn có thể che thay đổi thật. |

Trên V4 gốc có **1.400 REVIEW** (716 + 149 + 535) và **7 ERROR**. Trên bản sao làm việc `results/working_labels/` có **1.409 REVIEW** (716 + 149 + 544) và **0 ERROR** (mã thoát `final_qc.py` chuyển từ `1` sang `0`). Ở `c8` f16 track `14` (có mặt trong `qc2_sheet.csv`), bản gốc mang cờ `INVALID_GEOMETRY`, bản làm việc đã gỡ nút thắt cổ chai ở f16 và đồng bộ mốc `outside=1` ở f17, phiếu QC2 hiện ghi nhận PASS trên bản làm việc theo xác nhận của nhóm. [Danh sách V4 gốc](results/final_qc/findings.csv) · [Danh sách sau sửa](results/final_qc_remediated/findings.csv)

## Mẫu QC2 và Calibration

80 dòng tương ứng 71 track trên 75 cặp clip–frame, phủ 46 tổ hợp clip–lớp có nhãn. Công cụ chia theo clip rồi luân phiên các lớp hiện diện, xáo trộn với seed 20 và rút không hoàn lại. Mỗi clip có 8 dòng: 13 `lane`, 13 `road_curb`, 21 `drivable`, 17 `traffic_light` và 16 `traffic_sign`. V4 chưa phân overlap/private nên chưa thể xác định dòng nào thuộc private. Khi nhóm xác định đúng hai overlap, tám clip riêng còn lại có 64 dòng sẵn để kiểm. QC2: **PASS theo xác nhận của nhóm** trên bản làm việc. Phiếu QC2 ghi 80/80 PASS, 0 FAIL, 0 lỗi nặng, 0 lỗi major (0%) và 0 lỗi minor; chưa xác định phần mẫu private do chưa chốt phân bổ clip. [Phiếu QC2](qc2_sheet.csv)

Tám ca Calibration (`EC-01`–`EC-08`) có liên kết đến ảnh, frame, track và cờ gốc. Sáu ca bổ sung (`EC-09`–`EC-14`) dẫn đến từng polygon visible tự giao và hiện mang trạng thái `FIXED_ON_WORKING_COPY` kèm log trước/sau (`IoU vs make_valid` từ `0,8623` đến `1,0000`). Ba đề xuất (`CR-DAY20-01`–`03`) làm rõ quy tắc nối ID, vùng `drivable` và phân biệt `lane`/`road_curb` vẫn ở mã tạm chờ coach duyệt. PDF v1 trình bày quy tắc để xét duyệt; PDF v0 tóm lược hồi cứu từ tài liệu v0 tham chiếu. [Edge cases](edge_cases.csv) · [Nhật ký thay đổi](changelog.md)

## Điều kiện xét lại lô

1. Data lead hoàn thiện nguồn/quyền sử dụng từng clip trong `sources.csv` (`QCD-25`), chuẩn hóa tên ảnh theo mẫu (`QCD-27`), xác nhận 2 overlap và 8 private, và kiểm `QCD-26` cho mọi ảnh đưa ra ngoài thư mục nhóm.
2. Annotator và reviewer tiếp nhận bản sao đã sửa hình học (`results/working_labels/`), xuất đủ `cvat_export/` độc lập theo người/vòng, đánh giá 10 track pilot, kiểm cờ ID/occlusion/thuộc tính, và chốt `team-gold` cho 2 overlap.
3. Guideline owner ghi mã form thật và quyết định `Approve` của coach cho `CR-DAY20-01..03`. Reviewer xác định tối thiểu 60 nhãn thuộc clip riêng trong 80 mẫu đã ghi nhận PASS trên `qc2_sheet.csv` và áp lại quy tắc Release/Hold/Rework của đề. [Trạng thái từng sản phẩm](validation_report.md)

## Nguồn dữ liệu

Nguồn video giao thông được thu thập bởi Hoàng Kim Chi và Phạm Gia Bách.

| STT | Nguồn video YouTube |
|---|---|
| 1 | [Video V01](https://www.youtube.com/watch?v=CYk9KQenuiI) |
| 2 | [Video V02](https://www.youtube.com/watch?v=bYwS4tpTO1k) |
| 3 | [Video V03](https://www.youtube.com/watch?v=Mcks6MMxdZE) |
| 4 | [Video V04](https://www.youtube.com/watch?v=yeEtRakIqaE) |
| 5 | [Video V05](https://www.youtube.com/watch?v=jFxy3yA_kso) |
| 6 | [Video V06](https://www.youtube.com/watch?v=v90u8u5tY4A) |
| 7 | [Video V07](https://www.youtube.com/watch?v=K0J774huqTQ&t=722s) |
| 8 | [Video V08](https://www.youtube.com/watch?v=NiDCWR_RqC8) |
| 9 | [Video V09](https://www.youtube.com/watch?v=WSEACLDBfgU&t=5s) |

Danh sách gồm 9 nguồn đã ghi nhận. Nguồn thứ 10, quyền sử dụng và ánh xạ từng clip cần được xác minh.

Danh sách nguồn: [source_candidates.csv](source_candidates.csv).
Hồ sơ từng clip: [sources.csv](sources.csv).
