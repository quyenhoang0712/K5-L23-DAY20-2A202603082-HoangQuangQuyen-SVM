# Day 20 Road/SVM · Hoàng Quang Quyền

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


**HOLD · 04/12/2026.** Đã kiểm 200 frame và 2.872 lượt nhãn AutoFix. Trên bản sao làm việc ([`results/working_labels`](results/working_labels)), 6 polygon visible tự giao cùng 1 mốc `outside=1` kế thừa đã được sửa sạch (`INVALID_GEOMETRY: 7 → 0`, `ERROR: 0`) trong khi giữ nguyên bản V4 gốc ([`results/prelabel_v4`](results/prelabel_v4)). Lô vẫn ở trạng thái **HOLD** do thiếu chứng từ nguồn 10/10 clip (`QCD-25`), lệch tên file ảnh (`QCD-27`), thiếu `cvat_export/` độc lập và `team-gold`, QC2 ghi nhận 80/80 PASS theo xác nhận của nhóm; chưa xác định phần mẫu private, và 3 đề xuất guideline chờ coach duyệt. [Memo quyết định](decision.md) · [Báo cáo thực nghiệm](final_report.md) · [Báo cáo kiểm tra gói nộp](validation_report.md) · [Kiểm toán bàn giao cuối](FINAL_AUDIT_REPORT.md)

| Công việc | Mở hồ sơ |
|---|---|
| Tra ảnh và chỉ số CVAT (0–19) | [200 JPG](frames) · [Bảng ánh xạ và hash](results/prelabel_v4/frame_map.csv) · [Contact sheet nội bộ](contact_sheet.jpg) · [Sổ nguồn chờ bổ sung](sources.csv) |
| Đọc quy tắc, ca khó và thay đổi | [v0 tóm lược](guideline_v0.pdf) · [v1 trình duyệt](guideline_v1.pdf) · [Changelog](changelog.md) · [14 ca có tham chiếu ảnh/XML](edge_cases.csv) · [Ba đề xuất nháp](calibration/change_requests_DRAFT.csv) |
| Đối chiếu kết quả | [Pre-label](prelabel_report.md) · [Đồng thuận và giới hạn](iaa_report.md) · [Kết quả V4 gốc](results/prelabel_v4) · [Đối chiếu theo clip](results/iaa) |
| Sửa hình học, QC và trình bày | [Nhật ký sửa polygon](results/final_qc/geometry_fix_log.csv) · [Bản làm việc (0 ERROR)](results/working_labels) · [Tổng kiểm V4 gốc](results/final_qc/summary.json) · [Tổng kiểm sau sửa](results/final_qc_remediated/summary.json) · [Phiếu QC2](qc2_sheet.csv) · [5 slide](present.pdf) |

## Chạy kiểm tra tại thư mục gốc

Dùng Python 3.12+, Pillow, Shapely, pypdf và nbformat. Có thể chạy Final QC trên cả V4 gốc lẫn bản làm việc đã sửa hình học (`results/working_labels`).

```sh
qc_env=$(mktemp -d)
python3 -m venv "$qc_env/venv"
"$qc_env/venv/bin/python" -m pip install -r requirements.txt
"$qc_env/venv/bin/python" -B qc/final_qc.py --out "$qc_env/run_v4"
"$qc_env/venv/bin/python" -B qc/final_qc.py --candidate-dir results/working_labels --candidate-pattern "{clip}/{clip}_remediated.xml" --out "$qc_env/run_remediated"
"$qc_env/venv/bin/python" -B qc/validate_package.py
"$qc_env/venv/bin/python" -B -m unittest discover -s tests -v
```

Theo lần kiểm tra đã lưu trước cập nhật QC2, Final QC trả `1` trên V4 gốc (`7 ERROR`) và `0` trên bản làm việc (`0 ERROR`, `1.409 REVIEW`). Validator gói (`qc/validate_package.py`) trả `1` do vẫn còn thiếu `cvat_export/`, `sources.csv`, `QCD-27` và chưa xác định tối thiểu 60 mẫu QC2 thuộc clip private. Bộ unit test trả `0`. [Mã sửa polygon](qc/fix_polygons.py) · [Mã Final QC](qc/final_qc.py) · [Validator gói](qc/validate_package.py)

## Cách điền QC2

Mỗi dòng là một nhãn visible xác định bởi clip, frame và track_id của `{clip}_autofix.xml` (và đối chiếu thêm trên bản làm việc `{clip}_remediated.xml` đối với ca `c8` f16 track `14`). Mở JPG ở `source_path`, đối chiếu hình học và thuộc tính trong XML rồi xem các frame liền kề. `auto_*` cho biết kết quả từng phép kiểm bằng máy. `NO_FLAG` nghĩa là phép kiểm không phát cờ trên dòng đó. `REVIEW` yêu cầu xem ảnh. `ERROR` có bằng chứng cấu trúc trên bản V4 gốc. `v4_flags` giữ cờ lịch sử cả cấp track và cấp frame. Phiếu được lấy mẫu cố định theo class và clip, không dùng phân bố lỗi trong mẫu để ước lượng toàn lô.

Reviewer điền sáu trường `manual_*` cho từng tiêu chí bằng `PASS`, `FAIL` hoặc `N/A` kèm lý do khi không áp dụng. Điền `manual_verdict`, `reviewer` và `evidence_note` sau khi kiểm. Nếu `FAIL`, ghi mã theo phiếu lớp và mức `heavy`, `major` hoặc `minor`. QCV-21/22/23/24 lần lượt dành cho ID, flicker, hình giật và vòng đời/che khuất. Đối chiếu mã QC1-01…12, QC2-13…20 với phiếu gốc của lớp khi phân mức. QCD-25…27 kiểm ở cấp dữ liệu. Sau khi xác nhận hai overlap, chỉ tính các dòng clip riêng đã ký vào mẫu kiểm của Task 6.

Ảnh và contact sheet dành cho kiểm tra nội bộ. Bản trình bày chỉ dùng bảng số liệu và mô tả ca. Các tệp trong `calibration/`, `results/prelabel_v4/`, `results/iaa/`, notebook và ảnh là hồ sơ đầu vào; bản làm việc sau sửa hình học lưu riêng tại `results/working_labels/`.
