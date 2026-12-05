# Export CVAT

| Clip overlap | Cơ sở chọn | Round 1 |
| --- | --- | --- |
| c02 | Giao lộ có đèn, ban đêm. V4 có 63 track đèn. | Ann1 gốc và một lượt rà kỹ thuật. |
| c08 | Có 10 track lane và 6 road_curb. V4 có 0 đèn, 0 biển. Vạch mòn và bị xe che ở f9, f16. Xem EC-06/07. | Hai phương án rà từ cùng bản làm việc. |

Số track lấy từ `results/package_stats.json` bằng `python -X utf8 qc/prepare_package.py`. Hai clip được đánh dấu ở `sources.csv` và `frame_map_assigned.csv`.

Mỗi annotator bắt đầu từ `results/prelabel_v4/c2/c2_autofix.xml` hoặc `results/prelabel_v4/c8/c8_autofix.xml`. Gán độc lập, giữ riêng các file ann cho đến bước đối chiếu. Round 1 lưu tại `cvat_export/<clip>/<clip>_annN.xml`. Round 2 lưu tại `cvat_export/v1/<clip>/<clip>_annN.xml`. Reviewer lưu bản đã chốt tại `cvat_export/<clip>/<clip>_gold.xml`.

## c02 ann1

| Thao tác | Track |
| --- | ---: |
| Giữ | 4 |
| Sửa | 19 |
| Gộp vào track khác | 60 |
| Xóa | 55 |
| Tổng pre-label | 138 |
| Ca bỏ sót | 3 |

Chạy `python -X utf8 qc/prelabel_acceptance.py`. Kết quả ở `results/prelabel_acceptance_c02.json`. Xem [báo cáo](../prelabel_report.md), [edits](c02/c02_ann1_edits.json) và [log](c02/c02_ann1_track_log.csv). Bản rà đã chỉnh box track 24 f7–f8. Xem [các XML rà overlap và đề xuất gold](review/). Lệnh dưới đây dựng bản ann1 từ edits. Xuất sang đường dẫn tạm khi đối chiếu với bản có chỉnh tay.

```powershell
node qc/apply_edits.js cvat_export/c02/c02_ann1_edits.json results/c02_ann1_rebuilt.xml results/c02_ann1_rebuilt_log.csv
```

## Gold đã chốt

Nhóm xác nhận chọn `c02/c02_gold.xml` và `c08/c08_gold.xml`. Các bản `_ann1` và `_ann2` ở thư mục c08 là hai phương án kỹ thuật từ cùng bản làm việc. Bản `c02_ann2.xml` là lượt rà từ ann1, loại hai track 12 và 155 vì mặt biển còn nghi vấn. Kết quả so sánh phản ánh khác biệt giữa các phương án. Khi cần điểm đồng thuận người–người, dùng export độc lập của từng thành viên.

## Phân vai

Theo Hoàng Kim Chi, cả 4 thành viên đã tham gia gán độc lập và cùng thống nhất kết quả gold. Bảng dưới ghi phân công theo cặp và phần việc ở lượt rà.

| Người | Cặp gán được phân công | Phần việc khi rà |
| --- | --- | --- |
| Hoàng Quang Quyền | c02 | Rà ID đèn và biển |
| Hoàng Kim Chi | c08 | Rà vạch làn và guideline |
| Hồ Đăng Mạnh | c02 | Đối chiếu ca khó và chỉ số |
| Phạm Gia Bách | c08 | Rà mép đường và QC2 |

## Clip riêng

Tám clip riêng c01, c03–c07, c09, c10 nằm trong `cvat_export/private/BTSD_cNN_working.xml`. File là bản sao của `results/working_labels/cN/cN_remediated.xml` (CVAT for video 1.1, đã sửa hình học theo `results/final_qc/geometry_fix_log.csv`). TODO(người): đổi hậu tố `working` thành tên người gán của từng clip.

## Export để nộp trên Drive lớp

- **Gold c08:** mở job đã chỉnh trong task #37. Kiểm f8 của vạch R1, gộp vào cùng ID nếu xác nhận là một vạch. Lưu và dùng Actions → Export task dataset → CVAT for video 1.1. Giữ ZIP gốc của CVAT.
- **Gold c02:** mở task của c02, kiểm đủ 20 frame đúng thứ tự. Nhập `c02/c02_gold.xml` bằng CVAT 1.1 vào task dành cho gold rồi export CVAT for video 1.1.
- **8 clip riêng:** mở task cá nhân tương ứng và export nhãn. Nếu chưa có task, tạo task từ đúng thư mục 20 frame rồi nhập XML cùng clip trong `private/`.
- **Bản gán độc lập:** từng người export từ task của mình. Đặt tên theo clip, round và người gán để đối chiếu. V0 lưu các bản trước khi áp dụng thay đổi guideline. V1 lưu từ lượt gán sau khi áp dụng quy tắc đã được duyệt.
- Tắt Save images khi chỉ cần ZIP nhãn. Giữ ZIP gốc, frame và ảnh minh chứng trong Drive lớp có giới hạn quyền truy cập.
