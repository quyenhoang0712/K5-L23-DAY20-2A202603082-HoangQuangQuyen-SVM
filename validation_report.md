# Báo cáo kiểm tra gói nộp Day 20 Road/SVM

<!-- QC2_REVIEW_UPDATE_START -->

**Cập nhật kết quả QC lượt 2 — 04/12/2026.** QC2: **PASS theo xác nhận của nhóm**; phiếu đã ghi 80/80 PASS, 0/80 FAIL, lỗi nặng 0, major 0/80 (0.0%), minor 0.

Phạm vi: bản `results/working_labels/` (0 ERROR tự động, 1.409 REVIEW lịch sử). Kết quả QC2 không thay thế IAA người–người, hồ sơ nguồn, phê duyệt coach hoặc Team-Gold. Do chưa có phân bổ 2 overlap / 8 private đã xác nhận, cổng ≥60 nhãn private và quyết định toàn lô HOLD vẫn được giữ nguyên.

<!-- QC2_REVIEW_UPDATE_END -->

**Trạng thái tổng hợp: HOLD (04/12/2026).** Tài liệu này tổng hợp kết quả kiểm tra tự động trên cả hồ sơ V4 gốc (`results/prelabel_v4/`) và bản sao làm việc đã sửa hình học (`results/working_labels/`), đối chiếu theo [đặc tả kiểm tra gói](qc/validate_package.py) và quy tắc Mục 7 của đề bài.

## 1. Kết quả kiểm tra tự động

Kết quả mã thoát và unit test dưới đây là kết quả đã lưu trước khi cập nhật phiếu QC2; chưa chạy lại validator sau lần cập nhật báo cáo này.

| Lệnh / Phép kiểm | Đối tượng | Kết quả | Mã thoát | Ghi chú |
|---|---|---|---:|---|
| `qc/final_qc.py` (mặc định V4 gốc) | `results/prelabel_v4/{clip}/{clip}_autofix.xml` | `ERROR: 7`, `REVIEW: 1400` | `1` | 6 polygon visible + 1 mốc `outside=1` (`c8` track `14` f17) tự giao |
| `qc/fix_polygons.py` + `qc/final_qc.py` (working copy) | `results/working_labels/{clip}/{clip}_remediated.xml` | `ERROR: 0`, `REVIEW: 1409` | `0` | Sửa sạch 7 bản ghi tự giao; mở khóa đo Hausdorff thêm 9 chuyển tiếp (`SHAPE_JUMP: 535 → 544`) |
| `qc/validate_package.py` | Toàn bộ gói nộp | Chưa đạt cổng release | `1` | Thiếu `cvat_export/`, `sources.csv` thiếu chứng từ 10/10 clip, 200 ảnh lệch QCD-27, QC2 ghi nhận 80/80 PASS theo xác nhận của nhóm; chưa xác định phần mẫu private |
| `unittest discover -s tests -v` | Bộ unit test QC | Đạt toàn bộ test | `0` | Kiểm tra schema, đối chiếu hình học, bất biến thuộc tính, hash ảnh, kiểm tra phiếu QC2 và sửa polygon |

## 2. Trạng thái từng hạng mục bắt buộc (Lab §7)

| Hạng mục | Trạng thái hiện tại | Cổng kiểm / Nguyên nhân |
|---|---|---|
| `frames/` (200 JPG) & `frame_map.csv` | Có đủ 200 ảnh, khớp SHA-256 pixel | **QCD-27 chưa đạt**: 200/200 tên file dạng `frame_XXXXXX.jpg`, chưa theo mẫu `{nhom}_cXX_NNN.jpg` |
| `sources.csv` | Có đủ 10 dòng (`c01`–`c10`), đúng 11 cột | **QCD-25 chưa đạt**: 10/10 clip trống `source_type`, `url_or_owner`, `licence_or_consent`, `overlap` |
| `contact_sheet.jpg` | Đã tạo (200 thumbnail, `2880×895`) | Phục vụ kiểm tra nội bộ; không thay thế làm mờ biển số/mặt người nếu công bố ngoài nhóm |
| `guideline_v0.pdf` & `guideline_v1.pdf` | Đủ 1 trang (v0) & 2 trang (v1) | v0 là tóm lược hồi cứu; v1 là bản trình duyệt, 3 CR nháp chờ coach duyệt |
| `changelog.md` | Có đủ đối chiếu phạm vi và 3 CR nháp | Chưa có mã form thật do lớp cấp và phản hồi `Approve` của coach |
| `cvat_export/` | **Thiếu** | Chưa có file XML export độc lập theo annotator cho v0/v1 và chưa có `team-gold` |
| `iaa_report.md` & `results/iaa/` | Có đủ 90 tệp đối chiếu Original vs AutoFix | F1 = 1,000 là đối chiếu hai bản máy; IAA người–người độc lập (F1, kappa, ID switch, flicker) vẫn `N/A` |
| `prelabel_report.md` & `results/prelabel_v4/` | Đủ log V4 gốc (3/4 model chạy 200/200, YOLOP lỗi) | Các cột `review_action`, `missed_original.csv` chưa điền; chưa có đánh giá 10 track pilot |
| `edge_cases.csv` & `calibration/` | Có 14 ca (`EC-01`–`EC-14`) & 3 CR nháp | `EC-09`–`EC-14` đã sửa trên `results/working_labels/`; `EC-01`–`EC-08` chờ kiểm ảnh; 3 CR chờ gửi form và coach duyệt |
| `qc2_sheet.csv` | Đủ 80 dòng (8/clip, phủ 5 lớp & 46 tổ hợp) | QC2 ghi nhận 80/80 PASS theo xác nhận của nhóm; chưa xác định phần mẫu private; xem xác nhận QC2 và phiếu chi tiết; chưa xác nhận phân bổ private |
| `decision.md` | Đủ memo 5 dòng, kết luận **HOLD** | Khớp dữ liệu thực tế và ngoại lệ QCD-25 / ca chờ coach |
| `present.pdf` | Đủ 5 slide đúng khuôn Lab §7 | Trình bày bảng số liệu trung thực, không dùng ảnh chưa làm mờ biển số/mặt người |

## 3. Lưu trữ trước/sau sửa lỗi hình học

- Bản V4 gốc (`results/prelabel_v4/{clip}/{clip}_autofix.xml`) và bộ đối chiếu `results/iaa/` được giữ nguyên vẹn làm hồ sơ gốc.
- Bản sao làm việc (`results/working_labels/{clip}/{clip}_remediated.xml`) sửa 6 polygon `drivable` visible + 1 mốc `outside=1` tại `c8` track `14` f17, chi tiết tại [nhật ký CSV](results/final_qc/geometry_fix_log.csv), [nhật ký Markdown](results/final_qc/geometry_fix_log.md) và [tổng kiểm sau sửa](results/final_qc_remediated/summary.json).
