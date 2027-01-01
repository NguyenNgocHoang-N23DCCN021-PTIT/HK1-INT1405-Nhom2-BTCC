# INT1405 Hệ thống Phân tán — Bài tập Chuyên cần (Nhóm 2)

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

---

## Hướng dẫn xem chi tiết từng bài tập (Phần B — Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình nằm trong từng thư mục chương)

Để thuận tiện cho việc chấm bài theo từng chương độc lập, toàn bộ nội dung **Phần (B)** — bao gồm **thông tin mô tả bài tập như đã giao**, **hướng dẫn cài đặt & cách thực thi (chạy) chương trình**, và **ảnh chụp màn hình kết quả chạy thực tế** — đã được trình bày đầy đủ và chi tiết bên trong file `README.md` của **từng thư mục con tương ứng** dưới đây.

Kính mời Thầy bấm trực tiếp vào từng thư mục chương để xem đầy đủ thông tin, mã nguồn, báo cáo và minh chứng:

| Bài giảng | Chương trong giáo trình Tanenbaum (2nd Ed.) | Tên bài tập | Thư mục bài tập (mở để xem đầy đủ Phần B) | Nội dung chính bên trong thư mục |
|---|---|---|---|---|
| **Bài giảng 01** | **Chapter 1** (1.2.4), **Ch. 2** & **Ch. 3** (3.5.1) | Client-Server Form-Validation Split Layout | [`lab01_latency_hiding/`](lab01_latency_hiding/) | `README.md` (mô tả, cài đặt, ảnh chạy), `server.py`, `client.py`, `main.py`, `sample_forms.json`, `test_lab01.py`, `REPORT_Lab01.pdf`, `screenshots/run_output.png` |
| **Bài giảng 02** | **Chapter 4** (4.2 RPC) & **Chapter 5** (5.3 DNS) | Communication & Naming Lab (RPC / DNS) | [`lab02_rpc_dns_naming/`](lab02_rpc_dns_naming/) | `README.md` (mô tả, cài đặt, ảnh chạy), `rpc_stub.py`, `dns_resolver.py`, `dns_zones.json`, `main.py`, `test_lab02.py`, `REPORT_Lab02.pdf`, `screenshots/run_output.png` |
| **Bài giảng 03** | **Chapter 6** (6.2 Logical Clocks) | Logical Clock Simulator (Lamport & Vector) | [`lab03_logical_clocks/`](lab03_logical_clocks/) | `README.md` (mô tả, cài đặt, ảnh chạy), `simulator.py`, `main.py`, `sample_events.json`, `test_lab03.py`, `REPORT_Lab03.pdf`, `screenshots/run_output.png` |
| **Bài giảng 06** | **Chapter 7** (7.5.3 Quorum-Based Protocols) | Quorum-Based Key-Value Store (Gifford Voting) | [`lab06_quorum_voting/`](lab06_quorum_voting/) | `README.md` (mô tả, cài đặt, ảnh chạy), `quorum_store.py`, `main.py`, `sample_configs.json`, `test_lab06.py`, `REPORT_Lab06.pdf`, `screenshots/run_output.png` |
| **Bài giảng 07** | **Chapter 7** (7.3 & 7.5.5 Client-Centric) | Client-Centric Session Proxy Simulator | [`lab07_client_centric_proxy/`](lab07_client_centric_proxy/) | `README.md` (mô tả, cài đặt, ảnh chạy), `proxy_sim.py`, `main.py`, `sample_session.json`, `test_lab07.py`, `REPORT_Lab07.pdf`, `screenshots/run_output.png` |
| **Bài giảng 12** | **Chapter 11** (Distributed File Systems) | Distributed File System Simulator (NFS / HDFS) | [`lab12_dfs_nfs_hdfs/`](lab12_dfs_nfs_hdfs/) | `README.md` (mô tả, cài đặt, ảnh chạy), `dfs_sim.py`, `main.py`, `sample_files.json`, `datanodes/`, `test_lab12.py`, `REPORT_Lab12.pdf`, `screenshots/run_output.png` |

---

### Cấu trúc chuẩn bên trong mỗi thư mục con

Khi vào bất kỳ thư mục chương nào ở bảng trên, Thầy sẽ thấy đầy đủ các thành phần sau được tổ chức thống nhất:

- **`README.md`**: Hiển thị trực tiếp ngay khi mở thư mục con — chứa đầy đủ **Phần (A)** và **Phần (B)** (thông tin trường/môn/SV, mô tả bài tập thuộc chương nào, tiêu chí chấm điểm, các bước cài đặt & lệnh chạy, hướng dẫn xem đầu ra đầy đủ và ảnh chụp minh chứng màn hình chương trình đã chạy).
- **Mã nguồn (`*.py`) & Dữ liệu mẫu (`*.json`)**: Chương trình Python 3 chạy hoàn toàn độc lập trên giao diện Terminal (chỉ dùng thư viện chuẩn Python 3, không cần cài thêm gói ngoài) kèm bộ kiểm thử tự động `test_labXX.py`.
- **Ảnh chụp màn hình (`screenshots/run_output.png`) & Nhật ký chạy (`sample_output.txt`)**: Minh chứng trực tiếp kết quả thực thi `--demo` và kết quả kiểm thử `unittest` (PASS 100%).
- **Báo cáo thực hành (`REPORT_LabXX.pdf`, `REPORT.md`) & Sơ đồ (`figures/`)**: Báo cáo phân tích lý thuyết, kiến trúc, số liệu thực nghiệm và bảng đối chiếu từng mốc tiêu chí chấm điểm.
