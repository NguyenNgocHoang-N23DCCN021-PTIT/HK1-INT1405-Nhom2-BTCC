# Lab 12: Distributed File System Simulator — NFS & HDFS

## (A)

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B)

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Chương 12 (Lecture 12 — Distributed File System: NFS/HDFS Simulator)
  - **Mô tả bài tập như đã giao**: Xây dựng VFS/Metadata Server qua TCP Sockets và 3 Client triển khai NFS Opaque File Handle (`0x...`) kèm bảng tra cứu đường dẫn VFS, bộ đệm cục bộ theo ngữ nghĩa Close-to-Open có kiểm tra hết hạn TTL theo `mtime` và vô hiệu hóa cache, cùng phân mảnh khối HDFS nhân bản 2x trên 3 DataNode tự động tái nhân bản khôi phục khi `DataNode_2` gặp lỗi. Sản phẩm gồm: mã nguồn Server & Client, dữ liệu mẫu (`sample_files.json`), khối lưu trữ `datanodes/`, nhật ký RPC và báo cáo (`REPORT_Lab12.docx`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - `dfs_sim.py`
    - `main.py`
    - `test_lab12.py`
    - `sample_files.json`
    - `REPORT_Lab12.docx` và `REPORT.md` (Báo cáo thực hành chi tiết)
    - `sample_output.txt` (Nhật ký chạy thực tế & kết quả kiểm thử)
    - `screenshots/run_output.png` (Ảnh chụp màn hình thực thi)

  **Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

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

- **Ảnh chụp màn hình của chương trình bài tập sinh viên đã chạy**:

![Ảnh chụp màn hình chạy chương trình Chương 12](screenshots/run_output.png)
