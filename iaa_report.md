# Đồng thuận người–người và team-gold

| Round | Clip | Cặp | Lớp hoặc việc còn thiếu | F1 | Lệch px | Kappa | ID switch A/B ; flicker A/B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v0 | c02 | — | TODO(người): cvat_export/c02/c02_ann2.xml | — | — | — | — |
| v0 | c08 | — | TODO(người): cvat_export/c08/c08_ann1.xml, cvat_export/c08/c08_ann2.xml | — | — | — | — |
| v1 | c02 | — | TODO(người): cvat_export/v1/c02/c02_ann1.xml, cvat_export/v1/c02/c02_ann2.xml | — | — | — | — |
| v1 | c08 | — | TODO(người): cvat_export/v1/c08/c08_ann1.xml, cvat_export/v1/c08/c08_ann2.xml | — | — | — | — |

| Clip | Export so với team-gold | F1 micro |
| --- | --- | --- |
| c02 | TODO(người): cvat_export/c02/c02_gold.xml, cvat_export/c02/c02_ann2.xml | — |
| c08 | TODO(người): cvat_export/c08/c08_gold.xml, cvat_export/c08/c08_ann1.xml, cvat_export/c08/c08_ann2.xml | — |

Ghép từng frame, cùng lớp và một–một. Dùng IoU ≥ 0,5 cho box và polygon. Dùng khoảng cách hai chiều trung bình từ điểm lấy mẫu theo độ dài tới đường còn lại cho polyline, ngưỡng ≤ 5 px. Kappa tính trên nhãn ghép có thuộc tính ở cả hai bản. Kappa thiếu biến thiên được ghi không xác định.

ID switch đếm đổi ID ánh xạ qua hai frame liền nhau. Mỗi bản có hệ ID riêng. Flicker đánh dấu đổi thuộc tính khi thuộc tính tương ứng ở bản còn lại giữ nguyên. Reviewer cần xem ảnh để xác nhận biến động thực tế. So sánh Original–AutoFix lịch sử lưu ở `results/iaa/`.

Chạy `python -X utf8 qc/iaa_video.py` và `python -X utf8 qc/gold_compare.py`. Xem `results/iaa_video.json` và `results/gold_compare.json`.
