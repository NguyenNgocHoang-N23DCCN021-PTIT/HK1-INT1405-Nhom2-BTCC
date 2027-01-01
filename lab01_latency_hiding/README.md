# Lab 01: Client-Server Form-Validation Split Layout — Ẩn Độ Trễ WAN

## (A)

- **Thông tin trường**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh.
- **Thông tin môn học phần**: INT1405 Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã SV**: `N23DCCN021`
  - **Họ tên**: `Nguyễn Ngọc Hoàng`
  - **Email của trường cung cấp**: `n23dccn021@student.ptithcm.edu.vn`

## (B)

- **Thông tin mô tả bài tập**:
  - **Thuộc chương**: Chương 01 (Lecture 01 — Client-Server Form-Validation Split Layout)
  - **Mô tả bài tập như đã giao**: Thiết kế kiến trúc phân tách Client–Server đẩy kiểm tra hợp lệ biểu mẫu xuống phía Client nhằm ẩn độ trễ WAN (giảm số vòng truyền đồng bộ RTT), định nghĩa rõ ranh giới giao diện Client–Server và bảo đảm kiểm tra lại có thẩm quyền tại Server để chống giả mạo / trường hợp biên. Sản phẩm gồm: mã nguồn mô phỏng TCP Client–Server, dữ liệu mẫu (`sample_forms.json`), sơ đồ kiến trúc, lập luận ẩn độ trễ, báo cáo (`REPORT_Lab01.docx`, `REPORT.md`) và ảnh minh chứng.
  - **Tệp trong thư mục bài tập**:
    - `client.py`
    - `main.py`
    - `server.py`
    - `test_lab01.py`
    - `sample_forms.json`
    - `REPORT_Lab01.docx` và `REPORT.md` (Báo cáo thực hành chi tiết)
    - `sample_output.txt` (Nhật ký chạy thực tế & kết quả kiểm thử)
    - `screenshots/run_output.png` (Ảnh chụp màn hình thực thi)

  **Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí chấm điểm | Cơ sở lý thuyết | Bằng chứng thực nghiệm |
|---|---|---|
| 40% — Architecture & Latency-Hiding Rationale | Cơ sở vật lý độ trễ WAN và nguyên lý đẩy kiểm tra xuống Client giảm vòng RTT (Mục 2, Hình 1.1) [1] | Giảm 10 → 4 RTT (−60%) và 1,104.76 → 442.68 ms (−59.9%, 2.50x) (Mục 5, Hình 1.3) |
| 35% — Client-Server Split & Interface Design | Ranh giới lọc cú pháp phi trạng thái (SHA-256) tại Client và lưu trữ có thẩm quyền tại Server (Mục 2–3) [1], [3] | Triển khai GET_VALIDATOR & REGISTER trong server.py, client.py; 7/7 lỗi chặn <0.02 ms (Hình 1.2) |
| 25% — Edge-Case & Security Considerations | Nguyên tắc Client không đáng tin cậy & bắt buộc Server thẩm định lại toàn diện (Mục 2–3) [1], [2] | 4/4 ca giả mạo & biên (bỏ qua Client, trùng tên, tuổi 12/121) bị chặn 100%; 4/4 unittest PASS |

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

![Ảnh chụp màn hình chạy chương trình Chương 1](screenshots/run_output.png)
