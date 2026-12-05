# Đồng thuận giữa các bản gán · c02 và c08

Nhóm chọn 2 overlap clip khác nhau về độ khó:

- **c02:** giao lộ có đèn, ban đêm, nhiều biển.
- **c08:** hẻm, vạch mòn, bị xe che ở f9 và f16.

**Lưu ý:** số v0 đo giữa các bản đã rà của nhóm (c02_ann2 rà lại từ ann1; hai bản c08 cùng xuất phát từ một bản làm việc), không phải bản gán thô của từng người. Vì vậy F1 và kappa cao hơn mức đồng thuận thật. Round v1 chưa gán lại nên chưa có số.

## Round v0

Cách đo: ghép từng frame, cùng lớp, một–một. Box và polygon khớp khi IoU ≥ 0,5. Polyline khớp khi lệch trung bình ≤ 5 px.

| Clip | Lớp | F1 | Lệch polyline (px) | Kappa | ID switch | Flicker |
| --- | --- | --- | --- | --- | --- | --- |
| c02 | lane | 1,000 | 0,0 | position 1,000 | 0 | 0 |
| c02 | drivable | 1,000 | — | không tính được (một giá trị) | 0 | 0 |
| c02 | traffic_light | 1,000 | — | color 1,000 | 0 | 0 |
| c02 | traffic_sign | 0,966 | — | group 1,000 | 0 | 0 |
| c08 | lane | 0,880 | 0,0 | position 1,000; style 1,000 | 0 | 0 |
| c08 | drivable | 0,769 | — | không tính được (một giá trị) | 0 | 0 |
| c08 | road_curb | 1,000 | 0,0 | — | 0 | 0 |

c02 không có road_curb; c08 không có đèn và biển. Kappa "không tính được" là khi cả hai bản chỉ dùng một giá trị.

Tổng hai clip: F1 0,957 · kappa trung bình 1,000 · ID switch 0.

Chênh lệch chính:

- **c02 traffic_sign:** ann2 bỏ 2 track 12 và 155 (10 box) vì chưa chắc là mặt biển.
- **c08 lane:** ann1 có 42 nét, ann2 có 33 nét. Ann2 bỏ thêm track 1, 12, 13 chạy sát mép đường vì chưa chắc là vạch làn.
- **c08 drivable:** ann1 có 32 vùng, ann2 có 20 vùng. Ann2 bỏ các vùng rời 6, 8, 14 vì thiếu căn cứ là vùng xe chạy được.

## So với team-gold

| Clip | Bản gán | F1 so với gold |
| --- | --- | --- |
| c02 | c02_ann1 | 1,000 |
| c02 | c02_ann2 | 0,981 |
| c08 | c08_ann1 | 0,893 |
| c08 | c08_ann2 | 1,000 |

Gold c02 lấy từ ann1 và chỉnh lại box biển P.102 (track 24) ở f7–f8. Gold c08 chọn đúng bản ann2.

## Round v1

Chưa có. Cần gán lại c02 và c08 theo guideline v1 sau khi coach duyệt form, rồi đo lại cùng cách trên.
