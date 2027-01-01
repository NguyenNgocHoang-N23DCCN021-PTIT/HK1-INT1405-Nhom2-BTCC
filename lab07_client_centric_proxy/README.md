# Lab 07: Client-Centric Session Proxy Simulator

## (A)

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B)

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Chương 07 (Lecture 07 — Client-Centric Session Proxy Simulator)
  - **Mô tả bài tập như đã giao**: Xây dựng tầng Client Session Proxy giữa ứng dụng Client và 3 bản sao lưu trữ TCP (`S1`, `S2`, `S3`) theo dõi cặp vector phiên (`V_read`, `V_write`) nhằm cưỡng chế tính chất Read-Your-Writes và Monotonic Reads; tự động tạm dừng lệnh đọc khi gặp bản sao cũ, kéo Write-Set còn thiếu và phục hồi nhất quán. Sản phẩm gồm: mã nguồn Proxy & 3 bản sao, dữ liệu mẫu (`sample_session.json`), nhật ký phục hồi và báo cáo (`REPORT_Lab07.docx`, `REPORT.md`).
  - **Tệp trong thư mục bài tập**:
    - `main.py`
    - `proxy_sim.py`
    - `test_lab07.py`
    - `sample_session.json`
    - `REPORT_Lab07.docx` và `REPORT.md` (Báo cáo thực hành chi tiết)
    - `sample_output.txt` (Nhật ký chạy thực tế & kết quả kiểm thử)
    - `screenshots/run_output.png` (Ảnh chụp màn hình thực thi)

  **Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 40% — Session Vector Tracking & Validation | Cặp vector V_read/V_write & phép so sánh thành phần C(S_k) ≥ V_req (Mục 2–3) [1], [3] | Hàm vec_gte() trong proxy_sim.py theo dõi chính xác (1,0,0), (1,1,0) & kiểm chuẩn (4,2) |
| 30% — Monotonic Reads & RYW Enforcement | Định nghĩa 4 đảm bảo hướng Client (Mục 2, Hình 7.1) [1], [3] | Cưỡng chế thành công RYW khi chuyển S1→S2 ('Alice') & Monotonic Reads S2→S3 ('Alice_v2') |
| 20% — Stale Replica Write-Set Recovery | Cơ chế tạm dừng đọc, kéo FETCH_WRITES & áp dụng nhân quả APPLY_WRITES (Mục 2) [3] | S2 tăng (0,0,0)→(1,0,0) & S3 tăng (0,0,0)→(1,1,0) trước khi trả kết quả (Hình 7.3) |
| 10% — Code Documentation & Design Report | Đánh đổi PACELC và liên hệ Cosmos DB / MongoDB Causal Sessions (Mục 2) [4] | Mã nguồn chú thích rõ, sample_session.json, Hình 7.2 & 2/2 unittest PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 7](screenshots/run_output.png)
