# Đồng thuận và phép đối chiếu có thể tái lập

| Chỉ tiêu trên cùng hai overlap clip | Vòng v0 | Vòng v1 | Mức thay đổi |
|---|---|---|---|
| F1 theo lớp và độ lệch polyline | N/A | N/A | N/A |
| Cohen’s kappa thuộc tính | N/A | N/A | N/A |
| ID switch và flicker xác minh qua video | N/A | N/A | N/A |
| So với team-gold | N/A | N/A | N/A |

Cả 10 settings.json chỉ định Original và AutoFix của cùng một clip. Cấu hình V4 để overlaps rỗng và 200 dòng frame_map có group=unassigned. Chưa có export độc lập theo người và vòng, hai clip overlap được xác nhận, team-gold hoặc ba bất đồng giữa người để xếp hạng. [Cấu hình V4](results/prelabel_v4/run_config.json) · [Các bảng đối chiếu gốc](results/iaa)

## Original và AutoFix trên 200 frame

| Lớp | Nhãn Original | Nhãn AutoFix | Cặp khớp | F1 gộp theo lớp | Chỉ số hình học trên cặp khớp | Ứng viên đổi ánh xạ ID |
|---|---:|---:|---:|---:|---|---:|
| lane | 315 | 315 | 315 | 1,000 | Độ lệch 0 px | 0 |
| road_curb | 155 | 155 | 155 | 1,000 | Độ lệch 0 px | 0 |
| drivable | 324 | 324 | 324 | 1,000 | IoU 1,000 | 0 |
| traffic_light | 825 | 825 | 825 | 1,000 | IoU 1,000 | 45 |
| traffic_sign | 1.253 | 1.253 | 1.253 | 1,000 | IoU 1,000 | 74 |

Ghép trong cùng clip, frame và lớp, IoU ≥ 0,5 cho box/polygon. Polyline cần phần trục chung ≥ 50% chiều dài theo trục của đường dài hơn và độ lệch trung bình ≤ 5 px. Có 46/50 tổ hợp clip–lớp có nhãn. Bốn tổ hợp trống có F1 không xác định (road_curb ở c1 và c2, đèn và biển ở c8). Tất cả 2.402 cặp IoU và 470 cặp polyline đều khớp. Công cụ đối chiếu dùng make_valid cho polygon khi tính IoU. Final QC kiểm ngay biên gốc trong XML và phát hiện 7 bản ghi tự giao (6 visible + 1 outside) ở V4 gốc; bản sao làm việc `results/working_labels/` đã sửa sạch về 0 lỗi trong khi giữ nguyên V4 gốc và `results/iaa/` để bảo toàn đối chiếu. [Ví dụ bảng ghép](results/iaa/c8/matches.csv) · [Lỗi trên XML gốc](results/final_qc/findings.csv) · [Nhật ký sửa](results/final_qc/geometry_fix_log.csv)

- Cả 5.580 phép so thuộc tính được ghi là agree. Kappa trong các bảng theo clip/lớp/thuộc tính đều trống do mẫu rỗng hoặc phân bố suy biến. Agreement 100% trên hai bản cùng nguồn chưa đo độ đúng của thuộc tính.
- 119 dòng đổi ánh xạ đều giữ ID AutoFix ổn định trong khi ID bên Original đổi. Muốn xác nhận cùng vật thể thật, reviewer cần xem chuỗi ảnh.
- Bảng flicker lịch sử có 1.383 cặp frame–thuộc tính đủ điều kiện ở Original và 1.502 ở AutoFix (style/color vạch, group biển, color đèn). Số lần đổi giá trị quan sát được là 0 ở cả hai bản. Màu đèn có thể bị bỏ sót thay đổi vì mọi đèn đều được gán unknown.
- Không có điểm hình học thấp nhất để điền top 3 dưới ngưỡng. Tám ca Calibration là ứng viên do cờ QC gợi ý. Khi bổ sung hai vòng độc lập, cần tính lại trên cùng frame và cùng ngưỡng. [Đối chiếu c2](results/iaa/c2/iaa_report.md) · [Calibration](calibration/calibration_report.md)
