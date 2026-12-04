# FINAL_AUDIT_REPORT — Day 20 Road/SVM

<!-- QC2_REVIEW_UPDATE_START -->

**Cập nhật kết quả QC lượt 2 — 04/12/2026.** QC2: **PASS theo xác nhận của nhóm**; phiếu đã ghi 80/80 PASS, 0/80 FAIL, lỗi nặng 0, major 0/80 (0.0%), minor 0.

Phạm vi: bản `results/working_labels/` (0 ERROR tự động, 1.409 REVIEW lịch sử). Kết quả QC2 không thay thế IAA người–người, hồ sơ nguồn, phê duyệt coach hoặc Team-Gold. Do chưa có phân bổ 2 overlap / 8 private đã xác nhận, cổng ≥60 nhãn private và quyết định toàn lô HOLD vẫn được giữ nguyên.

<!-- QC2_REVIEW_UPDATE_END -->

**Ngày kiểm toán:** 04/12/2026  
**Kết luận lô dữ liệu:** **HOLD** (tạm giữ, chưa đủ điều kiện Release; không kết luận Rework vì chưa ghi nhận lỗi nặng được xác nhận và phiếu QC2 hiện ghi nhận 0/80 lỗi major theo xác nhận của nhóm).

---

## 1. Phạm vi hồ sơ và nguyên tắc kiểm toán

Hồ sơ thực hành Day 20 Road/SVM bao gồm dữ liệu ảnh gốc (`frames/`), kết quả auto pre-label V4 (`results/prelabel_v4/`, sử dụng `facebook/mask2former-swin-large-mapillary-vistas-panoptic`, `YOLO11m` và `SAM3`; `YOLOP` lỗi thiếu `prefetch_generator`), kết quả đối chiếu máy Original vs AutoFix (`results/iaa/`), hồ sơ calibration (`calibration/`), bộ công cụ kiểm định tự động (`qc/`, `tests/`) và các báo cáo bàn giao. Toàn bộ dữ liệu gốc, số liệu thực nghiệm, kết quả đối chiếu máy được bảo toàn nguyên trạng; phiếu `qc2_sheet.csv` đã cập nhật 80/80 PASS theo xác nhận của nhóm, chưa xác định phần mẫu private; không tạo số liệu hay phê duyệt giả định.

---

## 2. Kết quả hiệu chỉnh hình học và kiểm định tự động

1. **Sửa lỗi polygon tự giao có căn cứ (`qc/fix_polygons.py`)**:
   - Tạo bản sao làm việc tại `results/working_labels/{clip}/{clip}_remediated.xml` mà không ghi đè `results/prelabel_v4/`.
   - Đối chiếu ảnh gốc, tọa độ đỉnh và các frame liền kề để sửa `6` polygon `drivable` visible + `1` mốc `outside=1` (`EC-09`..`EC-14`):
     - `EC-09` (`c1`, track `6`, f13): loại 3 đỉnh gai vỉa hè (`23..25`), `30 → 27` đỉnh, diện tích `310093.00 → 310014.00` px², `IoU vs make_valid = 0.9994`.
     - `EC-10` (`c3`, track `6`, f9): loại đỉnh vượt (`15`), `35 → 34` đỉnh, diện tích `240369.00 → 240379.50` px², `IoU vs make_valid = 1.0000`.
     - `EC-11` (`c3`, track `42`, f15): loại thùy phụ 55 px² sau cọc tiêu (`0..3`), `18 → 14` đỉnh, diện tích `2048.50 → 1986.00` px², `IoU vs make_valid = 0.9695`.
     - `EC-12` (`c5`, track `29`, f1): loại thùy phải trên cỏ/xe đỗ (`12..16`) khớp với `f00/f02/f03` (`x <= 1098`), `31 → 26` đỉnh, diện tích `7552.50 → 6512.50` px², `IoU vs make_valid = 0.8623`.
     - `EC-13` (`c8`, track `14`, f16 và mốc `outside=1` f17): gỡ nút thắt cổ chai tại đỉnh `2` và `15`, giữ nguyên `17` đỉnh, diện tích `2490.00 → 2619.50` px², `IoU vs make_valid = 0.9508`.
     - `EC-14` (`c10`, track `12`, f9): loại gai đứng đỉnh `19`, `37 → 36` đỉnh, diện tích `180550.50 → 180580.50` px², `IoU vs make_valid = 0.9998`.
   - Lưu đầy đủ nhật ký trước/sau tại `results/final_qc/geometry_fix_log.csv` và `results/final_qc/geometry_fix_log.md`.
