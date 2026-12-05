# Pre-label · Round 1

## Model

| Model | Frame chạy xong | Ghi chú |
| --- | --- | --- |
| Mask2Former (Mapillary Vistas) | 200/200 | Phân vùng mặt đường, vạch, mép đường |
| YOLOP | 0/200 | Lỗi thiếu thư viện khi chạy, không dùng |
| YOLO11 (yolo11m) | 200/200 | Phát hiện đèn, biển |
| SAM 3 | 200/200 | Chạy kèm trong cấu hình |

Nhóm dùng pre-label cho Round 1 để tiết kiệm thời gian vẽ, nhưng mọi track đều phải xem lại trên ảnh.

## Kết quả sửa trên c02

c02 có 138 track pre-label. Sau khi gán, ann1 còn 23 track.

| Thao tác | Số track | Tỷ lệ |
| --- | --- | --- |
| Giữ nguyên | 4 | 2,90% |
| Sửa (nhãn, thuộc tính) | 19 | 13,77% |
| Gộp vào ID khác | 60 | 43,48% |
| Xoá | 55 | 39,86% |
| Bỏ sót (phải vẽ thêm) | 3 | 2,17% |

Model chỉ đúng hoàn toàn 4/138 track. Lỗi lớn nhất là tách một vật thành nhiều ID: ví dụ biển cấm đi ngược chiều P.102 bị tách thành 11 ID trong 20 frame. Nhật ký từng track: [c02_ann1_track_log.csv](cvat_export/c02/c02_ann1_track_log.csv).

## 3 chỗ model bỏ sót

| Lớp | Vị trí |
| --- | --- |
| road_curb | Mép dải phân cách bên trái, f0–f19 |
| road_curb | Mép vỉa hè bên phải, f0–f12 |
| lane | Vạch L2, f0–f5 |

## 3 nhóm nhãn sai chính

| Nhóm | Số track | Track |
| --- | --- | --- |
| Số trên áo người đi đường bị nhận là biển | 2 | 9, 64 |
| Đèn trang trí bị nhận là đèn giao thông | 6 | 22, 23, 25, 145, 150, 153 |
| Lóe ống kính bị nhận là đèn | 3 | 148, 154, 158 |

Từ các lỗi này, nhóm gửi 3 form đề xuất sửa guideline (xem [forms/](forms/)).
