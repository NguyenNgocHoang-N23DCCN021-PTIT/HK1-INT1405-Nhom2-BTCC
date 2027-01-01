# Lab 07: Client-Centric Session Proxy Simulator

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B) Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Bài giảng 07 (Lecture 07 — Client-Centric Session Proxy Simulator) | Giáo trình *Distributed Systems: Principles and Paradigms (2nd Ed.)*: **Chapter 7 – Consistency and Replication** (Mục 7.3 Client-Centric Consistency Models, tr. 289–295 & Mục 7.5.5 Implementing Client-Centric Consistency, tr. 315–317)
  - **Mô tả bài tập như đã giao**: Xây dựng tầng Client Session Proxy giữa ứng dụng Client và 3 bản sao lưu trữ TCP (`S1`, `S2`, `S3`) theo dõi cặp vector phiên (`V_read`, `V_write`) nhằm cưỡng chế tính chất Read-Your-Writes và Monotonic Reads; tự động tạm dừng lệnh đọc khi gặp bản sao cũ, kéo Write-Set còn thiếu và phục hồi nhất quán. Sản phẩm gồm: mã nguồn Proxy & 3 bản sao, dữ liệu mẫu (`sample_session.json`), nhật ký phục hồi và báo cáo (`REPORT_Lab07.pdf`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - [proxy_sim.py](proxy_sim.py) — 3 bản sao TCP (S1..S3) và ClientSessionProxy theo dõi V_read/V_write, kéo Write-Set bù
    - [sample_session.json](sample_session.json) — Dữ liệu mẫu kịch bản Read-Your-Writes, Monotonic Reads và kiểm tra Vector Clock
    - [main.py](main.py) — Chương trình chính chạy mô phỏng cưỡng chế RYW, Monotonic Reads và menu tương tác
    - [test_lab07.py](test_lab07.py) — Bộ 2 kiểm thử tự động unittest
    - [REPORT.md](REPORT.md) — Báo cáo chi tiết lý thuyết, kiến trúc & thực nghiệm (xem trực tiếp trên GitHub)
    - [REPORT_Lab07.pdf](REPORT_Lab07.pdf) — Bản báo cáo PDF chuẩn in ấn (xem trực tiếp trên GitHub)
    - [figures/](figures/) — 3 sơ đồ minh họa: [Hình 7.1](figures/fig0_theory.png) (lý thuyết), [Hình 7.2](figures/fig1_arch.png) (kiến trúc), [Hình 7.3](figures/fig2_metrics.png) (đánh giá)
    - [sample_output.txt](sample_output.txt) — Nhật ký chạy thực tế đầy đủ và kết quả kiểm thử tự động
    - [screenshots/run_output.png](screenshots/run_output.png) — Ảnh chụp màn hình cửa sổ Windows PowerShell khi chạy

  **Bảng đối chiếu các tiêu chí của bài tập**:

  > **Ghi chú tham chiếu**: Toàn bộ các Mục, trích dẫn [1], [2], ... và các sơ đồ Hình 7.1, Hình 7.2, Hình 7.3 trong bảng dưới đây được trình bày chi tiết trong báo cáo [REPORT.md](REPORT.md) (xem trực tiếp trên GitHub) và bản PDF [REPORT_Lab07.pdf](REPORT_Lab07.pdf). Xem nhanh từng sơ đồ: [Hình 7.1](figures/fig0_theory.png) · [Hình 7.2](figures/fig1_arch.png) · [Hình 7.3](figures/fig2_metrics.png).

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 40% — Session Vector Tracking & Validation | Cặp vector V_read/V_write & phép so sánh thành phần C(S_k) ≥ V_req (Mục 2–3) [1], [3] | Hàm vec_gte() trong proxy_sim.py theo dõi chính xác (1,0,0), (1,1,0) & kiểm chuẩn (4,2) |
| 30% — Monotonic Reads & RYW Enforcement | Định nghĩa 4 đảm bảo hướng Client (Mục 2, Hình 7.1) [1], [3] | Cưỡng chế thành công RYW khi chuyển S1→S2 ('Alice') & Monotonic Reads S2→S3 ('Alice_v2') |
| 20% — Stale Replica Write-Set Recovery | Cơ chế tạm dừng đọc, kéo FETCH_WRITES & áp dụng nhân quả APPLY_WRITES (Mục 2) [3] | S2 tăng (0,0,0)→(1,0,0) & S3 tăng (0,0,0)→(1,1,0) trước khi trả kết quả (Hình 7.3) |
| 10% — Code Documentation & Design Report | Đánh đổi PACELC và liên hệ Cosmos DB / MongoDB Causal Sessions (Mục 2) [4] | Mã nguồn chú thích rõ, sample_session.json, Hình 7.2 & 2/2 unittest PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 7](screenshots/run_output.png)
