# INT1405 Hệ thống Phân tán — Bài tập Chuyên cần (Nhóm 2)

## (A)

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B)

- **Thông tin mô tả bài tập**:
  Kho lưu trữ này tổng hợp đầy đủ **6 bài tập tính điểm chuyên cần (Group 1 — Attendance Labs)** thuộc các chương **01, 02, 03, 06, 07 và 12** của học phần **INT1405 Hệ thống Phân tán**. Mỗi chương nằm trong một thư mục độc lập gồm mã nguồn Python 3 chạy trên giao diện Terminal, dữ liệu mẫu, kiểm thử tự động `unittest`, báo cáo Word/Markdown và ảnh chụp màn hình chạy thực tế:

  - **Chương 01 (Lecture 01 — Client-Server Form-Validation Split Layout)** — Thư mục: [`lab01_latency_hiding/`](lab01_latency_hiding/) | Báo cáo: [`REPORT_Lab01.docx`](lab01_latency_hiding/REPORT_Lab01.docx), [`REPORT.md`](lab01_latency_hiding/REPORT.md)
    - *Mô tả bài tập*: Thiết kế kiến trúc phân tách Client–Server đẩy kiểm tra hợp lệ biểu mẫu xuống phía Client nhằm ẩn độ trễ WAN (giảm số vòng truyền đồng bộ RTT), định nghĩa rõ ranh giới giao diện Client–Server và bảo đảm kiểm tra lại có thẩm quyền tại Server để chống giả mạo / trường hợp biên. Sản phẩm gồm: mã nguồn mô phỏng TCP Client–Server, dữ liệu mẫu (`sample_forms.json`), sơ đồ kiến trúc, lập luận ẩn độ trễ, báo cáo (`REPORT_Lab01.docx`, `REPORT.md`) và ảnh minh chứng.
  - **Chương 02 (Lecture 02 — Communication & Naming Lab: RPC / DNS)** — Thư mục: [`lab02_rpc_dns_naming/`](lab02_rpc_dns_naming/) | Báo cáo: [`REPORT_Lab02.docx`](lab02_rpc_dns_naming/REPORT_Lab02.docx), [`REPORT.md`](lab02_rpc_dns_naming/REPORT.md)
    - *Mô tả bài tập*: Cấu hình cặp RPC Client–Server Stub đóng gói nhị phân Big-Endian và hệ thống vùng DNS phân cấp gồm các bản ghi tài nguyên `A`, `NS`, `CNAME`; kiểm chứng luồng gọi RPC đầu–cuối và phân giải DNS Lặp (Iterative) so với Đệ quy có bộ đệm (Recursive + Cache HIT). Sản phẩm gồm: mã nguồn `rpc_stub.py`, `dns_resolver.py`, cấu hình `dns_zones.json`, dữ liệu mẫu, nhật ký truy vấn và báo cáo (`REPORT_Lab02.docx`, `REPORT.md`).
  - **Chương 03 (Lecture 03 — Logical Clock Simulator)** — Thư mục: [`lab03_logical_clocks/`](lab03_logical_clocks/) | Báo cáo: [`REPORT_Lab03.docx`](lab03_logical_clocks/REPORT_Lab03.docx), [`REPORT.md`](lab03_logical_clocks/REPORT.md)
    - *Mô tả bài tập*: Xây dựng bộ mô phỏng gồm 3 tiến trình luồng song song (`P0`, `P1`, `P2`) giao tiếp qua hàng đợi an toàn luồng (`queue.Queue`), cài đặt đồng thời đồng hồ Lamport và đồng hồ Vector kích thước 3, tự động phát hiện và ghi nhật ký xung đột đồng thời bằng toán tử song song (`||`). Sản phẩm gồm: mã nguồn đa luồng, dữ liệu mẫu (`sample_events.json`), nhật ký sự kiện & xung đột và báo cáo (`REPORT_Lab03.docx`, `REPORT.md`).
  - **Chương 06 (Lecture 06 — Quorum-Based Key-Value Store: Voting Rules)** — Thư mục: [`lab06_quorum_voting/`](lab06_quorum_voting/) | Báo cáo: [`REPORT_Lab06.docx`](lab06_quorum_voting/REPORT_Lab06.docx), [`REPORT.md`](lab06_quorum_voting/REPORT.md)
    - *Mô tả bài tập*: Cài đặt và kiểm chứng hai bất đẳng thức biểu quyết Gifford Quorum (`NR + NW > N` và `NW > N/2`) cùng biểu quyết có trọng số trên kho Key-Value mô phỏng qua các cấu hình thiên đọc (Read-Heavy `1,5`), cân bằng (Balanced `3,3`), thiên ghi (Write-Heavy `4,3`), kiểm thử chịu lỗi sập nút và chứng minh đọc dữ liệu cũ với cấu hình sai (`2,2`). Sản phẩm gồm: mã nguồn, cấu hình mẫu (`sample_configs.json`), nhật ký console và báo cáo (`REPORT_Lab06.docx`, `REPORT.md`).
  - **Chương 07 (Lecture 07 — Client-Centric Session Proxy Simulator)** — Thư mục: [`lab07_client_centric_proxy/`](lab07_client_centric_proxy/) | Báo cáo: [`REPORT_Lab07.docx`](lab07_client_centric_proxy/REPORT_Lab07.docx), [`REPORT.md`](lab07_client_centric_proxy/REPORT.md)
    - *Mô tả bài tập*: Xây dựng tầng Client Session Proxy giữa ứng dụng Client và 3 bản sao lưu trữ TCP (`S1`, `S2`, `S3`) theo dõi cặp vector phiên (`V_read`, `V_write`) nhằm cưỡng chế tính chất Read-Your-Writes và Monotonic Reads; tự động tạm dừng lệnh đọc khi gặp bản sao cũ, kéo Write-Set còn thiếu và phục hồi nhất quán. Sản phẩm gồm: mã nguồn Proxy & 3 bản sao, dữ liệu mẫu (`sample_session.json`), nhật ký phục hồi và báo cáo (`REPORT_Lab07.docx`, `REPORT.md`).
  - **Chương 12 (Lecture 12 — Distributed File System: NFS/HDFS Simulator)** — Thư mục: [`lab12_dfs_nfs_hdfs/`](lab12_dfs_nfs_hdfs/) | Báo cáo: [`REPORT_Lab12.docx`](lab12_dfs_nfs_hdfs/REPORT_Lab12.docx), [`REPORT.md`](lab12_dfs_nfs_hdfs/REPORT.md)
    - *Mô tả bài tập*: Xây dựng VFS/Metadata Server qua TCP Sockets và 3 Client triển khai NFS Opaque File Handle (`0x...`) kèm bảng tra cứu đường dẫn VFS, bộ đệm cục bộ theo ngữ nghĩa Close-to-Open có kiểm tra hết hạn TTL theo `mtime` và vô hiệu hóa cache, cùng phân mảnh khối HDFS nhân bản 2x trên 3 DataNode tự động tái nhân bản khôi phục khi `DataNode_2` gặp lỗi. Sản phẩm gồm: mã nguồn Server & Client, dữ liệu mẫu (`sample_files.json`), khối lưu trữ `datanodes/`, nhật ký RPC và báo cáo (`REPORT_Lab12.docx`, `REPORT.md`).

