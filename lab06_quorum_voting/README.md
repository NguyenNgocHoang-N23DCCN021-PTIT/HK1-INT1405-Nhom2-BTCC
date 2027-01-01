# Lab 06: Quorum-Based Key-Value Store — Quy Tắc Biểu Quyết Gifford

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B) Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Bài giảng 06 (Lecture 06 — Quorum-Based Key-Value Store: Voting Rules) | Giáo trình *Distributed Systems: Principles and Paradigms (2nd Ed.)*: **Chapter 7 – Consistency and Replication** (Mục 7.1–7.5, trọng tâm Mục 7.5.3 Replicated-Write / Quorum-Based Protocols, tr. 311–313)
  - **Mô tả bài tập như đã giao**: Cài đặt và kiểm chứng hai bất đẳng thức biểu quyết Gifford Quorum (`NR + NW > N` và `NW > N/2`) cùng biểu quyết có trọng số trên kho Key-Value mô phỏng qua các cấu hình thiên đọc (Read-Heavy `1,5`), cân bằng (Balanced `3,3`), thiên ghi (Write-Heavy `4,3`), kiểm thử chịu lỗi sập nút và chứng minh đọc dữ liệu cũ với cấu hình sai (`2,2`). Sản phẩm gồm: mã nguồn, cấu hình mẫu (`sample_configs.json`), nhật ký console và báo cáo (`REPORT_Lab06.pdf`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - [quorum_store.py](quorum_store.py) — Bộ kiểm tra bất đẳng thức Gifford Quorum, Weighted Voting và kho Key-Value mô phỏng
    - [sample_configs.json](sample_configs.json) — 6 hồ sơ cấu hình mẫu (Read-Heavy, Balanced, Write-Heavy, N=7 và cấu hình lỗi)
    - [main.py](main.py) — Chương trình chính kiểm chứng các cấu hình, chịu lỗi sập nút và chứng minh đọc cũ
    - [test_lab06.py](test_lab06.py) — Bộ 4 kiểm thử tự động unittest
    - [REPORT.md](REPORT.md) — Báo cáo chi tiết lý thuyết, kiến trúc & thực nghiệm (xem trực tiếp trên GitHub)
    - [REPORT_Lab06.pdf](REPORT_Lab06.pdf) — Bản báo cáo PDF chuẩn in ấn (xem trực tiếp trên GitHub)
    - [figures/](figures/) — 3 sơ đồ minh họa: [Hình 6.1](figures/fig0_theory.png) (lý thuyết), [Hình 6.2](figures/fig1_arch.png) (kiến trúc), [Hình 6.3](figures/fig2_metrics.png) (đánh giá)
    - [sample_output.txt](sample_output.txt) — Nhật ký chạy thực tế đầy đủ và kết quả kiểm thử tự động
    - [screenshots/run_output.png](screenshots/run_output.png) — Ảnh chụp màn hình cửa sổ Windows PowerShell khi chạy

  **Bảng đối chiếu các tiêu chí của bài tập**:

  > **Ghi chú tham chiếu**: Toàn bộ các Mục, trích dẫn [1], [2], ... và các sơ đồ Hình 6.1, Hình 6.2, Hình 6.3 trong bảng dưới đây được trình bày chi tiết trong báo cáo [REPORT.md](REPORT.md) (xem trực tiếp trên GitHub) và bản PDF [REPORT_Lab06.pdf](REPORT_Lab06.pdf). Xem nhanh từng sơ đồ: [Hình 6.1](figures/fig0_theory.png) · [Hình 6.2](figures/fig1_arch.png) · [Hình 6.3](figures/fig2_metrics.png).

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 45% — Gifford Quorum Inequality Validation | Hai bất đẳng thức NR+NW>N, NW>N/2 & Weighted Voting (Mục 2, Hình 6.1) [1], [3] | Kiểm chuẩn 6 hồ sơ sample_configs.json + Weighted [2,2,1,1,1]; chặn (2,2), (4,2) |
| 35% — Read/Write Configuration Tests | Cận chịu lỗi đọc N−NR, ghi N−NW và phân tích Read/Write-Heavy (Mục 2–3) [1] | Thực nghiệm Read-Heavy, Balanced, Write-Heavy, sập 1–3 nút & chứng minh đọc cũ (2,2) |
| 20% — Documentation & Trace Output | Tổng hợp đánh đổi độ trễ–sẵn sàng trong Cassandra/Chubby (Mục 2–3) [1], [2] | Log console 4 bước rõ ràng, Hình 6.2–6.3 & 4/4 unittest PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 6](screenshots/run_output.png)
