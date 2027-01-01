# Lab 02: Communication & Naming Lab — RPC Stub & Hệ thống Vùng DNS

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B) Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Bài giảng 02 (Lecture 02 — Communication & Naming Lab: RPC / DNS) | Giáo trình *Distributed Systems: Principles and Paradigms (2nd Ed.)*: **Chapter 4 – Communication** (Mục 4.2 Remote Procedure Call, tr. 115–134) & **Chapter 5 – Naming** (Mục 5.3 Structured Naming / DNS, tr. 195–215)
  - **Mô tả bài tập như đã giao**: Cấu hình cặp RPC Client–Server Stub đóng gói nhị phân Big-Endian và hệ thống vùng DNS phân cấp gồm các bản ghi tài nguyên `A`, `NS`, `CNAME`; kiểm chứng luồng gọi RPC đầu–cuối và phân giải DNS Lặp (Iterative) so với Đệ quy có bộ đệm (Recursive + Cache HIT). Sản phẩm gồm: mã nguồn `rpc_stub.py`, `dns_resolver.py`, cấu hình `dns_zones.json`, dữ liệu mẫu, nhật ký truy vấn và báo cáo (`REPORT_Lab02.pdf`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - [rpc_stub.py](rpc_stub.py) — RPC Client Stub & Server Stub tuần tự hóa nhị phân Big-Endian qua TCP
    - [dns_resolver.py](dns_resolver.py) — Bộ phân giải DNS hỗ trợ Lặp (Iterative) và Đệ quy có Cache (Recursive)
    - [dns_zones.json](dns_zones.json) — Cấu hình 4 vùng DNS phân cấp với đầy đủ bản ghi A, NS, CNAME
    - [sample_rpc_dns_queries.json](sample_rpc_dns_queries.json) — Dữ liệu mẫu các lời gọi RPC và tên miền truy vấn DNS
    - [main.py](main.py) — Chương trình chính chạy demo RPC Stub + DNS và menu tương tác
    - [test_lab02.py](test_lab02.py) — Bộ 4 kiểm thử tự động unittest
    - [REPORT.md](REPORT.md) — Báo cáo chi tiết lý thuyết, kiến trúc & thực nghiệm (xem trực tiếp trên GitHub)
    - [REPORT_Lab02.pdf](REPORT_Lab02.pdf) — Bản báo cáo PDF chuẩn in ấn (xem trực tiếp trên GitHub)
    - [figures/](figures/) — 3 sơ đồ minh họa: [Hình 2.1](figures/fig0_theory.png) (lý thuyết), [Hình 2.2](figures/fig1_arch.png) (kiến trúc), [Hình 2.3](figures/fig2_metrics.png) (đánh giá)
    - [sample_output.txt](sample_output.txt) — Nhật ký chạy thực tế đầy đủ và kết quả kiểm thử tự động
    - [screenshots/run_output.png](screenshots/run_output.png) — Ảnh chụp màn hình cửa sổ Windows PowerShell khi chạy

  **Bảng đối chiếu các tiêu chí của bài tập**:

  > **Ghi chú tham chiếu**: Toàn bộ các Mục, trích dẫn [1], [2], ... và các sơ đồ Hình 2.1, Hình 2.2, Hình 2.3 trong bảng dưới đây được trình bày chi tiết trong báo cáo [REPORT.md](REPORT.md) (xem trực tiếp trên GitHub) và bản PDF [REPORT_Lab02.pdf](REPORT_Lab02.pdf). Xem nhanh từng sơ đồ: [Hình 2.1](figures/fig0_theory.png) · [Hình 2.2](figures/fig1_arch.png) · [Hình 2.3](figures/fig2_metrics.png).

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 40% — RPC Stub / DNS Zone Configuration | Lý thuyết Parameter Marshaling Big-Endian & cây vùng DNS A/NS/CNAME (Mục 2–3, Hình 2.1) [1] | rpc_stub.py (17B/37B/23B Big-Endian) & dns_zones.json 4 vùng đủ A, NS, CNAME |
| 40% — Resolution & Query Trace Verification | Cơ chế gọi RPC đầu–cuối và phân giải Lặp vs. Đệ quy có Cache TTL (Mục 2, Hình 2.2) [1], [2] | Log đầy đủ 3 lời gọi RPC đầu–cuối, DNS Iterative 5 bước & Recursive Cache HIT 0 bước |
| 20% — Short Lab Summary | Tổng hợp hiệu quả khung nhị phân RPC & khả năng mở rộng vùng DNS có Cache (Mục 2) [1], [3] | Bảng tổng hợp Mục 5, biểu đồ Hình 2.3 & 4/4 kiểm thử đơn vị PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 2](screenshots/run_output.png)
