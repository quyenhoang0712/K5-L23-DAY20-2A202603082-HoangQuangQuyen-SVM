# Guideline Road v2.0 · v1 dự thảo

Trạng thái chờ coach duyệt. Dùng v0 trong Round 1. Áp dụng taxonomy, vùng gán và quy cách của v0.

## Đề xuất bổ sung

- **CR-BTSD-01 · Giữ ID khi mất detection.** Kiểm cùng lớp, hình dạng và vị trí dịch chuyển liên tục. So màu mặt biển hoặc loại cụm đèn, có xét trạng thái đèn đổi thật. Nếu mất tối đa 2 frame (0,4 s) và chắc cùng vật, giữ ID. Dùng `occluded` khi xác định có vật che và `outside` khi mất dấu. Quá 2 frame thì mở track mới và ghi ca khó theo đề xuất. Chờ coach duyệt.
- **CR-BTSD-02 · Đèn vàng nhấp nháy.** Gán `yellow` cả pha sáng và pha tối trong đoạn nhấp nháy. Ghi chú nhấp nháy. Dùng `off` khi đèn tắt suốt đoạn và `unknown` khi ảnh chói hoặc không đọc được màu. Chờ coach duyệt.
- **CR-BTSD-03 · Vật không phải biển.** Đối chiếu hình dạng, màu nền và viền mặt biển. Loại chữ số trên áo hoặc xe, đèn trang trí, quảng cáo, lóe ống kính, rào chắn, mặt sau biển và mảnh biển dưới 25 px ở biên theo đề xuất. Biển phát sáng còn nghi vấn thì ghi `group=other` và lập ca khó. Chờ coach duyệt.

Theo dõi mã form lớp cấp và kết quả tại `forms/change_requests.csv` và `changelog.md`.
