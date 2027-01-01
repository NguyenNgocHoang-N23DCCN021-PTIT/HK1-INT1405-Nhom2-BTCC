# HK1 — INT1405 Hệ thống Phân tán — Nhóm 2 — Bài Tập Chuyên Cần (Group 1)

## (A) Thông tin định danh

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ và tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

---

## (B) Danh mục 6 Bài Tập Chuyên Cần (Group 1 — Attendance Labs)

Mỗi bài tập được tổ chức thành một **thư mục độc lập hoàn chỉnh** theo từng chương (mã nguồn Python 3 chạy 100% trên Terminal, dữ liệu mẫu `.json`, bộ kiểm thử `unittest`, báo cáo Word `REPORT_LabXX.docx` & `REPORT.md`, ảnh chụp màn hình chạy thực tế và `README.md` riêng đầy đủ thông tin Nhóm A & B):

| Chương | Bài tập & Thư mục mã nguồn | Tài liệu & Báo cáo | Ảnh minh chứng |
|---|---|---|---|
| Chương 1 | [Lab 01: Client-Server Form-Validation Split Layout — Ẩn Độ Trễ WAN](lab01_latency_hiding/) | [README](lab01_latency_hiding/README.md) · [REPORT.md](lab01_latency_hiding/REPORT.md) · [REPORT_Lab01.docx](lab01_latency_hiding/REPORT_Lab01.docx) | [Ảnh chạy](lab01_latency_hiding/screenshots/run_output.png) |
| Chương 2 | [Lab 02: Communication & Naming Lab — RPC Stub & Hệ thống Vùng DNS](lab02_rpc_dns_naming/) | [README](lab02_rpc_dns_naming/README.md) · [REPORT.md](lab02_rpc_dns_naming/REPORT.md) · [REPORT_Lab02.docx](lab02_rpc_dns_naming/REPORT_Lab02.docx) | [Ảnh chạy](lab02_rpc_dns_naming/screenshots/run_output.png) |
| Chương 3 | [Lab 03: Logical Clock Simulator — Lamport & Vector Clocks](lab03_logical_clocks/) | [README](lab03_logical_clocks/README.md) · [REPORT.md](lab03_logical_clocks/REPORT.md) · [REPORT_Lab03.docx](lab03_logical_clocks/REPORT_Lab03.docx) | [Ảnh chạy](lab03_logical_clocks/screenshots/run_output.png) |
| Chương 6 | [Lab 06: Quorum-Based Key-Value Store — Quy Tắc Biểu Quyết Gifford](lab06_quorum_voting/) | [README](lab06_quorum_voting/README.md) · [REPORT.md](lab06_quorum_voting/REPORT.md) · [REPORT_Lab06.docx](lab06_quorum_voting/REPORT_Lab06.docx) | [Ảnh chạy](lab06_quorum_voting/screenshots/run_output.png) |
| Chương 7 | [Lab 07: Client-Centric Session Proxy Simulator](lab07_client_centric_proxy/) | [README](lab07_client_centric_proxy/README.md) · [REPORT.md](lab07_client_centric_proxy/REPORT.md) · [REPORT_Lab07.docx](lab07_client_centric_proxy/REPORT_Lab07.docx) | [Ảnh chạy](lab07_client_centric_proxy/screenshots/run_output.png) |
| Chương 12 | [Lab 12: Distributed File System Simulator — NFS & HDFS](lab12_dfs_nfs_hdfs/) | [README](lab12_dfs_nfs_hdfs/README.md) · [REPORT.md](lab12_dfs_nfs_hdfs/REPORT.md) · [REPORT_Lab12.docx](lab12_dfs_nfs_hdfs/REPORT_Lab12.docx) | [Ảnh chạy](lab12_dfs_nfs_hdfs/screenshots/run_output.png) |

---

### Hướng dẫn cài đặt & thực thi từng bài tập (Chạy độc lập)

- **Yêu cầu môi trường**: Python 3.9 trở lên (khuyến nghị Python 3.11+). Cả 6 bài tập chuyên cần chỉ sử dụng thư viện chuẩn Python 3 (không cần cài gói ngoài).
- **Cách chạy từng bài** (vào trực tiếp thư mục của chương cần kiểm tra):

```bash
# Ví dụ chạy Chương 01 (tương tự cho Chương 02, 03, 06, 07, 12)
cd lab01_latency_hiding
python main.py --demo               # Chạy mô phỏng tự động đầy đủ kịch bản
python -m unittest discover -v      # Chạy bộ kiểm thử tự động
python main.py                      # Chạy menu Terminal tương tác
```

> Xem chi tiết đề bài, tiêu chí chấm điểm, hướng dẫn riêng và ảnh chụp màn hình thực thi ngay trong `README.md` của từng thư mục bài tập ở bảng trên.
