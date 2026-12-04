# Guideline Road v2.0 · v0

Mỗi clip dài 4 s. Lấy 5 fps, được 20 frame rộng 1280 px. CVAT đánh số f0–f19. Kiểm trên 3 frame thử trước khi gán cả clip. TODO(người): ghi kết quả gán thử và frame đã chọn.

<!-- TRACKS_START -->
Số track trên 10 clip làm căn cứ chọn lớp.

| Lớp | Hình học | Thuộc tính | Lý do chọn | Track V4 |
| --- | --- | --- | --- | --- |
| lane | Polyline | position, style, color, kind | Tim vạch làn | 67 |
| road_curb | Polyline | — | Mép đường vật lý | 49 |
| drivable | Polygon | area_type | Vùng xe có thể chạy | 50 |
| traffic_light | BBox | color, type | Trạng thái tín hiệu | 440 |
| traffic_sign | BBox | group | Nhóm biển báo | 478 |
<!-- TRACKS_END -->

## Phạm vi và quy tắc

1. Chỉ gán phần tử đường. Bỏ xe, người, nắp capo, vùng kính bẩn và chữ chèn lên hình. Cắt hình học tại biên ảnh.
2. Giữ một ID cho mỗi vật thể. So frame lân cận trước khi nối. Vật bị che nhưng còn xác định được thì dùng `occluded`. Kết thúc track bằng `outside` khi vật rời vùng gán.
3. Lane theo tim vạch từ gần đến xa. Chỉ nối nét đứt khi nhận ra cùng vạch. Road_curb theo mép đường vật lý. Khoanh drivable theo ranh giới có căn cứ. Tránh vỉa hè và vật cản cố định.
4. BBox ôm phần đèn hoặc mặt biển, bỏ cột. `unknown` khi không đọc được màu đèn. `off` khi xác định đã tắt. Nhóm biển dựa trên mặt biển quan sát được.
5. Lane dùng L1/R1/L2/R2/other, solid/dashed, white/yellow/other và single/double. Drivable dùng direct/alternative. Đèn dùng red/yellow/green/off/unknown và vehicle/pedestrian/beacon. Biển dùng prohibitory/mandatory/warning/information/supplementary/other.
6. Chỉ màu đèn được đổi theo frame. Rà nội suy, điểm bắt đầu và điểm kết thúc. Ghi ca chưa rõ vào `edge_cases.csv`.

Bảng track lấy từ `results/package_stats.json` qua `python -X utf8 qc/prepare_package.py`.
