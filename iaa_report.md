# Đồng thuận người–người và team-gold

| Round | Clip | Cặp | Lớp hoặc việc còn thiếu | F1 | Lệch px | Kappa | ID switch A/B ; flicker A/B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v0 | c02 | c02_ann1/c02_ann2 | lane | 1.000 | 0.000 | position 1.000 (n=32), style không xác định (n=32), color không xác định (n=32), kind không xác định (n=32) | 0/0; 0/0 |
| v0 | c02 | c02_ann1/c02_ann2 | drivable | 1.000 | không xác định | area_type không xác định (n=35) | 0/0; 0/0 |
| v0 | c02 | c02_ann1/c02_ann2 | traffic_light | 1.000 | không xác định | color 1.000 (n=52), type không xác định (n=52) | 0/0; 0/0 |
| v0 | c02 | c02_ann1/c02_ann2 | traffic_sign | 0.966 | không xác định | group 1.000 (n=142) | 0/0; 0/0 |
| v0 | c02 | c02_ann1/c02_ann2 | road_curb | không xác định | không xác định | — | 0/0; 0/0 |
| v0 | c08 | c08_ann1/c08_ann2 | lane | 0.880 | 0.000 | position 1.000 (n=33), style 1.000 (n=33), color không xác định (n=33), kind không xác định (n=33) | 0/0; 0/0 |
| v0 | c08 | c08_ann1/c08_ann2 | drivable | 0.769 | không xác định | area_type không xác định (n=20) | 0/0; 0/0 |
| v0 | c08 | c08_ann1/c08_ann2 | traffic_light | không xác định | không xác định | color không xác định (n=0), type không xác định (n=0) | 0/0; 0/0 |
| v0 | c08 | c08_ann1/c08_ann2 | traffic_sign | không xác định | không xác định | group không xác định (n=0) | 0/0; 0/0 |
| v0 | c08 | c08_ann1/c08_ann2 | road_curb | 1.000 | 0.000 | — | 0/0; 0/0 |
| v1 | c02 | — | TODO(người): cvat_export/v1/c02/c02_ann1.xml, cvat_export/v1/c02/c02_ann2.xml | — | — | — | — |
| v1 | c08 | — | TODO(người): cvat_export/v1/c08/c08_ann1.xml, cvat_export/v1/c08/c08_ann2.xml | — | — | — | — |

| Clip | Export so với team-gold | F1 micro |
| --- | --- | --- |
| c02 | cvat_export/c02/c02_ann1.xml | 1.000 |
| c02 | cvat_export/c02/c02_ann2.xml | 0.981 |
| c08 | cvat_export/c08/c08_ann1.xml | 0.893 |
| c08 | cvat_export/c08/c08_ann2.xml | 1.000 |

Các cặp v0 trong bảng bao gồm bản rà kỹ thuật có chung đầu vào hoặc kế thừa ann1. Chỉ số thể hiện chênh lệch giữa các bản. Ghép từng frame, cùng lớp và một–một. Dùng IoU ≥ 0,5 cho box và polygon. Dùng khoảng cách hai chiều trung bình từ điểm lấy mẫu theo độ dài tới đường còn lại cho polyline, ngưỡng ≤ 5 px. Kappa tính trên nhãn ghép có thuộc tính ở cả hai bản. Kappa thiếu biến thiên được ghi không xác định.

ID switch đếm đổi ID ánh xạ qua hai frame liền nhau. Mỗi bản có hệ ID riêng. Flicker đánh dấu đổi thuộc tính khi thuộc tính tương ứng ở bản còn lại giữ nguyên. Reviewer cần xem ảnh để xác nhận biến động thực tế. So sánh Original–AutoFix lịch sử lưu ở `results/iaa/`.

Chạy `python -X utf8 qc/iaa_video.py` và `python -X utf8 qc/gold_compare.py`. Xem `results/iaa_video.json` và `results/gold_compare.json`.
