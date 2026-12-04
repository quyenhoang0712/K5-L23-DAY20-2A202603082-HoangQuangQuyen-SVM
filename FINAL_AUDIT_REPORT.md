# FINAL_AUDIT_REPORT — Day 20 Road/SVM

**Ngày kiểm toán:** 04/12/2026  
**Kết luận lô dữ liệu:** **HOLD** (tạm giữ, chưa đủ điều kiện Release; không kết luận Rework vì chưa có lỗi nặng đã xác nhận hay tỷ lệ lỗi chính > 5%).

---

## 1. Phạm vi tiếp quản từ Codex

Khi tiếp quản, Codex đã hoàn thành khung kiểm tra tự động và bộ báo cáo sơ bộ, nhưng dừng lại trước khi hoàn tất:
- Còn thiếu `validation_report.md` (được tham chiếu trong `README.md`, `final_report.md` và `qc/validate_package.py`).
- Còn `7` bản ghi `INVALID_GEOMETRY` (`6` polygon `drivable` visible tự giao + `1` mốc `outside=1` kế thừa hình lỗi tại `c8` track `14` f17) chưa được sửa trên bản sao làm việc và chưa có nhật ký trước/sau.
- Chưa có `.gitignore`, còn rác `.DS_Store` (kể cả trong index git), chưa có `FINAL_AUDIT_REPORT.md`, và các tài liệu/PDF/slide cần đồng bộ với kết quả sửa hình học.

Trong đợt tiếp quản này, toàn bộ kết quả có sẵn của Codex và dữ liệu gốc (`frames/`, `results/prelabel_v4/`, `results/iaa/`) được giữ nguyên vẹn; không chạy lại model, không tạo số liệu giả, không tự ký `qc2_sheet.csv` và không tự xác nhận phê duyệt của coach.

---

## 2. Những phần đã hoàn thành trong đợt tiếp quản

1. **Sửa lỗi hình học polygon có căn cứ trên bản sao làm việc (`qc/fix_polygons.py`)**:
   - Đã tạo bản sao làm việc tại `results/working_labels/{clip}/{clip}_remediated.xml` mà không ghi đè `results/prelabel_v4/`.
   - Đã kiểm tra hình ảnh gốc, tọa độ đỉnh và các frame liền kề để sửa `6` polygon `drivable` visible + `1` mốc `outside=1` (`EC-09`..`EC-14`):
     - `EC-09` (`c1`, track `6`, f13): bỏ 3 đỉnh gai vỉa hè (`23..25`), `30 → 27` đỉnh, diện tích `310093.00 → 310014.00` px², `IoU vs make_valid = 0.9994`.
     - `EC-10` (`c3`, track `6`, f9): bỏ đỉnh vượt (`15`), `35 → 34` đỉnh, diện tích `240369.00 → 240379.50` px², `IoU vs make_valid = 1.0000`.
     - `EC-11` (`c3`, track `42`, f15): bỏ thùy phụ 55 px² sau cọc tiêu (`0..3`), `18 → 14` đỉnh, diện tích `2048.50 → 1986.00` px², `IoU vs make_valid = 0.9695`.
     - `EC-12` (`c5`, track `29`, f1): bỏ thùy phải trên cỏ/xe đỗ (`12..16`) khớp với `f00/f02/f03` (`x <= 1098`), `31 → 26` đỉnh, diện tích `7552.50 → 6512.50` px², `IoU vs make_valid = 0.8623`.
     - `EC-13` (`c8`, track `14`, f16 và mốc `outside=1` f17): gỡ nút thắt cổ chai tại đỉnh `2` và `15`, giữ nguyên `17` đỉnh, diện tích `2490.00 → 2619.50` px², `IoU vs make_valid = 0.9508`.
     - `EC-14` (`c10`, track `12`, f9): bỏ gai đứng đỉnh `19`, `37 → 36` đỉnh, diện tích `180550.50 → 180580.50` px², `IoU vs make_valid = 0.9998`.
   - Lưu đầy đủ nhật ký trước/sau tại `results/final_qc/geometry_fix_log.csv` và `results/final_qc/geometry_fix_log.md`.
2. **Chạy lại Final QC trên bản sao làm việc (`qc/final_qc.py`)**:
   - `results/final_qc/` (V4 gốc): giữ nguyên `ERROR: 7`, `REVIEW: 1.400` (mã thoát `1`).
   - `results/final_qc_remediated/` (bản làm việc): `ERROR: 0`, `REVIEW: 1.409` (`REAPPEARANCE: 149`, `SINGLE_FRAME: 716`, `SHAPE_JUMP: 544`, tăng `+9` chuyển tiếp Hausdorff đo được sau khi 5 polygon đa frame trở nên hợp lệ), mã thoát `0`.