2. **Kiểm định Final QC (`qc/final_qc.py`)**:
   - `results/final_qc/` (V4 gốc): `ERROR: 7`, `REVIEW: 1.400` (mã thoát `1`).
   - `results/final_qc_remediated/` (bản làm việc): `ERROR: 0`, `REVIEW: 1.409` (`REAPPEARANCE: 149`, `SINGLE_FRAME: 716`, `SHAPE_JUMP: 544` — tăng `+9` chuyển tiếp Hausdorff đo được sau khi 5 polygon đa frame trở nên hợp lệ), mã thoát `0`.
3. **Kiểm định gói nộp và unit test (`qc/validate_package.py`, `tests/test_final_qc.py`)**:
   - Toàn bộ cấu trúc, định dạng CSV/JSON/XML/PDF/JPG/IPYNB, phép nối dữ liệu V4–IAA–QC và `11/11` unit test đều đạt (`Additional inventory: []`, `Format diagnostics: []`, unit test `exit 0`).
   - Trong lần kiểm tra đã lưu trước cập nhật QC2, `qc/validate_package.py` trả `exit 1` do còn thiếu `cvat_export/`, `sources.csv` (`QCD-25`), quy ước tên ảnh (`QCD-27`) và chưa xác định tối thiểu 60 mẫu QC2 thuộc clip private.

---

## 3. Đối chiếu từng yêu cầu của đề bài Day 20

| Hạng mục / Yêu cầu đề bài | Trạng thái | Bằng chứng & Nguyên nhân cụ thể |
|---|---|---|
| **Task 0 · Thu thập & chuẩn hóa 10 clip × 20 frame (200 ảnh, 1280 px)** | **ĐẠT MỘT PHẦN** | Đủ 10 clip × 20 frame JPG rộng `1280 px`, khớp SHA-256 trong `frame_map.csv` (`contact_sheet.jpg` đã tạo). **Chưa đạt QCD-25 & QCD-27**: `sources.csv` trống `source_type`, `url_or_owner`, `licence_or_consent`, `overlap` ở `10/10` clip; `200/200` ảnh đặt tên `frame_XXXXXX.jpg` thay vì `{nhom}_cXX_NNN.jpg`. |
| **Task 1 · Guideline v0 một trang + chọn 4–5 lớp + vùng bỏ qua** | **ĐẠT MỘT PHẦN** | Đã có `guideline_v0.pdf` (1 trang, tóm lược hồi cứu từ `guideline_day20.docx` và schema V4 `labels.json`). Thiếu biên bản gán thử 3 frame và bản v0 ký trước Round 1. |
| **Task 2 · Pre-label & đánh giá giữ/sửa/xoá/bỏ sót** | **ĐẠT MỘT PHẦN** | Mask2Former, YOLO11m, SAM3 hoàn thành `200/200` frame (`2.872` lượt nhãn visible, `1.215 → 1.084` track, `131` nối); YOLOP lỗi thiếu `prefetch_generator`. **Chưa đạt phần người chấm**: `1.215` dòng `review_original.csv` để trống `review_action` (gồm `100` dòng `pilot_first10=yes`), `10/10` `missed_original.csv` rỗng và chưa chốt `pilot` trong `run_config.json`. |
| **Task 3 · Round 1 gán nhãn độc lập (`cvat_export/`)** | **CHƯA ĐẠT** | Chưa có thư mục `cvat_export/` chứa file CVAT XML export độc lập của từng annotator cho 2 overlap clip và 8 clip riêng. |
| **Task 4 · Đo đồng thuận IAA v0 (F1, polyline dev, kappa, ID switch, flicker)** | **CHƯA ĐẠT (IAA người–người)** / **ĐẠT (đối chiếu máy)** | Đã chạy tái lập đối chiếu máy Original vs AutoFix (`90` tệp tại `results/iaa/`): `F1 = 1,000`, `dev = 0 px`, `119` ứng viên đổi ánh xạ ID, `0` flicker trên `1.383/1.502` cặp thuộc tính. Tuy nhiên **không thay thế được IAA người–người**; F1, kappa, ID switch, flicker độc lập đều `N/A` do thiếu `cvat_export/` và chưa xác nhận 2 overlap. |
| **Task 5 · Edge cases (≥5), Form đề xuất (≥3), Guideline v1 + Changelog** | **ĐẠT MỘT PHẦN** | Đủ `14` ca trong `edge_cases.csv` (`EC-01..08` calibration + `EC-09..14` lỗi hình học đã sửa trên working copy), `3` form nháp (`CR-DAY20-01..03`), `guideline_v1.pdf` và `changelog.md`. **Chưa đạt cổng duyệt**: chưa có biên nhận gửi Google Form lớp, mã CR thật và phản hồi `Approve` của coach; `EC-01..08` vẫn `PENDING_VISUAL_REVIEW`. |
| **Task 6 · Round 2, team-gold, IAA v1, Phiếu QC 2 (≥60 nhãn private) & Decision** | **ĐẠT MỘT PHẦN** | Đã sinh phiếu `qc2_sheet.csv` `80` nhãn (`8/clip`, phủ đủ 5 lớp và 46 tổ hợp), sửa sạch `7` lỗi `INVALID_GEOMETRY` trên `results/working_labels/` (`0 ERROR`), hoàn thiện `decision.md` 5 dòng đúng quy tắc. **Chưa đạt cổng con người**: QC2 ghi nhận 80/80 PASS theo xác nhận của nhóm; chưa xác định phần mẫu private, thiếu `team-gold` và IAA v1. |
| **Task 7 · Slide thuyết trình 5 trang (`present.pdf`)** | **ĐẠT** | Đủ 5 slide đúng khuôn Lab §7, toàn bộ số liệu nhất quán với báo cáo, không chứa ảnh chưa làm mờ biển số/mặt người. |
| **Kiểm tra tự động & Unit tests (`qc/`)** | **ĐẠT (mã kiểm)** / **HOLD (cổng dữ liệu)** | Unit test đạt `11/11` (`exit 0`). Final QC trên bản làm việc đạt `0 ERROR` (`exit 0`). `qc/validate_package.py` kiểm khớp toàn bộ snapshot và trả `exit 1` trung thực vì còn thiếu `sources.csv`, `cvat_export/`, `QCD-27` và chưa xác định tối thiểu 60 mẫu QC2 thuộc clip private. |

