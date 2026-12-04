# Task 5 — Calibration (phân tích sơ bộ)

## Cơ sở
- Lab_Day_20(1).html, mục Task 5–6; guideline_day20.docx v0; labels.json, qc_flags.csv, actions.csv, summary.json, frame_map.csv và XML của V4; log Terminal 10 clip.
- 200 frame, 2.872 lượt nhãn mỗi bản, 1.215 → 1.084 track; 131 thao tác nối; 891 → 716 track một frame. 119 ứng viên đổi mapping ID từ tool đối chiếu. F1 theo ngưỡng = 1,000; không đo accuracy. Các chỉ số trước–sau không thay thế IAA người–người.
- 2.189 flag QC, có thể trùng track; chưa phải số lỗi đã xác nhận.

| Flag | Số dòng |
|---|---:|
| ATTRIBUTE_REVIEW | 918 |
| SINGLE_FRAME | 716 |
| MULTIPLE_DIRECT | 217 |
| TRACK_GAP | 108 |
| LANE_REVIEW | 67 |
| DRIVABLE_REVIEW | 50 |
| CURB_REVIEW | 49 |
| OVERLAPPING_BOX | 45 |
| LOW_IMAGE_BOX | 19 |

## Edge case ứng viên
- **EC-01**: c2 f03, V4 track 8 (traffic_sign); Track xuất hiện ở f0,1,3,5; thiếu f2,4. Chưa xác nhận che khuất hay mất detection. Ảnh: `frames/c2/frame_000872.jpg`. Loại tạm: B/C?.
- **EC-02**: c7 f00, V4 track 1 (traffic_sign); Chỉ một frame visible; có thể xuất hiện ngắn thật hoặc false positive. Ảnh: `frames/c7/frame_002571.jpg`. Loại tạm: A/C?.
- **EC-03**: c5 f00, V4 track 28 (drivable); Hai vùng direct (track 28 và 29) cùng xuất hiện f0; cần xác định phần đường có liên tục không. Ảnh: `frames/c5/frame_000051.jpg`. Loại tạm: B?.
- **EC-04**: c7 f05, V4 track 102 (traffic_sign); BBox traffic_sign (436.15,490.09,586.79,718.82) nằm thấp; nghi nhận nhầm vạch/mặt đường. Ảnh: `frames/c7/frame_002576.jpg`. Loại tạm: A/C?.
- **EC-05**: c5 f00, V4 track 19 (traffic_light); Flag chồng BBox với track 20 ở f0; chưa xác định hai vật thể hay một. Ảnh: `frames/c5/frame_000051.jpg`. Loại tạm: A/C?.
- **EC-06**: c8 f02, V4 track 0 (lane); Polyline track 0 bị gián đoạn; cần phân biệt vạch mờ, vạch đứt và mép đường. Ảnh: `frames/c8/frame_000322.jpg`. Loại tạm: B/C?.
- **EC-07**: c8 f00, V4 track 5 (road_curb); Polyline road_curb track 5 cần phân biệt mép vật lý và vạch sơn. Ảnh: `frames/c8/frame_000320.jpg`. Loại tạm: B/C?.
- **EC-08**: c6 f00, V4 track 0 (traffic_light); Traffic_light có color=unknown, type=vehicle; chưa xác nhận bằng ảnh. Ảnh: `frames/c6/frame_000001.jpg`. Loại tạm: A/C?.

## Hành động
1. Xác minh từng ca trên ảnh/frame liền kề, điền confirmed_type và verdict; loại A sửa nhãn, loại B/C mới đề xuất quy tắc, loại D ghi sources.csv và vùng không gán.
2. Điền tên nhóm và proposer trong 3 form nháp; chụp bằng chứng đã làm mờ biển số/mặt người trước khi gửi coach. Mã CR-DAY20-xx là mã tạm, thay bằng mã thực tế theo quy ước lớp. Không ghi Approve khi chưa được duyệt.
3. Sau phê duyệt, chốt guideline v1, cập nhật changelog, sửa các track bị ảnh hưởng và chạy QC ≥60 nhãn. Chưa đủ căn cứ release.

## Giới hạn và cập nhật hiệu chỉnh hình học
Các ca EC-01..EC-08 có thật trong XML/flag và đang chờ kiểm chứng trực quan cùng export độc lập của người gán nhãn. Riêng 6 polygon `drivable` visible tự giao (+ 1 mốc `outside=1` mang cùng hình học lỗi tại `c8` track `14` f17) thuộc `EC-09..EC-14` đã được kiểm chứng hình học trên ảnh gốc/frame liền kề và sửa sạch trên bản sao làm việc (`results/working_labels/{clip}/{clip}_remediated.xml`), đưa `INVALID_GEOMETRY` từ `7` về `0` (chi tiết tại `results/final_qc/geometry_fix_log.csv`), giữ nguyên `results/prelabel_v4/` gốc. Không có hai bộ annotation độc lập, không có IAA v0→v1 hoặc team-gold; các cột annotator ghi N/A. Không xác nhận flicker từ flag; không xác nhận nguồn/giấy phép. Không tạo lỗi hay kết quả duyệt giả định. Các file DRAFT chỉ hỗ trợ Task 5, chưa phải gói nộp hoàn chỉnh.
