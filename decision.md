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

Sau khi xem xét kết quả kiểm tra chất lượng và tình trạng hồ sơ hiện tại, nhóm thống nhất lựa chọn trạng thái **HOLD – Tạm giữ lô dữ liệu**.

Mặc dù kết quả QC2 đạt yêu cầu theo xác nhận nội bộ và các lỗi hình học trên bản làm việc đã được khắc phục, lô dữ liệu vẫn chưa đủ điều kiện để kết luận PASS hoặc RELEASE.

Quyết định HOLD được đưa ra dựa trên các căn cứ sau:

- Hồ sơ nguồn dữ liệu chưa hoàn thiện, thuộc trường hợp ngoại lệ QCD-25.
- Chưa có dữ liệu gán nhãn độc lập trong `cvat_export/` để thực hiện đánh giá IAA.
- Chưa xác nhận tối thiểu 60 mẫu QC2 đã được review thuộc các clip private.
- Guideline v1 và các trường hợp chưa thống nhất `CR-DAY20-01..03` vẫn đang chờ Coach phê duyệt.

## 4. Rủi ro và điều kiện xem xét lại

Để bảo đảm chất lượng và tính minh bạch của dữ liệu trước khi nghiệm thu, nhóm cần hoàn thành các công việc sau:

**Data Lead:** Hoàn thiện hồ sơ `sources.csv`, xác minh nguồn dữ liệu, thống nhất phân bổ 2 clip overlap và 8 clip private, đồng thời kiểm tra các tiêu chí QCD-26 và QCD-27.

**Annotator và Reviewer:** Bổ sung đầy đủ các bản export độc lập trong `cvat_export/`, thống nhất bộ nhãn `team-gold`, thực hiện đánh giá độ đồng thuận và xác nhận ít nhất 60 nhãn private trong tổng số 80 mẫu QC2 đã ghi nhận PASS.

**Guideline Owner:** Cập nhật mã form chính thức, bổ sung quyết định của Coach đối với các trường hợp `CR-DAY20-01..03` và hoàn thiện Guideline v1.

## 5. Kết luận

Lô dữ liệu đã đạt được kết quả tích cực trong quá trình kiểm tra chất lượng nội bộ. Toàn bộ 7 lỗi hình học được phát hiện đã được xử lý trên bản làm việc, đồng thời 80 mẫu QC2 đều được nhóm xác nhận đạt yêu cầu.

Tuy nhiên, do còn thiếu các bằng chứng đánh giá độc lập, hồ sơ nguồn dữ liệu và quyết định phê duyệt Guideline, nhóm chưa thể xác nhận lô dữ liệu đủ điều kiện bàn giao.

**Quyết định cuối cùng: HOLD.** Nhóm sẽ tiến hành đánh giá lại sau khi hoàn thành đầy đủ các yêu cầu còn thiếu và có đủ bằng chứng đáp ứng tiêu chí nghiệm thu.
