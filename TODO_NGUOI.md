# Việc cần người làm

`TODO(người)` đánh dấu việc còn cần một thành viên thực hiện hoặc xác nhận.

Chạy lệnh tại thư mục gốc. Viết `python -X utf8 qc/<tệp>.py` cho tên lệnh trong cột cuối. Sau mỗi thay đổi, chạy `render_package.py --date 05/12/2026` và `validate_package.py`.

| Mã | Việc cần làm | Tệp cập nhật | Chạy lại trước khi xuất |
| --- | --- | --- | --- |
| SRC | TODO(người): đối chiếu clip với hồ sơ nguồn và thay các nguồn giấy phép chuẩn bằng nguồn được mục 3 chấp nhận. | `sources.csv` | `prepare_package.py`, `gold_compare.py` |
| R1 | TODO(người): đính kèm export gốc của mỗi cặp để đo IAA người–người. Nhóm đã xác nhận 4 người tham gia gán độc lập. | `cvat_export/README.md` | `iaa_video.py`, `gold_compare.py` |
| EDGE | TODO(người): sau khi đối chiếu ann2, điền A–D, annotator B, reviewer và kết luận. Xác nhận cả các ca đã sửa hình học. Ghi `RESOLVED` hoặc `CLOSED` khi chốt. | `edge_cases.csv` | `prepare_package.py`, `gold_compare.py` |
| FORM | TODO(người): điền tên người đề xuất, xác minh ảnh đã che thông tin nhận diện, gửi 3 form qua form lớp. Ghi mã lớp cấp vào `class_form_id` và kết quả/ ngày vào `coach_note`. Cập nhật `status` thành `đã duyệt` hoặc `từ chối` theo kết quả thật. Mục 8 cần ít nhất 1 form được duyệt. | `forms/change_requests.csv`, `guideline_v1.md` | `gold_compare.py` |
| R2 | TODO(người): xác nhận đã đổi vai. Sau khi chốt guideline, gán lại cả hai overlap theo v1 và lưu từng bản độc lập. | `cvat_export/v1/c02/c02_ann1.xml`, `cvat_export/v1/c02/c02_ann2.xml`, `cvat_export/v1/c08/c08_ann1.xml`, `cvat_export/v1/c08/c08_ann2.xml`, `cvat_export/README.md` | `iaa_video.py`, `gold_compare.py` |
| QC2 | Đã rà và phân loại 64/64 nhãn. QC2 cần sửa nhãn. TODO(người): xử lý các dòng FAIL và REVIEW, đối chiếu mã LOCAL với bảng mã lớp và kiểm các dòng lịch sử còn mở. | `qc2_sheet.csv`, `results/qc2_recheck.csv` | `gold_compare.py` |
| EXIT | TODO(người): mở form lớp để đối chiếu đề và nộp exit ticket. Bản trả lời ôn tập và retro đã viết tại repo. Cập nhật trạng thái sau khi nộp thật. | `exit_ticket.md`, `retro.md` | `validate_package.py` |
