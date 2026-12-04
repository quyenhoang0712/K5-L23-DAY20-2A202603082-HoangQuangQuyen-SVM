# Pre-label V4 và tác động của AutoFix

Mỗi bản có 2.872 lượt nhãn visible trên 200 frame. AutoFix thực hiện 131 thao tác nối track, đưa số track từ 1.215 xuống 1.084 và singleton từ 891 xuống 716. Log ghi 0 thao tác loại track trùng. Đơn vị đếm track khác đơn vị đếm hình tại một frame. [Tổng hợp theo clip](results/prelabel_v4/summary.json) · [Log thao tác](results/prelabel_v4/actions.csv)

| Thành phần | Frame hoàn thành | Nhãn có bằng chứng trong log |
|---|---:|---|
| Mask2Former Mapillary Vistas | 200/200 | Vạch, vùng đường, mép, đèn, biển. Một số track mép dùng thêm heuristic biên đường/vỉa hè. |
| YOLO11m COCO | 200/200 | Chủ yếu đèn. Một track biển ghi đồng thời SAM3 và YOLO11. |
| SAM3 | 200/200 | Ứng viên biển từ text prompt |
| YOLOP | 0/200 | Lỗi thiếu module `prefetch_generator` |

Nguồn mô hình được ghi cho từng track Original trong `review_original.csv`. Một track có thể nhận đóng góp của nhiều mô hình. Ngưỡng cấu hình cho biển là 0,35 và cho đèn là 0,20. [Cấu hình](results/prelabel_v4/run_config.json) · [Trạng thái từng mô hình](results/prelabel_v4/model_status.json)

## Bảng đánh giá pilot của Task 2

| Chỉ tiêu theo track | Kết quả có thể báo cáo |
|---|---|
| Giữ / sửa / xoá, số lượng và tỷ lệ | N/A. Cả 1.215 dòng Original để trống review_action, gồm 100 dòng pilot_first10=yes (10/clip). Chưa có clip pilot được chọn trong run_config. |
| Bỏ sót và 3 ví dụ yêu cầu | N/A. Cả 10 missed_original.csv chỉ có tiêu đề. Cần reviewer so ảnh với nhãn để xác định và chỉ rõ track được bổ sung. |
| ID switch thực trước khi sửa | N/A. Log so sánh ghi thay đổi ánh xạ giữa hai bản máy. |
| Lựa chọn cho vòng review | Dùng AutoFix làm ứng viên vì còn đủ hình visible sau khi nối. Dùng Original và actions.csv để lần lại ID cũ. Chưa có hồ sơ chốt Round 1 của nhóm. |

Các giá trị `unknown` ở 825/825 đèn, `other` ở 1.253/1.253 biển và `direct` ở 324/324 vùng đường cần được đọc lại trên ảnh. Cả 315 nhãn lane mang solid, white, single. Cờ kiểm tra V4 có 2.189 dòng, một track có thể xuất hiện nhiều dòng. Bản V4 gốc còn 6 polygon `drivable` visible tự giao (+ 1 mốc `outside=1` kế thừa); bản sao làm việc `results/working_labels/` đã sửa sạch về 0 lỗi hình học trong khi giữ nguyên `results/prelabel_v4/` làm hồ sơ gốc. [Bảng cờ V4](results/prelabel_v4/qc_flags.csv) · [Các ca có thể mở lại theo frame](edge_cases.csv) · [Nhật ký sửa hình học](results/final_qc/geometry_fix_log.csv)
