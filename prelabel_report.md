# Pre-label · Round 1

Nguồn số liệu: `results/prelabel_acceptance_c02.json` và `results/package_stats.json`.

| Mô hình | Frame hoàn tất | Trạng thái |
| --- | --- | --- |
| mask2former | 200/200 | hoàn tất |
| yolop | 0/200 | lỗi |
| yolo11 | 200/200 | hoàn tất |
| sam3 | 200/200 | hoàn tất |

c02 có 138 track trước khi gán và 23 track trong ann1. Round 1 dùng cùng đầu vào để đo khối lượng sửa và làm rõ ca khó. Kết quả có 4 track giữ nguyên, 60 track cần nối và 3 ca bỏ sót, nên từng người phải rà lại toàn clip.

| Thao tác | Track | Trên tổng track gốc |
| --- | --- | --- |
| Giữ | 4 | 2.90% |
| Sửa | 19 | 13.77% |
| Gộp vào ID khác | 60 | 43.48% |
| Xóa | 55 | 39.86% |

Tỷ lệ bỏ sót trên số track gốc để tham chiếu là 3/138 (2.17%). Mẫu số này gồm cả track sai và track bị tách ID.

| Lớp | Vị trí bỏ sót |
| --- | --- |
| road_curb | Mép dải phân cách trái f0–f19 |
| road_curb | Mép vỉa hè phải f0–f12 |
| lane | Vạch L2 f0–f5 |

| Nhóm nhãn sai | Số track | Track |
| --- | --- | --- |
| Áo số | 2 | 9, 64 |
| Đèn trang trí | 6 | 22, 23, 25, 145, 150, 153 |
| Lens flare | 3 | 148, 154, 158 |

Chạy `python -X utf8 qc/prelabel_acceptance.py` và `python -X utf8 qc/prepare_package.py`.
