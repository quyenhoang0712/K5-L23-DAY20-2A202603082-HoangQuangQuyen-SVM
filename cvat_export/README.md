# Export CVAT

| Clip overlap | Cơ sở chọn | Round 1 |
| --- | --- | --- |
| c02 | Giao lộ có đèn, ban đêm. V4 có 63 track đèn. | Có ann1. TODO(người): ann2. |
| c08 | Có 10 track lane và 6 road_curb. V4 có 0 đèn, 0 biển. Vạch mòn và bị xe che ở f9, f16. Xem EC-06/07. | TODO(người): gán ann1, ann2. |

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

Chạy `python -X utf8 qc/prelabel_acceptance.py`. Kết quả ở `results/prelabel_acceptance_c02.json`. Xem [báo cáo](../prelabel_report.md), [edits](c02/c02_ann1_edits.json) và [log](c02/c02_ann1_track_log.csv). TODO(người): chỉnh box track 24 f7–f8 trong CVAT và ghi thao tác. Lệnh dưới đây dựng bản ann1 từ edits. Xuất sang đường dẫn tạm khi đối chiếu với bản có chỉnh tay.

```powershell
node qc/apply_edits.js cvat_export/c02/c02_ann1_edits.json results/c02_ann1_rebuilt.xml results/c02_ann1_rebuilt_log.csv
```

## Phân vai

TODO(người): xác nhận phân công và việc đổi vai theo thực tế.

| Người | Round 1 đề xuất | Round 2 đề xuất |
| --- | --- | --- |
| Hoàng Quang Quyền | Gán nhãn | Reviewer |
| Hoàng Kim Chi | Gán nhãn | Phụ trách guideline |
| Hồ Đăng Mạnh | Reviewer | Gán nhãn |
| Phạm Gia Bách | Phụ trách guideline | Gán nhãn |

## Clip riêng

Tám clip riêng c01, c03–c07, c09, c10 nằm trong `cvat_export/private/BTSD_cNN_working.xml`. File là bản sao của `results/working_labels/cN/cN_remediated.xml` (CVAT for video 1.1, đã sửa hình học theo `results/final_qc/geometry_fix_log.csv`). TODO(người): đổi hậu tố `working` thành tên người gán của từng clip.
