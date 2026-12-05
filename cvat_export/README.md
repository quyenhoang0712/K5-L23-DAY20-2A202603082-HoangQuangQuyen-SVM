# Export CVAT for video 1.1

## Overlap clip

| Clip | Lý do chọn | File |
| --- | --- | --- |
| c02 | Giao lộ có đèn, ban đêm, nhiều biển. Pre-label có 63 track đèn. | `c02/c02_ann1.xml`, `c02/c02_ann2.xml`, `c02/c02_gold.xml` |
| c08 | Hẻm, vạch mòn, bị xe che ở f9 và f16. Có 10 track lane, 6 road_curb, không có đèn và biển. | `c08/c08_ann1.xml`, `c08/c08_ann2.xml`, `c08/c08_gold.xml` |

- **c02_ann1:** gán từ pre-label. Giữ 4, sửa 19, gộp 60, xoá 55 trên 138 track; vẽ thêm 3 track bỏ sót. Danh sách track đã sửa: [c02_ann1_track_log.csv](c02/c02_ann1_track_log.csv).
- **c02_ann2:** rà lại từ ann1, bỏ track 12 và 155 vì chưa chắc là mặt biển.
- **c02_gold:** lấy từ ann1, chỉnh box biển P.102 (track 24) ở f7–f8.
- **c08_ann1, c08_ann2:** hai phương án rà từ cùng một bản làm việc. Ann2 bỏ thêm các nét sát mép đường (track 1, 12, 13) và các vùng drivable rời (6, 8, 14).
- **c08_gold:** nhóm chọn ann2.

Vì các bản ann không gán độc lập từ đầu, số đồng thuận trong [iaa_report.md](../iaa_report.md) cao hơn thực tế.

## Clip riêng

| Clip | File |
| --- | --- |
| c01, c03, c04, c05, c06, c07, c09, c10 | `private/BTSD_cNN.xml` |

Đây là bản nhãn cuối của từng clip sau khi sửa hình học.

## Phân vai

| Người | Clip overlap | Việc khi rà |
| --- | --- | --- |
| Hoàng Quang Quyền | c02 | Rà ID đèn và biển |
| Hoàng Kim Chi | c08 | Rà vạch làn, giữ guideline |
| Hồ Đăng Mạnh | c02 | Đối chiếu ca khó và tính chỉ số |
| Phạm Gia Bách | c08 | Rà mép đường, kiểm QC2 |
