# Báo cáo IAA Day 20
Frames: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]; IoU ≥ 0.5; polyline ≤ 5.0 px.
A là tham chiếu quy ước, không phải ground truth. N/A = không xác định. F1 polyline là chỉ số bổ sung theo ngưỡng độ lệch.

| pair                      | label         |   n_a |   n_b |   matched |   precision |   recall |    f1 |   matched_polyline_mean_px |   id_switch_candidates |
|:--------------------------|:--------------|------:|------:|----------:|------------:|---------:|------:|---------------------------:|-----------------------:|
| c7_original vs c7_autofix | drivable      |    50 |    50 |        50 |       1.000 |    1.000 | 1.000 |                    nan     |                      0 |
| c7_original vs c7_autofix | lane          |    34 |    34 |        34 |       1.000 |    1.000 | 1.000 |                      0.000 |                      0 |
| c7_original vs c7_autofix | road_curb     |    24 |    24 |        24 |       1.000 |    1.000 | 1.000 |                      0.000 |                      0 |
| c7_original vs c7_autofix | traffic_light |   126 |   126 |       126 |       1.000 |    1.000 | 1.000 |                    nan     |                     16 |
| c7_original vs c7_autofix | traffic_sign  |   137 |   137 |       137 |       1.000 |    1.000 | 1.000 |                    nan     |                     16 |

## Thuộc tính (Kappa và số mẫu)
| pair                      | label         |   kappa_occluded |   n_occluded |   missing_occluded |   agreement_occluded |   kappa_style |   n_style |   missing_style |   agreement_style |   kappa_color |   n_color |   missing_color |   agreement_color |   kappa_group |   n_group |   missing_group |   agreement_group |
|:--------------------------|:--------------|-----------------:|-------------:|-------------------:|---------------------:|--------------:|----------:|----------------:|------------------:|--------------:|----------:|----------------:|------------------:|--------------:|----------:|----------------:|------------------:|
| c7_original vs c7_autofix | drivable      |              nan |           50 |                  0 |                1.000 |           nan |   nan     |         nan     |           nan     |           nan |   nan     |         nan     |           nan     |           nan |   nan     |         nan     |           nan     |
| c7_original vs c7_autofix | lane          |              nan |           34 |                  0 |                1.000 |           nan |    34.000 |           0.000 |             1.000 |           nan |    34.000 |           0.000 |             1.000 |           nan |   nan     |         nan     |           nan     |
| c7_original vs c7_autofix | road_curb     |              nan |           24 |                  0 |                1.000 |           nan |   nan     |         nan     |           nan     |           nan |   nan     |         nan     |           nan     |           nan |   nan     |         nan     |           nan     |
| c7_original vs c7_autofix | traffic_light |              nan |          126 |                  0 |                1.000 |           nan |   nan     |         nan     |           nan     |           nan |   126.000 |           0.000 |             1.000 |           nan |   nan     |         nan     |           nan     |
| c7_original vs c7_autofix | traffic_sign  |              nan |          137 |                  0 |                1.000 |           nan |   nan     |         nan     |           nan     |           nan |   nan     |         nan     |           nan     |           nan |   137.000 |           0.000 |             1.000 |

## Flicker
| annotator   | label         | attribute   |   eligible_adjacent_pairs |   changes |   confirmed_flicker |   pending |   flicker_rate |
|:------------|:--------------|:------------|--------------------------:|----------:|--------------------:|----------:|---------------:|
| c7_autofix  | lane          | color       |                        18 |         0 |                   0 |         0 |          0.000 |
| c7_autofix  | lane          | style       |                        18 |         0 |                   0 |         0 |          0.000 |
| c7_autofix  | traffic_light | color       |                        17 |         0 |                   0 |         0 |          0.000 |
| c7_autofix  | traffic_sign  | group       |                        72 |         0 |                   0 |         0 |          0.000 |
| c7_original | lane          | color       |                        18 |         0 |                   0 |         0 |          0.000 |
| c7_original | lane          | style       |                        18 |         0 |                   0 |         0 |          0.000 |
| c7_original | traffic_light | color       |                         1 |         0 |                   0 |         0 |          0.000 |
| c7_original | traffic_sign  | group       |                        56 |         0 |                   0 |         0 |          0.000 |

## Ba điểm bất đồng thấp nhất (F1 theo frame/lớp)
Không có bất đồng hình học theo ngưỡng.

## Lưu ý
- Polyline: chỉ ghép nếu khoảng trục chung ≥50% đoạn dài hơn; stop_line gần ngang dùng cột ảnh (quy ước bổ sung). Mean deviation chỉ trên cặp đã đạt ngưỡng; xem số unmatched.
- ID switch là ứng viên từ thay đổi mapping ở frame liên tiếp, không so ID số giữa người, không phát hiện chắc chắn qua khoảng che/mất match.
- Flicker chỉ xác nhận sau review video; rate = số flicker / số cặp frame liền có thuộc tính. Không có review đầy đủ thì N/A.
- Kappa không xác định nếu không có cặp hoặc phân bố suy biến; xem số mẫu và agreement trong CSV.
- Cùng clip, cùng thứ tự frame và schema phải do người dùng xác nhận; tool không đọc ảnh/video. Không dùng XML prelabel chung thay cho review độc lập.
- Top3 theo F1 không bao gồm ca chỉ bất đồng thuộc tính; xem attributes.csv và flicker_review.csv.