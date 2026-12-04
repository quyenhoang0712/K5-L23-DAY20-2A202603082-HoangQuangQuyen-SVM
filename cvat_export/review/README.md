# Bản rà overlap

Các XML trong thư mục này lưu lịch sử đối chiếu và phân xử. Nhóm đã xác nhận hai bản gold ở thư mục từng clip. Cả hai phương án c08 được tạo trong cùng đợt rà. Lab yêu cầu bản gán độc lập của từng thành viên để đo IAA và reviewer của nhóm xác nhận team-gold.

| Tệp | Thao tác | Điểm cần đối chiếu |
| --- | --- | --- |
| `c02_gold_proposal.xml` | Rà 20 frame. Chỉnh box track 24 ở f7–f8 theo phần mặt biển thấy được và đánh dấu che khuất. | Rà lại các điểm bỏ sót và các track 12, 17, 80, 155 đã nêu trong nhật ký. |
| `c08_review_a.xml` | Bỏ track 0 và 10 chạy sát phần vỉa hè. Nối track 3 và 11 của vạch phải với thuộc tính dashed. | Kiểm các đoạn vạch sát lề và vùng drivable nhỏ. |
| `c08_review_b.xml` | Dựa trên phương án A. Bỏ thêm track 1, 12, 13 sát mép đường và vùng drivable rời 6, 8, 14. | Kiểm liệu vạch biên phải có thuộc phạm vi lane. Kiểm tính liên tục của vùng chạy. |
| `c08_gold_proposal.xml` | Dùng phương án B làm bản đề xuất do các vùng phụ và nét sát lề thiếu căn cứ đủ rõ. | Nhóm đã chọn phương án này làm gold. |

## Thay đổi box c02

Tọa độ theo thứ tự xtl, ytl, xbr, ybr trong frame gốc.

| Frame | Ann1 | Bản rà |
| --- | --- | --- |
| f7 | 901, 396, 915, 415 | 901, 397, 915, 411 |
| f8 | 909.03, 384.75, 925.20, 412.77 | 908, 394, 926, 411 |
