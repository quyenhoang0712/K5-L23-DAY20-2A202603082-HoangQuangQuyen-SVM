**Day 20 Road/SVM · 04/12/2026.** Nhóm: chưa ghi mã nhóm · Guideline: v1 (trình duyệt, chưa có coach Approve) · Dữ liệu: 10 clip / 200 frame (nguồn tự quay / dashcam / Creative Commons chưa xác minh).  
**Mẫu QC2.** Đã chọn 80 nhãn (8/clip, đủ 5 lớp), QC2: **PASS theo xác nhận tổng hợp của nhóm** sau khi kiểm 80 mẫu trên bản làm việc: không có lỗi nặng, tỷ lệ lỗi major không vượt 5%. Chưa có số đếm lỗi chính xác hoặc kết quả chi tiết đầy đủ theo từng nhãn trong phiếu CSV; không suy ra 80/80 PASS. Bản V4 gốc còn 7 bản ghi `INVALID_GEOMETRY`; bản sao làm việc `results/working_labels/` đã sửa 6 polygon visible + 1 mốc outside (`ERROR: 7 → 0`, `SHAPE_JUMP: 535 → 544`, tổng `REVIEW = 1.409`). QCD-25 thiếu nguồn ở 10/10 clip; QCD-27 lệch mẫu tên trên 200 ảnh.  
**Đồng thuận (2 overlap clip).** F1 v0→v1: N/A → N/A · kappa v0→v1: N/A → N/A · ID switch v0→v1: N/A → N/A · flicker độc lập: N/A (hồ sơ hiện có chỉ là đối chiếu máy Original vs AutoFix: F1 = 1,000, độ lệch 0 px, 119 ứng viên đổi ánh xạ ID; thiếu export theo người, xác nhận 2 overlap và team-gold).  
**Quyết định: HOLD.** Áp dụng ngoại lệ QCD-25 cho hồ sơ nguồn chưa hoàn thiện và quy tắc giữ lô khi còn ca mơ hồ chờ coach duyệt (`CR-DAY20-01..03`). Không kết luận PASS/RELEASE khi thiếu `cvat_export/` độc lập và chưa có ≥60 nhãn clip riêng đã ký.  
**Rủi ro và điều kiện xét lại.** Bản sao `results/working_labels/` đã loại hết lỗi tự giao (`0 ERROR`), nhưng vẫn cần: (1) Data lead điền đủ `sources.csv` và xác nhận 2 overlap / 8 private (kèm kiểm QCD-26/27); (2) Annotator & reviewer xuất đủ `cvat_export/` độc lập, chốt `team-gold` và kiểm xác nhận ≥60 nhãn private trên `qc2_sheet.csv`; (3) Guideline owner cập nhật mã form thật và quyết định coach cho `CR-DAY20-01..03`.

<!-- QC2_REVIEW_UPDATE_START -->

**Cập nhật kết quả QC lượt 2 — 04/12/2026.** QC2: **PASS theo xác nhận của nhóm**; phiếu đã ghi 80/80 PASS, 0/80 FAIL, lỗi nặng 0, major 0/80 (0.0%), minor 0.

Phạm vi: bản `results/working_labels/` (0 ERROR tự động, 1.409 REVIEW lịch sử). Kết quả QC2 không thay thế IAA người–người, hồ sơ nguồn, phê duyệt coach hoặc Team-Gold. Do chưa có phân bổ 2 overlap / 8 private đã xác nhận, cổng ≥60 nhãn private và quyết định toàn lô HOLD vẫn được giữ nguyên.

<!-- QC2_REVIEW_UPDATE_END -->

