# Lab 12: Distributed File System Simulator — NFS & HDFS

> **Lưu ý kiến trúc độc lập**: Thư mục này là một dự án / Git repository hoàn toàn độc lập cho **Chương 12** (tên repo đề xuất: `INT1405-Lab12-DFS-NFS-HDFS`), không phụ thuộc bất kỳ mã nguồn hay script chạy chung nào bên ngoài.

## (A) Thông tin định danh

- **Trường / Khoa**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Môn học phần**: INT1405 Hệ thống Phân tán
- **Sinh viên thực hiện**:
  - **Mã SV**: `N23DCCN021`
  - **Họ và tên**: `Nguyễn Ngọc Hoàng`
  - **Email trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

---

## (B) Mô tả bài tập, Hướng dẫn cài đặt & Minh chứng chạy chương trình

### 1. Thông tin & Mô tả bài tập
- **Chương / Bài giảng**: `Lecture 12 — Group 1 Attendance Lab (distributed_systems_lab_assignments.xlsx)`
- **Phân nhóm chấm điểm**: `Group 1 — Attendance Labs`
- **Mô tả yêu cầu bài tập**: Xây dựng VFS/Metadata Server qua TCP Sockets và 3 Client triển khai NFS Opaque File Handle, bộ đệm Close-to-Open kèm kiểm tra TTL mtime và phân mảnh HDFS nhân bản 2x tự phục hồi khi mất DataNode.

**Mục tiêu kỹ thuật cụ thể**:
1. Cài đặt bảng tra cứu đường dẫn VFS sinh Opaque File Handle (0x...) cùng đầy đủ RPC NFS gồm LOOKUP, GETATTR, OPEN, READ và WRITE (30%) [1], [2], [3].
2. Triển khai bộ đệm Close-to-Open phía Client có hết hạn TTL theo mtime và tự động vô hiệu hóa cache khi tệp bị sửa đổi (30%) [1], [2], [3].
3. Cắt khối HDFS nhân bản 2x trên 3 DataNode, tự động khôi phục khi DataNode hỏng và trình bày kiến trúc socket sạch kèm báo cáo thiết kế (25% + 15%) [1], [2], [5].

**Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí Rubric | Cơ sở lý thuyết | Bằng chứng thực nghiệm đạt chuẩn 10/10 |
|---|---|---|
| 30% — NFS File Handle & VFS Lookup | Tầng VFS & Opaque File Handle không trạng thái cho RPC NFS (Mục 2, Hình 12.1) [1], [3] | LOOKUP '/docs/file.txt' → FH 0x01FE61 & đủ RPC OPEN, GETATTR, READ, WRITE |
| 30% — Close-to-Open Caching & TTL | Ngữ nghĩa Close-to-Open và kiểm tra hết hạn TTL qua mtime (Mục 2) [1], [3] | CLIENT_1 Cache HIT trong 0.35s (0 RPC); sau CLIENT_2 ghi (mtime 17000050) → Invalidate |
| 25% — HDFS Chunk Slicing & 2x Recovery | Tách Metadata/DataNode, cắt khối & tái nhân bản khối suy giảm (Mục 2) [4], [5] | Cắt khối 32B nhân bản 2x ra datanodes/; sập DataNode_2 tự tái nhân bản 4 khối & CLIENT_3 đọc OK |
| 15% — Code Quality, Docs & Design Report | Tách đường điều khiển Metadata khỏi lưu trữ khối giúp dễ mở rộng (Mục 2) [1], [4] | Kiến trúc TCP sạch, sample_files.json, Hình 12.2–12.3 & 2/2 unittest PASS |

### 2. Cấu trúc dự án độc lập (Mã nguồn, Dữ liệu mẫu & Báo cáo)
- `dfs_sim.py` — Mã nguồn Python độc lập
- `main.py` — Mã nguồn Python độc lập
- `test_lab12.py` — Mã nguồn Python độc lập
- `sample_files.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `requirements.txt` & `.gitignore` — Khai báo môi trường và cấu hình Git độc lập
- `REPORT_Lab12.docx` — Báo cáo thực hành chuyên biệt (chuẩn 2 màu đen trắng, 11pt, 3 sơ đồ)
- `REPORT.md` — Bản báo cáo Markdown đồng bộ
- `sample_output.txt` — Nhật ký chạy thực tế và kết quả kiểm thử tự động
- `screenshots/run_output.png` — Ảnh chụp màn hình thực thi chương trình trên Terminal

### 3. Hướng dẫn cài đặt & Cách thực thi chương trình (Đứng ngay tại thư mục gốc repo này)

**Bước 1 — Cài đặt môi trường (Python 3.9+, khuyến nghị Python 3.11+)**:
```bash
# Chỉ dùng thư viện chuẩn Python 3 (requirements.txt không yêu cầu gói ngoài)
```

**Bước 2 — Chạy mô phỏng tự động đầy đủ các kịch bản (`--demo`)**:
```bash
python main.py --demo             # Chạy VFS File Handle, Close-to-Open TTL & HDFS 2x Recovery
```

**Bước 3 — Chạy bộ kiểm thử tự động (`unittest`)**:
```bash
python -m unittest discover -v
```

**Bước 4 — Chạy chế độ menu Terminal tương tác**:
```bash
python main.py
```

### 4. Ảnh chụp màn hình kết quả chạy chương trình
![Kết quả chạy chương trình Lab 12](screenshots/run_output.png)

### 5. Sơ đồ kiến trúc & Kết quả định lượng
![Hình 12.2: Kiến trúc Lab 12 gồm 3 Client, VFS/HDFS Master và cơ chế tự phục hồi 2x khi DataNode_2 sập.](figures/fig1_arch.png)

![Hình 12.3: Phân bố khối HDFS trên DataNode_1..3 và chi phí xác thực TTL / tái nhân bản 2x.](figures/fig2_metrics.png)
