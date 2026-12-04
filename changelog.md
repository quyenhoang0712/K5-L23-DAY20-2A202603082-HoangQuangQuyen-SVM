# Nhật ký Guideline Road v1 · 04/12/2026

Bản PDF v1 dùng để reviewer và coach xét duyệt. Guideline owner chưa có biên nhận gửi form, mã do lớp cấp, trạng thái Approve hay ngày hiệu lực. Ba mã dưới đây là khóa nội bộ trong bản nháp Calibration.

| Tham chiếu | Nội dung cũ và nội dung đề nghị | Phạm vi kiểm lại | Trạng thái |
|---|---|---|---|
| Lab §3, §6 và v0 §1 | Bản v0 tham chiếu mô tả 10 giây, 50 frame. Gói Day 20 dùng 4 giây ở 5 fps, 20 frame mỗi clip. | 10 clip, chỉ số CVAT 0–19 | Đối chiếu theo đề |
| V4 labels.json và v0 §2 | Cố định danh sách 5 lớp có trong XML và các enum. Chỉ color của đèn là mutable. | Cả 5 lớp | Mô tả schema thực tế |
| CR-DAY20-01 · EC-01/02 | v0 §4.2 đề xuất ngưỡng che 10 frame. Yêu cầu kiểm cùng vật thể, vị trí, hình dạng và vòng đời trước khi nối track hoặc đánh dấu occluded. | 108 track có cờ gap, 716 singleton. Hai nhóm cờ không dùng để tính lỗi. | Đề nghị, chờ duyệt |
| CR-DAY20-02 · EC-03 | Bổ sung điều kiện nối vùng đường qua xe che và cách phân direct/alternative theo chức năng. | 50 track drivable cần review, 217 dòng MULTIPLE_DIRECT | Đề nghị, chờ duyệt |
| CR-DAY20-03 · EC-06/07 | Vẽ tim vạch thực, giữ cùng ID cho dashed khi có căn cứ. Tách vạch sơn và mép vật lý. | 67 track lane và 49 track road_curb có cờ | Đề nghị, chờ duyệt |

Các ca EC-09 đến EC-14 đã được kiểm chứng hình học trên ảnh gốc cùng các frame liền kề và sửa trên bản sao làm việc (`results/working_labels/{clip}/{clip}_remediated.xml`), đưa số lỗi `INVALID_GEOMETRY` từ `7` về `0` khi chạy lại Final QC (`results/final_qc_remediated/summary.json`, chi tiết trước/sau tại `results/final_qc/geometry_fix_log.csv`). Dữ liệu gốc tại `results/prelabel_v4/` không bị ghi đè. Các ca này chưa có phân loại A–D hoặc xác nhận ký của reviewer và không làm thay đổi quy tắc guideline. Bản nháp cùng mô tả tác động chi tiết nằm trong [hồ sơ Calibration](calibration/change_requests_DRAFT.csv).
