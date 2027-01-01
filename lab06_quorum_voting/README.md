# Lab 06: Quorum-Based Key-Value Store — Quy Tắc Biểu Quyết Gifford

## (A)

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B)

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Chương 06 (Lecture 06 — Quorum-Based Key-Value Store: Voting Rules)
  - **Mô tả bài tập như đã giao**: Cài đặt và kiểm chứng hai bất đẳng thức biểu quyết Gifford Quorum (`NR + NW > N` và `NW > N/2`) cùng biểu quyết có trọng số trên kho Key-Value mô phỏng qua các cấu hình thiên đọc (Read-Heavy `1,5`), cân bằng (Balanced `3,3`), thiên ghi (Write-Heavy `4,3`), kiểm thử chịu lỗi sập nút và chứng minh đọc dữ liệu cũ với cấu hình sai (`2,2`). Sản phẩm gồm: mã nguồn, cấu hình mẫu (`sample_configs.json`), nhật ký console và báo cáo (`REPORT_Lab06.docx`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - `main.py`
    - `quorum_store.py`
    - `test_lab06.py`
    - `sample_configs.json`
    - `REPORT_Lab06.docx` và `REPORT.md` (Báo cáo thực hành chi tiết)
    - `sample_output.txt` (Nhật ký chạy thực tế & kết quả kiểm thử)
    - `screenshots/run_output.png` (Ảnh chụp màn hình thực thi)

  **Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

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

- **Ảnh chụp màn hình của chương trình bài tập sinh viên đã chạy**:

![Ảnh chụp màn hình chạy chương trình Chương 6](screenshots/run_output.png)
