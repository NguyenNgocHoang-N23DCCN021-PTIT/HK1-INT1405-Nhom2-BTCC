# Lab 12: Distributed File System Simulator — NFS & HDFS

## (A) Thông tin trường, môn học phần và sinh viên

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B) Mô tả bài tập, hướng dẫn cài đặt và minh chứng chạy chương trình

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Bài giảng 12 (Lecture 12 — Distributed File System: NFS/HDFS Simulator) | Giáo trình *Distributed Systems: Principles and Paradigms (2nd Ed.)*: **Chapter 11 – Distributed File Systems** (Mục 11.1 Architecture, Mục 11.3–11.4 RPCs & Naming in NFS, Mục 11.5–11.6 Semantics of File Sharing & Caching/Replication, tr. 491–528)
  - **Mô tả bài tập như đã giao**: Xây dựng VFS/Metadata Server qua TCP Sockets và 3 Client triển khai NFS Opaque File Handle (`0x...`) kèm bảng tra cứu đường dẫn VFS, bộ đệm cục bộ theo ngữ nghĩa Close-to-Open có kiểm tra hết hạn TTL theo `mtime` và vô hiệu hóa cache, cùng phân mảnh khối HDFS nhân bản 2x trên 3 DataNode tự động tái nhân bản khôi phục khi `DataNode_2` gặp lỗi. Sản phẩm gồm: mã nguồn Server & Client, dữ liệu mẫu (`sample_files.json`), khối lưu trữ `datanodes/`, nhật ký RPC và báo cáo (`REPORT_Lab12.pdf`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - [dfs_sim.py](dfs_sim.py) — TCP VFS/Metadata Server (File Handle, HDFS 2x) và 3 NFSClient (Close-to-Open TTL)
    - [sample_files.json](sample_files.json) — Dữ liệu mẫu đường dẫn VFS, nội dung tệp, chu kỳ TTL và tham số phân mảnh HDFS
    - [main.py](main.py) — Chương trình chính chạy Lookup, Close-to-Open TTL và phục hồi sập DataNode_2
    - [test_lab12.py](test_lab12.py) — Bộ 2 kiểm thử tự động unittest
    - [datanodes/](datanodes/) — Thư mục chứa các khối dữ liệu HDFS nhân bản 2x thực tế trên đĩa
    - [REPORT.md](REPORT.md) — Báo cáo chi tiết lý thuyết, kiến trúc & thực nghiệm (xem trực tiếp trên GitHub)
    - [REPORT_Lab12.pdf](REPORT_Lab12.pdf) — Bản báo cáo PDF chuẩn in ấn (xem trực tiếp trên GitHub)
    - [figures/](figures/) — 3 sơ đồ minh họa: [Hình 12.1](figures/fig0_theory.png) (lý thuyết), [Hình 12.2](figures/fig1_arch.png) (kiến trúc), [Hình 12.3](figures/fig2_metrics.png) (đánh giá)
    - [sample_output.txt](sample_output.txt) — Nhật ký chạy thực tế đầy đủ và kết quả kiểm thử tự động
    - [screenshots/run_output.png](screenshots/run_output.png) — Ảnh chụp màn hình cửa sổ Windows PowerShell khi chạy

  **Bảng đối chiếu các tiêu chí của bài tập**:

  > **Ghi chú tham chiếu**: Toàn bộ các Mục, trích dẫn [1], [2], ... và các sơ đồ Hình 12.1, Hình 12.2, Hình 12.3 trong bảng dưới đây được trình bày chi tiết trong báo cáo [REPORT.md](REPORT.md) (xem trực tiếp trên GitHub) và bản PDF [REPORT_Lab12.pdf](REPORT_Lab12.pdf). Xem nhanh từng sơ đồ: [Hình 12.1](figures/fig0_theory.png) · [Hình 12.2](figures/fig1_arch.png) · [Hình 12.3](figures/fig2_metrics.png).

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 30% — NFS File Handle & VFS Lookup | Tầng VFS & Opaque File Handle không trạng thái cho RPC NFS (Mục 2, Hình 12.1) [1], [3] | LOOKUP '/docs/file.txt' → FH 0x01FE61 & đủ RPC OPEN, GETATTR, READ, WRITE |
| 30% — Close-to-Open Caching & TTL | Ngữ nghĩa Close-to-Open và kiểm tra hết hạn TTL qua mtime (Mục 2) [1], [3] | CLIENT_1 Cache HIT trong 0.35s (0 RPC); sau CLIENT_2 ghi (mtime 17000050) → Invalidate |
| 25% — HDFS Chunk Slicing & 2x Recovery | Tách Metadata/DataNode, cắt khối & tái nhân bản khối suy giảm (Mục 2) [4], [5] | Cắt khối 32B nhân bản 2x ra datanodes/; sập DataNode_2 tự tái nhân bản 4 khối & CLIENT_3 đọc OK |
| 15% — Code Quality, Docs & Design Report | Tách đường điều khiển Metadata khỏi lưu trữ khối giúp dễ mở rộng (Mục 2) [1], [4] | Kiến trúc TCP sạch, sample_files.json, Hình 12.2–12.3 & 2/2 unittest PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 12](screenshots/run_output.png)
