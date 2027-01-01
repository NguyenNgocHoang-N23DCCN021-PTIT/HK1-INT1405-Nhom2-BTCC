# Lab 02: Communication & Naming Lab — RPC Stub & Hệ thống Vùng DNS

## (A)

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B)

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Chương 02 (Lecture 02 — Communication & Naming Lab: RPC / DNS)
  - **Mô tả bài tập như đã giao**: Cấu hình cặp RPC Client–Server Stub đóng gói nhị phân Big-Endian và hệ thống vùng DNS phân cấp gồm các bản ghi tài nguyên `A`, `NS`, `CNAME`; kiểm chứng luồng gọi RPC đầu–cuối và phân giải DNS Lặp (Iterative) so với Đệ quy có bộ đệm (Recursive + Cache HIT). Sản phẩm gồm: mã nguồn `rpc_stub.py`, `dns_resolver.py`, cấu hình `dns_zones.json`, dữ liệu mẫu, nhật ký truy vấn và báo cáo (`REPORT_Lab02.docx`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - `dns_resolver.py`
    - `main.py`
    - `rpc_stub.py`
    - `test_lab02.py`
    - `dns_zones.json`
    - `sample_rpc_dns_queries.json`
    - `REPORT_Lab02.docx` và `REPORT.md` (Báo cáo thực hành chi tiết)
    - `sample_output.txt` (Nhật ký chạy thực tế & kết quả kiểm thử)
    - `screenshots/run_output.png` (Ảnh chụp màn hình thực thi)

  **Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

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

- **Ảnh chụp màn hình của chương trình bài tập sinh viên đã chạy**:

![Ảnh chụp màn hình chạy chương trình Chương 2](screenshots/run_output.png)
