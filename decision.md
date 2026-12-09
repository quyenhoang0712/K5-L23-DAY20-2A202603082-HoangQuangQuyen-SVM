Nhóm: Bộ Tứ Siêu Đẳng · Guideline: v1 dự thảo · Ngày: 05/12/2026 · Dữ liệu: 10 clip / 200 frame, cắt từ video YouTube giấy phép chuẩn, chỉ dùng trong lớp<br>
Mẫu kiểm: 64/60 nhãn từ 8 clip riêng · lỗi nặng 0 · lỗi chính 35/64 (54,7%) · lỗi nhẹ 17 · 7 nhãn còn cần đối chiếu · lỗi dữ liệu: QCD-25 thiếu hồ sơ nguồn 10 clip · QCD-27 đạt<br>
Đồng thuận (2 overlap clip c02, c08): F1 0,957 → chưa đo v1 · kappa 1,000 → chưa đo v1 · ID switch 0 → chưa đo v1<br>
Quyết định: Hold · Lý do: QCD-25 thiếu thông tin nguồn ở cả 10 clip, theo mục 7 thì tạm giữ đến khi bổ sung.<br>
Rủi ro còn lại: Lỗi chính 54,7%, vượt xa ngưỡng 5%. Khi bổ sung xong nguồn, lô này sẽ thành Rework nếu chưa sửa các lỗi đó. Nguồn là YouTube giấy phép chuẩn, đề không cho dùng. Còn 3 form chờ coach duyệt và 73 ca khó chưa chốt.

## Ghi chú

- Nhóm áp quy tắc mục 7 theo thứ tự: đủ mẫu (64 ≥ 60) → không có lỗi nặng, nhưng QCD-25 thiếu thông tin nên dừng ở Hold.
- 35 lỗi chính gồm: 15 sai lớp, 13 sai thuộc tính, 5 sai vòng đời track (QCV-24), 2 sai ID (QCV-21). 17 lỗi nhẹ là lệch hình học. Lỗi thuộc tính hay gặp là để giá trị mặc định, ví dụ c05 f5 track 19: ảnh là đèn xanh, nhãn ghi `unknown`.
- Số đồng thuận v0 đo giữa các bản đã rà của nhóm, không phải bản gán thô của từng người, nên cao hơn thực tế.
- Phiếu kiểm chi tiết: [qc2_sheet.csv](qc2_sheet.csv). Bảng đồng thuận: [iaa_report.md](iaa_report.md).

## Cập nhật 09/12/2026 (sau hạn nộp)

- Quyết định giữ nguyên **Hold**. Chưa có nhãn nào trong lô được đưa ra dùng.
- Đã sửa 32/35 lỗi chính trong `cvat_export/private/`. Mỗi sửa đổi có một dòng trong [rework_log.csv](rework_log.csv).
- Còn 3 lỗi QCV-24 cần vẽ thêm frame trên CVAT, cùng 17 lỗi nhẹ và 7 nhãn REVIEW. Kế hoạch xử lý ở [rework_plan.md](rework_plan.md).
- Chạy lại `qc/final_qc.py` sau khi sửa: số ERROR vẫn là 1 (`DENSE_GAP` có từ trước ở bản overlap c8), số REVIEW giảm từ 1271 xuống 1256.
- Tỉ lệ 54,7% ghi ở trên là kết quả mẫu cũ, nhóm giữ nguyên. Chỉ được đổi quyết định sau khi bổ sung nguồn (QCD-25) và kiểm một mẫu mới ≥ 60 nhãn.