- **Mô tả các bước cài đặt và cách thực thi (chạy) chương trình bài tập**:
  1. **Yêu cầu môi trường**: Cài đặt **Python 3.9+** (khuyến nghị Python 3.11+). Toàn bộ 6 bài tập chuyên cần chỉ sử dụng thư viện chuẩn Python 3, không cần cài gói bên ngoài.
  2. **Clone repository về máy**:
     ```bash
     git clone https://github.com/NguyenNgocHoang-N23DCCN021-PTIT/HK1-INT1405-Nhom2-BTCC.git
     cd HK1-INT1405-Nhom2-BTCC
     ```
  3. **Thực thi độc lập từng bài tập theo chương** (thay `<thu_muc_chuong>` bằng một trong 6 thư mục `lab01_latency_hiding`, `lab02_rpc_dns_naming`, `lab03_logical_clocks`, `lab06_quorum_voting`, `lab07_client_centric_proxy`, `lab12_dfs_nfs_hdfs`):
     ```bash
     cd <thu_muc_chuong>
     python main.py --demo             # Chạy mô phỏng đầy đủ các kịch bản
     python -m unittest discover -v    # Chạy bộ kiểm thử tự động
     python main.py                    # Mở menu Terminal tương tác
     ```

- **Ảnh chụp màn hình của chương trình bài tập sinh viên đã chạy**:

### Chương 1 — `lab01_latency_hiding`

![Ảnh chụp màn hình chạy chương trình Chương 1](lab01_latency_hiding/screenshots/run_output.png)
### Chương 2 — `lab02_rpc_dns_naming`

![Ảnh chụp màn hình chạy chương trình Chương 2](lab02_rpc_dns_naming/screenshots/run_output.png)
### Chương 3 — `lab03_logical_clocks`

![Ảnh chụp màn hình chạy chương trình Chương 3](lab03_logical_clocks/screenshots/run_output.png)
### Chương 6 — `lab06_quorum_voting`

![Ảnh chụp màn hình chạy chương trình Chương 6](lab06_quorum_voting/screenshots/run_output.png)
### Chương 7 — `lab07_client_centric_proxy`

![Ảnh chụp màn hình chạy chương trình Chương 7](lab07_client_centric_proxy/screenshots/run_output.png)
### Chương 12 — `lab12_dfs_nfs_hdfs`

![Ảnh chụp màn hình chạy chương trình Chương 12](lab12_dfs_nfs_hdfs/screenshots/run_output.png)