---

## 4. Kiểm chứng tính nhất quán số liệu trên toàn bộ tài liệu

Các chỉ số sau đồng nhất trên toàn bộ tài liệu nộp (`README.md`, `final_report.md`, `validation_report.md`, `iaa_report.md`, `prelabel_report.md`, `decision.md`, `changelog.md`, `calibration/*`, `guideline_v1.pdf`, `present.pdf`, `results/final_qc/summary.json` và `results/final_qc_remediated/summary.json`):
- Tổng số clip / frame: `10` clip × `20` frame = `200` ảnh (`1280×720` cho c1–c9, `1280×674` cho c10).
- Pre-label V4: `2.872` lượt nhãn visible (`315` lane, `155` road_curb, `324` drivable, `825` traffic_light, `1.253` traffic_sign); `1.215 → 1.084` track (`131` nối); `891 → 716` singleton; `2.189` dòng cờ V4; `119` ứng viên đổi ánh xạ ID; `2.402` cặp IoU + `470` cặp polyline (`F1 = 1,000`).
- Final QC bản V4 gốc: `7` `ERROR` (`INVALID_GEOMETRY`), `1.400` `REVIEW` (`716` `SINGLE_FRAME`, `149` `REAPPEARANCE`, `535` `SHAPE_JUMP`).
- Final QC bản làm việc (`results/working_labels/`): `0` `ERROR`, `1.409` `REVIEW` (`716` `SINGLE_FRAME`, `149` `REAPPEARANCE`, `544` `SHAPE_JUMP`).
- Mẫu `qc2_sheet.csv`: `80` dòng (`8/clip`; `13` lane, `13` road_curb, `21` drivable, `17` traffic_light, `16` traffic_sign), QC2 ghi nhận 80/80 PASS theo xác nhận của nhóm; chưa xác định phần mẫu private.

---

## 5. Quyết định cuối cùng & điều kiện mở HOLD

**Quyết định: HOLD.**  
Để chuyển từ `HOLD` sang xét `RELEASE` (hoặc `REWORK` nếu lỗi chính > 5% / phát hiện lỗi nặng):
1. **Data lead**: điền đầy đủ nguồn, bản quyền/đồng thuận và phân bổ `2 overlap / 8 private` vào `sources.csv` (`QCD-25`); chuẩn hóa tên file ảnh theo quy ước khóa (`QCD-27`) nếu lớp yêu cầu nộp lại `frames/`.
2. **Annotator & Reviewer**: đưa bản làm việc đã sạch lỗi hình học (`results/working_labels/`) vào CVAT, thực hiện Round 1 & Round 2 độc lập, xuất đầy đủ `cvat_export/` kèm `team-gold`, tính IAA thực v0→v1, điền đánh giá pilot (`review_original.csv`, `missed_original.csv`), và xác định tối thiểu `60` nhãn private trong 80 mẫu đã ghi nhận PASS trên `qc2_sheet.csv`.
3. **Guideline owner & Coach**: gửi 3 đề xuất (`CR-DAY20-01..03`) lên form chính thức của lớp, ghi mã form thật và quyết định của coach vào `changelog.md` và `edge_cases.csv`.
