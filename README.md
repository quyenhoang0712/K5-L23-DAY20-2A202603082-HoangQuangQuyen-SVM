# Lab Day 20 Road/SVM · Bộ Tứ Siêu Đẳng

| Thành viên | MSHV | Phần việc đã ghi trong hồ sơ |
| --- | --- | --- |
| Hoàng Quang Quyền | 2A202603082 | Pre-label, AutoFix và kho bài |
| Hồ Đăng Mạnh | 2A202603092 | IAA, calibration và báo cáo |
| Hoàng Kim Chi | 2A202603172 | Dữ liệu, guideline và rà nhãn |
| Phạm Gia Bách | 2A202603085 | Dữ liệu, frame và QC |

- [Báo cáo tổng hợp](final_report.md), [memo](decision.md), [slide](present.pdf) và [việc cần người làm](TODO_NGUOI.md).
- [Export CVAT](cvat_export/), [form](forms/), [edge case](edge_cases.csv) và [changelog](changelog.md).
- [Guideline v0](guideline_v0.md) ([PDF](guideline_v0.pdf)) và [guideline v1 dự thảo](guideline_v1.md) ([PDF](guideline_v1.pdf)).
- [Nguồn](sources.csv), [bảng thiếu cảnh](results/source_scene_gaps.csv), [map phân nhóm](frame_map_assigned.csv) và [map tên ảnh](rename_map.csv).
- [QC2 private](qc2_sheet.csv) và [dòng lịch sử cần xem lại](results/qc2_recheck.csv).

## Contributor

- **Cheese1501** đã đóng góp gói Lab Day 20, nhãn overlap c02, form và báo cáo QC trong commit `632dd76`.

## Tái lập ở thư mục gốc

Dùng Python 3.12 trở lên. Trên Windows, có thể thay `python` bằng `.venv-qc\Scripts\python.exe`. Cài thư viện bằng `python -m pip install -r requirements.txt`.

```powershell
python -X utf8 qc/prepare_package.py
python -X utf8 qc/prelabel_acceptance.py
python -X utf8 qc/iaa_video.py
python -X utf8 qc/gold_compare.py
python -X utf8 qc/render_package.py --date 05/12/2026
python -X utf8 -m unittest discover -s tests -v
python -X utf8 qc/validate_package.py
```

Validator trả 0 khi kiểm tra kỹ thuật đạt và liệt kê việc cần người xử lý. Lỗi cấu trúc hoặc kết quả sinh bị cũ trả 1. Repo công khai lưu nhãn, mã kiểm tra và báo cáo. Giữ frame gốc, frame chuẩn hóa, contact sheet, ảnh minh chứng và ZIP CVAT trong Drive riêng của lớp. Cần các frame và ảnh minh chứng cục bộ để chạy validator đầy đủ. Slide dùng chữ và bảng.

- [Exit ticket](exit_ticket.md) và [retro](retro.md) của Hoàng Kim Chi.

## Điền QC2

Mở frame tại `source_path` và so với XML trong `results/working_labels/`. Kiểm thuộc tính trên ảnh trước khi ghi PASS. Điền sáu tiêu chí `manual_*` bằng PASS, FAIL hoặc N/A. Ghi lý do cho N/A trong `evidence_note`. Sau khi xem đủ tiêu chí, điền `manual_verdict`, `reviewer` và bằng chứng. Nếu FAIL, ghi mã lỗi theo phiếu lớp và một mức `heavy`, `major` hoặc `minor`. Quyết định dùng mẫu private đã ký. Phiếu lịch sử lưu ở `results/final_qc_remediated/qc2_sheet.csv`.