3. **Hoàn thiện hồ sơ, báo cáo, PDF, slide và validator**:
   - Tạo `validation_report.md`; cập nhật đồng bộ `edge_cases.csv`, `changelog.md`, `decision.md`, `calibration/`, `iaa_report.md`, `prelabel_report.md`, `final_report.md`, `README.md`, `guideline_v1.pdf` (2 trang) và `present.pdf` (5 slide).
   - Mở rộng `qc/validate_package.py` và `tests/test_final_qc.py` để xác thực cả V4 gốc lẫn bản làm việc `results/working_labels/` và log sửa hình học.
   - Dọn `.DS_Store`, thêm `.gitignore`.

---

## 3. Đối chiếu từng yêu cầu của đề bài Day 20

| Hạng mục / Yêu cầu đề bài | Trạng thái | Bằng chứng & Nguyên nhân cụ thể |
|---|---|---|
| **Task 0 · Thu thập & chuẩn hóa 10 clip × 20 frame (200 ảnh, 1280 px)** | **ĐẠT MỘT PHẦN** | Đủ 10 clip × 20 frame JPG rộng `1280 px`, khớp SHA-256 trong `frame_map.csv` (`contact_sheet.jpg` đã tạo). **Chưa đạt QCD-25 & QCD-27**: `sources.csv` trống `source_type`, `url_or_owner`, `licence_or_consent`, `overlap` ở `10/10` clip; `200/200` ảnh đặt tên `frame_XXXXXX.jpg` thay vì `{nhom}_cXX_NNN.jpg`. |
| **Task 1 · Guideline v0 một trang + chọn 4–5 lớp + vùng bỏ qua** | **ĐẠT MỘT PHẦN** | Đã có `guideline_v0.pdf` (1 trang, tóm lược hồi cứu từ `guideline_day20.docx` và schema V4 `labels.json`). Thiếu biên bản gán thử 3 frame và bản v0 ký trước Round 1. |
| **Task 2 · Pre-label & đánh giá giữ/sửa/xoá/bỏ sót** | **ĐẠT MỘT PHẦN** | Mask2Former, YOLO11m, SAM3 hoàn thành `200/200` frame (`2.872` lượt nhãn visible, `1.215 → 1.084` track, `131` nối); YOLOP lỗi thiếu `prefetch_generator`. **Chưa đạt phần người chấm**: `1.215` dòng `review_original.csv` để trống `review_action` (gồm `100` dòng `pilot_first10=yes`), `10/10` `missed_original.csv` rỗng và chưa chốt `pilot` trong `run_config.json`. |
| **Task 3 · Round 1 gán nhãn độc lập (`cvat_export/`)** | **CHƯA ĐẠT** | Chưa có thư mục `cvat_export/` chứa file CVAT XML export độc lập của từng annotator cho 2 overlap clip và 8 clip riêng. |
| **Task 4 · Đo đồng thuận IAA v0 (F1, polyline dev, kappa, ID switch, flicker)** | **CHƯA ĐẠT (IAA người–người)** / **ĐẠT (đối chiếu máy)** | Đã chạy tái lập đối chiếu máy Original vs AutoFix (`90` tệp tại `results/iaa/`): `F1 = 1,000`, `dev = 0 px`, `119` ứng viên đổi ánh xạ ID, `0` flicker trên `1.383/1.502` cặp thuộc tính. Tuy nhiên **không thể thay thế IAA người–người**; F1, kappa, ID switch, flicker độc lập đều `N/A` do thiếu `cvat_export/` và chưa xác nhận 2 overlap. |
| **Task 5 · Edge cases (≥5), Form đề xuất (≥3), Guideline v1 + Changelog** | **ĐẠT MỘT PHẦN** | Đủ `14` ca trong `edge_cases.csv` (`EC-01..08` calibration + `EC-09..14` lỗi hình học đã sửa trên working copy), `3` form nháp (`CR-DAY20-01..03`), `guideline_v1.pdf` và `changelog.md`. **Chưa đạt cổng duyệt**: chưa có biên nhận gửi Google Form lớp, mã CR thật và phản hồi `Approve` của coach; `EC-01..08` vẫn `PENDING_VISUAL_REVIEW`. |
| **Task 6 · Round 2, team-gold, IAA v1, Phiếu QC 2 (≥60 nhãn private) & Decision** | **ĐẠT MỘT PHẦN** | Đã sinh phiếu `qc2_sheet.csv` `80` nhãn (`8/clip`, phủ đủ 5 lớp và 46 tổ hợp), sửa sạch `7` lỗi `INVALID_GEOMETRY` trên `results/working_labels/` (`0 ERROR`), hoàn thiện `decision.md` 5 dòng đúng quy tắc. **Chưa đạt cổng con người**: `80/80` dòng QC2 còn `PENDING` (`0/60` nhãn private đã ký), thiếu `team-gold` và IAA v1. |
| **Task 7 · Slide thuyết trình 5 trang (`present.pdf`)** | **ĐẠT** | Đủ 5 slide đúng khuôn Lab §7, toàn bộ số liệu nhất quán với báo cáo, không chứa ảnh chưa làm mờ biển số/mặt người. |
| **Kiểm tra tự động & Unit tests (`qc/`)** | **ĐẠT (mã kiểm)** / **HOLD (cổng dữ liệu)** | Unit test đạt `11/11` (`exit 0`). Final QC trên bản làm việc đạt `0 ERROR` (`exit 0`). `qc/validate_package.py` kiểm khớp toàn bộ snapshot và trả `exit 1` trung thực vì còn thiếu `sources.csv`, `cvat_export/`, `QCD-27` và chữ ký QC2. |

