# Changelog — v0 → v1 (DRAFT)

| ID đề xuất tạm | Nội dung | Trạng thái |
|---|---|---|
| CR-DAY20-01 | Làm rõ identity, track một frame, gap và occluded; bỏ dùng 10 frame như điều kiện đủ | Chưa gửi / chưa duyệt |
| CR-DAY20-02 | Làm rõ drivable, vật che, direct/alternative | Chưa gửi / chưa duyệt |
| CR-DAY20-03 | Làm rõ lane dashed và road_curb | Chưa gửi / chưa duyệt |

Hiệu chỉnh thông số từ đề mới: 4 s × 5 fps = 20 frame/clip, 10 clip; bổ sung schema thuộc tính 5 lớp theo labels.json và loại D theo đề. Đây là hiệu chỉnh phạm vi/schema, không phải form đã được coach phê duyệt. Các thay đổi nội dung trên chỉ là đề xuất. Không sửa XML gốc trong `results/prelabel_v4/`; phần sửa hình học polygon tự giao (`EC-09..EC-14`) được thực hiện riêng trên bản sao làm việc `results/working_labels/` và lưu log tại `results/final_qc/geometry_fix_log.csv`.
