# Guideline Road v2.0 — v1 dự thảo
**Trạng thái: DRAFT — chưa có coach duyệt.** Không thay thế v0 đang dùng cho Round 1.

## Phạm vi và taxonomy
10 clip, 20 frame/clip, 5 fps, 4 giây, 200 frame; chiều rộng 1280 px. Chỉ gán 5 lớp phần tử đường; không gán xe/người, nắp capo, chữ giờ/tốc độ/GPS, vùng kính bẩn hoặc overlay. Lý do chọn lớp: bao phủ hình học mặt đường, biên/vạch và tín hiệu giao thông; chưa xác nhận đủ nhóm cảnh.

| Lớp | Hình học | Thuộc tính |
|---|---|---|
| lane | polyline | position: L1/R1/L2/R2/other; style: solid/dashed; color: white/yellow/other; kind: single/double |
| road_curb | polyline | Không có thuộc tính riêng |
| drivable | polygon | area_type: direct/alternative |
| traffic_light | rectangle | color: red/yellow/green/off/unknown (mutable); type: vehicle/pedestrian/beacon |
| traffic_sign | rectangle | group: prohibitory/mandatory/warning/information/supplementary/other |

Mọi thuộc tính riêng còn lại là immutable. `occluded` dùng cho vật thể bị che nhưng xác định còn đó. Schema theo labels.json của V4; không coi default là nhãn đã kiểm chứng.

## Quy tắc video
1. **ID:** một vật thể một ID xuyên suốt; không ghép hai vật thể. Kiểm các frame lân cận trước khi nối track; một frame visible không tự động là sai. [CR-DAY20-01, đề xuất]
2. **Che khuất:** giữ ID và occluded khi có căn cứ vật thể vẫn tồn tại; không tự tạo hình học vùng không xác định. Khoảng mất detection không chứng minh vật thể đã rời cảnh; không dùng ngưỡng 10 frame như điều kiện đủ. [CR-DAY20-01, đề xuất]
3. **Vòng đời:** bắt đầu khi vật thể xác định được, kết thúc khi rời khung/không còn tồn tại; không kéo dài bằng occluded. Khi chưa xác định identity, ghi edge case trước khi quyết định.
4. **Thuộc tính:** chỉ đổi màu đèn ở frame đổi thật; unknown khi không đọc được, off khi xác định tắt. Xác nhận các thuộc tính mặc định trước khi release. Không tự điền màu/nhóm biển từ suy đoán.
5. **Hình học:** sửa keyframe và rà nội suy; lane theo tim vạch từ gần đến xa, dashed liên tục khi có căn cứ; road_curb theo mép vật lý, không nhầm vạch sơn. Drivable biểu diễn vùng xe có thể chạy nếu không bị phương tiện che; không khoét quanh xe khi có bằng chứng đường liên tục, không bịa vùng bị che. Loại phần vỉa hè, đỗ xe và chướng ngại cố định; phân direct/alternative theo chức năng. [CR-DAY20-02, CR-DAY20-03, đề xuất]

## Quy tắc bổ sung khi QC
- BBox biển/đèn sát phần vật thể, không gồm cột; biển phụ riêng nếu nhận diện được. Mũi tên/chữ sơn mặt đường không phải traffic_sign.
- Hai bbox chồng nhau không mặc nhiên là trùng: đối chiếu ảnh và identity trước khi xóa/gộp.
- Không gán lane tại phần đường không có vạch hoặc không đủ căn cứ; ghi ca khó. Không tự áp loại D khi chưa kiểm nguồn/ảnh.
- QC: IoU ≥ 0,5 và độ lệch polyline ≤ 5 px là ngưỡng đối chiếu; không chứng minh đúng nếu cả hai bản cùng sai. Nhảy >10 px không do chuyển động xe cần review.

## Ca chưa chốt
Xem `edge_cases.csv`. Ba form đề xuất (`CR-DAY20-01..03`) là bản nháp, chưa gửi coach duyệt. Sáu polygon tự giao (`EC-09..EC-14`, cộng 1 mốc `outside=1` tại `c8` track `14` f17) đã được sửa trên bản sao làm việc `results/working_labels/` (`INVALID_GEOMETRY: 7 → 0`, log tại `results/final_qc/geometry_fix_log.csv`) và chờ reviewer xác nhận. Chỉ áp dụng thay đổi quy tắc sau khi được coach duyệt và cập nhật changelog theo mã form thật.
