# Day 20 Road/SVM – Quyết định nghiệm thu dữ liệu

**Ngày đánh giá:** 04/12/2026  
**Mã nhóm:** Chưa cập nhật.  
**Guideline:** Phiên bản v1, đã trình duyệt nhưng chưa được Coach phê duyệt.  
**Quy mô dữ liệu:** 10 clip với tổng số 200 frame. Thông tin nguồn dữ liệu tự quay, dashcam hoặc Creative Commons vẫn chưa được xác minh đầy đủ.

## 1. Kết quả kiểm tra chất lượng (QC2)

Nhóm tiến hành kiểm tra 80 nhãn, phân bổ đều 8 nhãn trên mỗi clip và bao phủ đầy đủ 5 lớp đối tượng. Kết quả kiểm tra trên bản làm việc được nhóm xác nhận **PASS**, cụ thể:

- Số nhãn đạt yêu cầu: 80/80 (100%).
- Số nhãn không đạt: 0.
- Lỗi nghiêm trọng: 0.
- Lỗi Major: 0 (0%).
- Lỗi Minor: 0.

Tuy nhiên, do chưa thống nhất việc phân chia clip overlap và private, nhóm chưa xác định được số lượng mẫu QC2 thuộc tập dữ liệu private.

Trong quá trình rà soát, bản V4 gốc phát hiện 7 bản ghi `INVALID_GEOMETRY`. Nhóm đã thực hiện chỉnh sửa trên bản sao tại `results/working_labels/`, bao gồm 6 polygon visible và 1 mốc outside. Sau khi khắc phục, số lỗi `ERROR` giảm từ 7 xuống 0, số cảnh báo `SHAPE_JUMP` thay đổi từ 535 lên 544 và tổng số trường hợp `REVIEW` là 1.409.

Ngoài ra, vẫn còn hai vấn đề liên quan đến quản lý dữ liệu:

- **QCD-25:** Chưa hoàn thiện thông tin nguồn của 10/10 clip.
- **QCD-27:** Toàn bộ 200 ảnh chưa đáp ứng đúng quy chuẩn đặt tên.

## 2. Đánh giá độ đồng thuận (IAA)

Các chỉ số đánh giá độ đồng thuận trên 2 clip overlap hiện chưa được xác định:

| Chỉ số | Guideline v0 | Guideline v1 |
|---|---|---|
| F1-score | N/A | N/A |
| Kappa | N/A | N/A |
| ID Switch | N/A | N/A |

Chỉ số Flicker độc lập cũng chưa có kết quả.

Kết quả đối chiếu tự động giữa dữ liệu Original và AutoFix ghi nhận F1-score đạt 1,000, độ lệch hình học bằng 0 pixel và 119 trường hợp có khả năng thay đổi ánh xạ ID.

Tuy nhiên, đây chỉ là kết quả so sánh giữa hai phiên bản dữ liệu bằng công cụ tự động, không đại diện cho độ đồng thuận thực tế giữa các thành viên. Nhóm vẫn cần bổ sung bản export độc lập của từng annotator, xác nhận 2 clip overlap và xây dựng bộ nhãn chuẩn `team-gold`.

## 3. Quyết định nghiệm thu: HOLD

Nhóm Bộ Tứ Siêu Đẳng lựa chọn trạng thái HOLD – Tạm giữ lô dữ liệu, không kết luận PASS hay RELEASE.

Vì sao không phải REWORK. Mẫu QC2 có 0 lỗi nghiêm trọng và 0% lỗi Major, thấp hơn ngưỡng 5%. Cả 7 bản ghi INVALID_GEOMETRY đã được sửa trên bản làm việc (ERROR: 7 → 0). Vì vậy không có căn cứ làm lại nhãn.

Vì sao không phải RELEASE. Kết quả PASS 80/80 chưa đủ làm bằng chứng nghiệm thu, do các lý do sau:

- Thiếu bằng chứng độc lập về nhãn. Chưa có cvat_export/ của từng annotator, chưa có team-gold, nên F1, Kappa, ID Switch và Flicker giữa người với người đều chưa đo được. F1 = 1,000 ở mục 2 chỉ là so sánh hai bản do máy tạo ra.
- Mẫu QC2 chưa độc lập. Cả 80 dòng phiếu do một người điền, cũng là người dựng pipeline pre-label. Đây là xác nhận nội bộ của nhóm.
- Chưa xác định được nhãn private. Toàn bộ 200 frame trong frame_map.csv còn ở trạng thái unassigned. Khi chốt 2 clip overlap, 8 clip riêng còn lại có 8 × 8 = 64 nhãn, đủ về số lượng so với ngưỡng 60. Điều kiện này chỉ được tính khi việc phân bổ clip được xác nhận và người review độc lập ký lại.
- Hồ sơ nguồn chưa hoàn chỉnh (QCD-25). sources.csv trống ở 10/10 clip. Có 9 video YouTube ứng viên, giấy phép đều ghi Unverified, chưa ánh xạ được sang 10 clip. Nhóm áp dụng ngoại lệ QCD-25 để giữ lô thay vì từ chối.

## 4. Rủi ro và điều kiện xem xét lại

Rủi ro còn lại

- PASS 80/80 do một người xác nhận: có thể bỏ sót lỗi mà người tạo pipeline khó nhận ra.
- Chưa đo đồng thuận: chưa chứng minh được guideline v1 cải thiện so với v0.
- Nhãn gốc có độ ổn định thấp: 716 track chỉ xuất hiện 1 frame, 149 lần xuất hiện lại sau khi mất, 119 ứng viên đổi ánh xạ ID, nhưng chưa được review từng ca.
- 9 chuyển tiếp SHAPE_JUMP mới (535 → 544) nằm trên 5 polygon drivable vừa sửa. Trước khi sửa, các polygon tự giao nên không đo được độ nhảy. Sau khi sửa mới lộ ra các chuyển tiếp vượt 10 px. Cần xem lại, nhất là c5 track 29 (IoU so với make_valid 0,8623) và c3 track 42 (0,9695), vì chính phép sửa có thể góp vào độ nhảy.
- Đèn giao thông đều color=unknown: kết quả "0 flicker" của đèn chưa chứng minh được màu ổn định.

## 5. Kết luận

- Chất lượng hình học của lô dữ liệu đã được cải thiện rõ: 7 lỗi INVALID_GEOMETRY được xử lý trên bản làm việc, mẫu QC2 80 nhãn không ghi nhận lỗi nghiêm trọng hay lỗi Major. Đây là kết quả nội bộ, do một người xác nhận.

- Lô dữ liệu chưa thể bàn giao vì còn thiếu ba nhóm bằng chứng: gán nhãn độc lập để đo đồng thuận, hồ sơ nguồn và giấy phép, và phê duyệt của Coach đối với guideline.

- Quyết định cuối cùng: HOLD. Nhóm sẽ đánh giá lại khi đã bổ sung đủ các điều kiện ở mục 4. Kết quả đánh giá lại có thể là RELEASE nếu đạt toàn bộ cổng, hoặc REWORK nếu phát hiện lỗi nghiêm trọng hay tỷ lệ lỗi Major vượt 5%.