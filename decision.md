Nhóm: Bộ Tứ Siêu Đẳng · Guideline: v1 dự thảo · Ngày: 05/12/2026 · Dữ liệu: 10 clip / 200 frame (TODO(người): xác nhận loại nguồn)<br>
Mẫu kiểm: 64 đã rà ảnh · 64/60 nhãn được phân loại · 7 cần đối chiếu · lỗi nặng 0 · lỗi chính 54.7% · lỗi nhẹ 17 · lỗi dữ liệu: QCD-25 thiếu 10, cần loại 0 · QCD-26 slide dùng chữ, TODO(người): rà ảnh form · QCD-27 đạt<br>
Đồng thuận (2 overlap clip, v0 rà kỹ thuật): F1 0.957 → TODO(người): bổ sung XML v1 · kappa 1.000 → TODO(người): bổ sung XML v1 · ID switch 0 → TODO(người): bổ sung XML v1<br>
Quyết định: Hold · Lý do: QCD-25 thiếu hồ sơ của 10 clip.<br>
Rủi ro còn lại: Hồ sơ nguồn thiếu ở 10 clip. Có 45 dòng thuộc tính lịch sử còn chờ rà và 73 ca chưa chốt.

## Phụ lục

Mục 7 kiểm cỡ mẫu trước. Nếu đủ mẫu, kiểm lỗi nặng và diện thiếu thông tin QCD-25, rồi tỷ lệ lỗi chính trên 5%, rồi ca chờ coach. Cần xử lý nguồn không hợp lệ và hoàn thành các loại cảnh bắt buộc trước Release. F1 team-gold phục vụ chấm điểm.

F1 trong memo là micro-F1 gộp lớp và clip của cặp ann1–ann2. Kappa là trung bình các giá trị xác định. ID switch cộng hai chiều. Nguồn: `results/gold_compare.json`, `results/iaa_video.json`, `results/package_stats.json`. Tạo lại bằng `python -X utf8 qc/render_package.py --date 05/12/2026`.
