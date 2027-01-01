# Lab 03: Logical Clock Simulator — Lamport & Vector Clocks

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B) Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Bài giảng 03 (Lecture 03 — Logical Clock Simulator) | Giáo trình *Distributed Systems: Principles and Paradigms (2nd Ed.)*: **Chapter 6 – Synchronization** (Mục 6.2 Logical Clocks: 6.2.1 Lamport's Logical Clocks & 6.2.2 Vector Clocks, tr. 244–252)
  - **Mô tả bài tập như đã giao**: Xây dựng bộ mô phỏng gồm 3 tiến trình luồng song song (`P0`, `P1`, `P2`) giao tiếp qua hàng đợi an toàn luồng (`queue.Queue`), cài đặt đồng thời đồng hồ Lamport và đồng hồ Vector kích thước 3, tự động phát hiện và ghi nhật ký xung đột đồng thời bằng toán tử song song (`||`). Sản phẩm gồm: mã nguồn đa luồng, dữ liệu mẫu (`sample_events.json`), nhật ký sự kiện & xung đột và báo cáo (`REPORT_Lab03.pdf`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - [simulator.py](simulator.py) — 3 luồng tiến trình P0, P1, P2 giao tiếp qua queue.Queue với Lamport & Vector Clocks
    - [main.py](main.py) — Chương trình chính chạy chuỗi chuẩn, mô phỏng đa luồng và phát hiện xung đột ||
    - [sample_events.json](sample_events.json) — Dữ liệu mẫu kịch bản sự kiện và vector kiểm chứng đẳng cấu nhân quả
    - [test_lab03.py](test_lab03.py) — Bộ 3 kiểm thử tự động unittest
    - [REPORT.md](REPORT.md) — Báo cáo chi tiết lý thuyết, kiến trúc & thực nghiệm (xem trực tiếp trên GitHub)
    - [REPORT_Lab03.pdf](REPORT_Lab03.pdf) — Bản báo cáo PDF chuẩn in ấn (xem trực tiếp trên GitHub)
    - [figures/](figures/) — 3 sơ đồ minh họa: [Hình 3.1](figures/fig0_theory.png) (lý thuyết), [Hình 3.2](figures/fig1_arch.png) (kiến trúc), [Hình 3.3](figures/fig2_metrics.png) (đánh giá)
    - [sample_output.txt](sample_output.txt) — Nhật ký chạy thực tế đầy đủ và kết quả kiểm thử tự động
    - [screenshots/run_output.png](screenshots/run_output.png) — Ảnh chụp màn hình cửa sổ Windows PowerShell khi chạy

  **Bảng đối chiếu các tiêu chí của bài tập**:

  > **Ghi chú tham chiếu**: Toàn bộ các Mục, trích dẫn [1], [2], ... và các sơ đồ Hình 3.1, Hình 3.2, Hình 3.3 trong bảng dưới đây được trình bày chi tiết trong báo cáo [REPORT.md](REPORT.md) (xem trực tiếp trên GitHub) và bản PDF [REPORT_Lab03.pdf](REPORT_Lab03.pdf). Xem nhanh từng sơ đồ: [Hình 3.1](figures/fig0_theory.png) · [Hình 3.2](figures/fig1_arch.png) · [Hình 3.3](figures/fig2_metrics.png).

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 25% — Lamport Clock Update Mechanics | Quy tắc tăng LC + 1 & max(LC, t) + 1 cho local/send/recv (Mục 2, Hình 3.1) [1], [3] | Phần A tăng chuẩn 1→5; Phần B đạt cuối P0=10, P1=11, P2=11 (Mục 5) |
| 35% — Vector Clock Merge Logic | Gộp cực đại từng chiều trên mảng 3 phần tử & đẳng cấu nhân quả (Mục 2–3) [1], [4] | Gộp [0,0,1] & [2,2,0] → [2,2,2]; Phần B ra [9,7,1], [7,10,8], [6,8,9] (Hình 3.3) |
| 20% — Concurrency Conflict Detection (||) | Điều kiện không so sánh được giữa hai Vector trước bước gộp (Mục 2–3) [4] | Phát hiện đúng [0,0,1]||[2,2,0], [2,1,3]||[2,2,2] và 9 CONFLICT trong Phần B |
| 20% — Code Quality & Logging Transparency | Truyền tin không chia sẻ bộ nhớ qua queue.Queue chống race condition (Mục 2) [1] | 3 luồng đồng bộ sạch, 37 dòng log minh bạch, sample_events.json & 3/3 unittest PASS |

- **Mô tả các bước cài đặt và cách thực thi (chạy) chương trình bài tập**:
  1. **Cài đặt môi trường**: Cài Python 3.9 trở lên (khuyến nghị Python 3.11+). Bài tập chỉ dùng thư viện chuẩn Python 3 (không cần cài thêm thư viện ngoài).
  2. **Chạy chương trình mô phỏng đầy đủ (`--demo`)**:
     ```bash
     python main.py --demo
     ```
  3. **Chạy bộ kiểm thử tự động (`unittest`)**:
     ```bash
     python -m unittest discover -v
     ```
  4. **Chạy chế độ menu Terminal tương tác**:
     ```bash
     python main.py
     ```

- **Ảnh chụp minh chứng màn hình của chương trình bài tập sinh viên đã chạy**:

  > *Ghi chú*: Để xem đầy đủ toàn bộ nhật ký đầu ra Terminal từ đầu đến cuối (bao gồm toàn bộ kết quả chạy python main.py --demo và python -m unittest discover -v), kính mời Thầy mở tệp [sample_output.txt](sample_output.txt).

![Ảnh chụp màn hình chạy chương trình Chương 3](screenshots/run_output.png)
