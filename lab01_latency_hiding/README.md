# Lab 01: Client-Server Form-Validation Split Layout — Ẩn Độ Trễ WAN

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B) Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Bài giảng 01 (Lecture 01 — Client-Server Form-Validation Split Layout) | Giáo trình *Distributed Systems: Principles and Paradigms (2nd Ed.)*: **Chapter 1 – Introduction** (Mục 1.2.4 Scalability / Hiding Communication Latencies, tr. 9–15), **Chapter 2 – Architectures** & **Chapter 3 – Processes** (Mục 3.5.1 Code Migration, tr. 103–107)
  - **Mô tả bài tập như đã giao**: Thiết kế kiến trúc phân tách Client–Server đẩy kiểm tra hợp lệ biểu mẫu xuống phía Client nhằm ẩn độ trễ WAN (giảm số vòng truyền đồng bộ RTT), định nghĩa rõ ranh giới giao diện Client–Server và bảo đảm kiểm tra lại có thẩm quyền tại Server để chống giả mạo / trường hợp biên. Sản phẩm gồm: mã nguồn mô phỏng TCP Client–Server, dữ liệu mẫu (`sample_forms.json`), sơ đồ kiến trúc, lập luận ẩn độ trễ, báo cáo (`REPORT_Lab01.pdf`, `REPORT.md`) và ảnh minh chứng.
  - **Tệp trong thư mục bài tập**:
    - [server.py](server.py) — TCP Server mô phỏng WAN RTT, cấp mã Validator (SHA-256) và kiểm tra lại có thẩm quyền
    - [client.py](client.py) — TCP Client nạp mã xác thực trong Sandbox cục bộ và gửi biểu mẫu
    - [main.py](main.py) — Chương trình chính chạy so sánh hiệu năng, 4 ca giả mạo/biên và menu tương tác
    - [test_lab01.py](test_lab01.py) — Bộ 4 kiểm thử tự động unittest
    - [sample_forms.json](sample_forms.json) — Dữ liệu mẫu gồm 10 biểu mẫu đăng ký và 4 ca giả mạo/biên
    - [REPORT.md](REPORT.md) — Báo cáo chi tiết lý thuyết, kiến trúc & thực nghiệm (xem trực tiếp trên GitHub)
    - [REPORT_Lab01.pdf](REPORT_Lab01.pdf) — Bản báo cáo PDF chuẩn in ấn (xem trực tiếp trên GitHub)
    - [figures/](figures/) — 3 sơ đồ minh họa: [Hình 1.1](figures/fig0_theory.png) (lý thuyết), [Hình 1.2](figures/fig1_arch.png) (kiến trúc), [Hình 1.3](figures/fig2_metrics.png) (đánh giá)
    - [sample_output.txt](sample_output.txt) — Nhật ký chạy thực tế đầy đủ và kết quả kiểm thử tự động
    - [screenshots/run_output.png](screenshots/run_output.png) — Ảnh chụp màn hình cửa sổ Windows PowerShell khi chạy

  **Bảng đối chiếu các tiêu chí của bài tập**:

  > **Ghi chú tham chiếu**: Toàn bộ các Mục, trích dẫn [1], [2], ... và các sơ đồ Hình 1.1, Hình 1.2, Hình 1.3 trong bảng dưới đây được trình bày chi tiết trong báo cáo [REPORT.md](REPORT.md) (xem trực tiếp trên GitHub) và bản PDF [REPORT_Lab01.pdf](REPORT_Lab01.pdf). Xem nhanh từng sơ đồ: [Hình 1.1](figures/fig0_theory.png) · [Hình 1.2](figures/fig1_arch.png) · [Hình 1.3](figures/fig2_metrics.png).

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 40% — Architecture & Latency-Hiding Rationale | Cơ sở vật lý độ trễ WAN và nguyên lý đẩy kiểm tra xuống Client giảm vòng RTT (Mục 2, Hình 1.1) [1] | Giảm 10 → 4 RTT (−60%) và 1,104.76 → 442.68 ms (−59.9%, 2.50x) (Mục 5, Hình 1.3) |
| 35% — Client-Server Split & Interface Design | Ranh giới lọc cú pháp phi trạng thái (SHA-256) tại Client và lưu trữ có thẩm quyền tại Server (Mục 2–3) [1], [3] | Triển khai GET_VALIDATOR & REGISTER trong server.py, client.py; 7/7 lỗi chặn <0.02 ms (Hình 1.2) |
| 25% — Edge-Case & Security Considerations | Nguyên tắc Client không đáng tin cậy & bắt buộc Server thẩm định lại toàn diện (Mục 2–3) [1], [2] | 4/4 ca giả mạo & biên (bỏ qua Client, trùng tên, tuổi 12/121) bị chặn 100%; 4/4 unittest PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 1](screenshots/run_output.png)