---

## 4. Kiểm chứng tính nhất quán số liệu trên toàn bộ tài liệu

Các chỉ số sau đồng nhất hoàn toàn trên `README.md`, `final_report.md`, `validation_report.md`, `iaa_report.md`, `prelabel_report.md`, `decision.md`, `changelog.md`, `calibration/*`, `guideline_v1.pdf`, `present.pdf`, `results/final_qc/summary.json` và `results/final_qc_remediated/summary.json`:
- Tổng số clip / frame: `10` clip × `20` frame = `200` ảnh (`1280×720` cho c1–c9, `1280×674` cho c10).
- Pre-label V4: `2.872` lượt nhãn visible (`315` lane, `155` road_curb, `324` drivable, `825` traffic_light, `1.253` traffic_sign); `1.215 → 1.084` track (`131` nối); `891 → 716` singleton; `2.189` dòng cờ V4; `119` ứng viên đổi ánh xạ ID; `2.402` cặp IoU + `470` cặp polyline (`F1 = 1,000`).
- Final QC bản V4 gốc: `7` `ERROR` (`INVALID_GEOMETRY`), `1.400` `REVIEW` (`716` `SINGLE_FRAME`, `149` `REAPPEARANCE`, `535` `SHAPE_JUMP`).
- Final QC bản làm việc (`results/working_labels/`): `0` `ERROR`, `1.409` `REVIEW` (`716` `SINGLE_FRAME`, `149` `REAPPEARANCE`, `544` `SHAPE_JUMP`).
- Mẫu `qc2_sheet.csv`: `80` dòng (`8/clip`; `13` lane, `13` road_curb, `21` drivable, `17` traffic_light, `16` traffic_sign), `80/80` `PENDING`.

---

## 5. Quyết định cuối cùng & việc cần làm để mở HOLD

**Quyết định: HOLD.**  
Để chuyển từ `HOLD` sang xét `RELEASE` (hoặc `REWORK` nếu lỗi chính > 5% / phát hiện lỗi nặng):
1. **Data lead**: điền đầy đủ nguồn, bản quyền/đồng thuận và phân bổ `2 overlap / 8 private` vào `sources.csv` (`QCD-25`); chuẩn hóa tên file ảnh theo quy ước khóa (`QCD-27`) nếu lớp yêu cầu nộp lại `frames/`.
2. **Annotator & Reviewer**: lấy bản làm việc đã sạch lỗi hình học (`results/working_labels/`) đưa vào CVAT, thực hiện Round 1 & Round 2 độc lập, xuất đầy đủ `cvat_export/` kèm `team-gold`, tính IAA thực v0→v1, điền đánh giá pilot (`review_original.csv`, `missed_original.csv`), và ký tối thiểu `60` nhãn private trên `qc2_sheet.csv`.
3. **Guideline owner & Coach**: gửi 3 đề xuất (`CR-DAY20-01..03`) lên form chính thức của lớp, ghi mã form thật và quyết định của coach vào `changelog.md` và `edge_cases.csv`.
