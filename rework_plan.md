# Kế hoạch Rework lô Day 20

Ngày lập: 09/12/2026 (sau hạn nộp, bổ sung theo kết quả [qc2_sheet.csv](qc2_sheet.csv)).
Trạng thái lô: **Hold**. Lô sẽ chuyển sang **Rework** sau khi bổ sung đủ nguồn (QCD-25), và chỉ được xét lại sau khi kiểm mẫu mới đạt ngưỡng.

## 1. Việc đã làm

Nhóm đã sửa lỗi chính trực tiếp trong `cvat_export/private/BTSD_c*.xml`. Mỗi sửa đổi được ghi một dòng trong [rework_log.csv](rework_log.csv), trỏ về số dòng tương ứng trong `qc2_sheet.csv`.

| Nhóm lỗi | Số lỗi chính | Đã sửa | Còn mở |
| --- | ---: | ---: | ---: |
| Sai lớp (xóa track hoặc tắt frame không phải đối tượng) | 15 | 15 | 0 |
| Sai thuộc tính (`style`, `color`, `group`, `area_type`) | 13 | 13 | 0 |
| Sai vòng đời track (QCV-24) | 5 | 2 | 3 |
| Sai ID (QCV-21) | 2 | 2 | 0 |
| **Tổng** | **35** | **32** | **3** |

Cách sửa:

- **Thuộc tính:** sửa trên mọi shape của track, kể cả shape `outside=1`, để giá trị không đổi trong suốt track. Riêng màu đèn đã được đối chiếu ảnh ở từng frame.
- **QCV-21:** gộp track 28 vào track 23 ở c1, vì hai track là cùng một cụm đèn. Track giữ ID 23.
- **QCV-24:**
  - c1 track 15: thêm box f8, nội suy giữa f7 và f9.
  - c9 track 5: đánh dấu `occluded` ở f2.

Kiểm tra lại bằng `qc/final_qc.py` (cấu hình mặc định, 10 clip, c02 và c08 dùng bản gold):

| Lần chạy | ERROR | REVIEW |
| --- | ---: | ---: |
| Trước khi sửa | 1 | 1271 |
| Sau khi sửa | 1 | 1256 |

ERROR còn lại là `DENSE_GAP` ở c8 track 3 f15. Lỗi này có từ trước và nằm trong bản overlap, không thuộc các file đã sửa.

## 2. Việc còn lại

### 2.1 Ba lỗi QCV-24 cần vẽ lại trong CVAT

| Dòng qc2 | Clip | Frame | Track | Nhãn | Việc cần làm |
| ---: | --- | ---: | ---: | --- | --- |
| 19 | c4 | 9 | 50 | road_curb | Mép bo còn thấy ở f8 và f10 nhưng track chỉ có f9: vẽ thêm f8, f10. |
| 37 | c6 | 3 | 9 | road_curb | Mép phải còn rõ ở f4 sau khi track dừng ở f3: vẽ thêm f4. |
| 61 | c10 | 13 | 61 | road_curb | f13 có 3 điểm, f15 có 5 điểm nên không nội suy được: vẽ tay f14. |

### 2.2 Mười bảy lỗi nhẹ về hình học (LOCAL-GEOMETRY)

| Nhãn | Dòng qc2 | Cách sửa |
| --- | --- | --- |
| drivable | 3, 7, 16, 20, 25, 36, 43, 57, 62 | Kéo biên polygon theo mặt đường, không khoét quanh xe (đúng guideline v1: vùng bị xe che vẫn tính là drivable). |
| road_curb | 27, 32, 42, 47, 50 | Đặt polyline sát chân vỉa hè hoặc chân dải phân cách, không chạy lên mặt trên và không cắt qua xe. |
| traffic_light | 45, 51, 56 | Box chỉ bao mặt đèn chính, không bao bộ đếm ngược. Riêng dòng 56 là mặt sau đèn, cần xóa hoặc đặt `color=unknown`. |

### 2.3 Bảy nhãn REVIEW chưa chốt

| Dòng qc2 | Clip, frame, track | Câu hỏi cần chốt |
| ---: | --- | --- |
| 11 | c3 f6 t13 traffic_light | Đây là đèn hay cột/banner? |
| 18, 23 | c4 f3 / f0 t6 lane | Vạch mép đường hay vạch phân làn? |
| 21 | c4 f16 t28 traffic_sign | Box đang bao bảng nào, và nhóm biển là gì? |
| 29 | c5 f15 t139 lane | Vạch mép đường hay vạch phân làn? |
| 54 | c9 f10 t37 traffic_sign | Vật quá nhỏ, cần xem ảnh gốc. |
| 58 | c10 f9 t41 traffic_sign | Biển giao thông hay bảng hiệu? |

Hai người rà độc lập rồi so kết quả. Câu nào chưa có trong guideline thì ghi vào `edge_cases.csv`.

### 2.4 Nguồn dữ liệu (QCD-25)

- Thay 10 clip bằng video có giấy phép Creative Commons, hoặc video nhóm tự quay có đồng ý. Đề không cho dùng YouTube giấy phép chuẩn.
- Điền đủ các cột của `sources.csv` cho từng clip: link, giấy phép, ngày, địa điểm, thời điểm bắt đầu.
- Nếu thay video thì phải gán lại toàn bộ. Khi đó, mục 2.1 đến 2.3 chỉ còn giá trị như bài học cho lần gán mới, được đưa vào guideline v1.

### 2.5 Kiểm mẫu lại

- Rút mẫu mới **≥ 60 nhãn** từ ít nhất 8 clip riêng, không trùng 64 nhãn cũ.
- Dùng cùng phiếu và cùng mã lỗi như `qc2_sheet.csv`.
- Mẫu đạt khi không có lỗi nặng và lỗi chính ≤ 5%. Khi đó cập nhật `decision.md`.

## 3. Phân công đề xuất

| Việc | Người |
| --- | --- |
| Vẽ lại 3 lỗi QCV-24 và sửa 17 lỗi nhẹ trong CVAT | Hoàng Kim Chi, Phạm Gia Bách |
| Chốt 7 nhãn REVIEW, cập nhật edge_cases và guideline | Hoàng Kim Chi, Hồ Đăng Mạnh |
| Tìm nguồn CC và điền `sources.csv` | Phạm Gia Bách |
| Rút mẫu mới, chạy `final_qc.py`, cập nhật `decision.md` | Hồ Đăng Mạnh, Hoàng Quang Quyền |
| Export CVAT, đẩy lên repo | Hoàng Quang Quyền |
