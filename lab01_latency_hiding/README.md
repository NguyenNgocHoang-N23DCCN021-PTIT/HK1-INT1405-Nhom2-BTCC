# Lab 01: Client-Server Form-Validation Split Layout — Ẩn Độ Trễ WAN

> **Lưu ý kiến trúc độc lập**: Thư mục này là một dự án / Git repository hoàn toàn độc lập cho **Chương 1** (tên repo đề xuất: `INT1405-Lab01-Latency-Hiding`), không phụ thuộc bất kỳ mã nguồn hay script chạy chung nào bên ngoài.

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
- **Chương / Bài giảng**: `Lecture 01 — Group 1 Attendance Lab (distributed_systems_lab_assignments.xlsx)`
- **Phân nhóm chấm điểm**: `Group 1 — Attendance Labs`
- **Mô tả yêu cầu bài tập**: Thiết kế kiến trúc phân tách Client–Server đẩy kiểm tra hợp lệ biểu mẫu xuống Client để ẩn độ trễ WAN, tách rõ giao diện kiểm tra hai phía và bảo đảm kiểm tra lại có thẩm quyền tại Server chống giả mạo.

**Mục tiêu kỹ thuật cụ thể**:
1. Thiết kế kiến trúc phân tách Client–Server và lập luận rõ cơ sở ẩn độ trễ WAN bằng kiểm tra biểu mẫu phía Client nhằm giảm thiểu các vòng truyền đồng bộ RTT (40%) [1], [2].
2. Định nghĩa ranh giới giao diện giữa kiểm tra cú pháp phía Client (tải mã kèm băm SHA-256) và kiểm tra có thẩm quyền phía Server (35%) [1], [2], [3].
3. Phân tích và kiểm chứng các trường hợp biên cùng bảo mật chống giả mạo khi Client độc hại bỏ qua kiểm tra cục bộ gửi trực tiếp lên Server (25%) [1], [2].

**Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí Rubric | Cơ sở lý thuyết | Bằng chứng thực nghiệm đạt chuẩn 10/10 |
|---|---|---|
| 40% — Architecture & Latency-Hiding Rationale | Cơ sở vật lý độ trễ WAN và nguyên lý đẩy kiểm tra xuống Client giảm vòng RTT (Mục 2, Hình 1.1) [1] | Giảm 10 → 4 RTT (−60%) và 1,104.76 → 442.68 ms (−59.9%, 2.50x) (Mục 5, Hình 1.3) |
| 35% — Client-Server Split & Interface Design | Ranh giới lọc cú pháp phi trạng thái (SHA-256) tại Client và lưu trữ có thẩm quyền tại Server (Mục 2–3) [1], [3] | Triển khai GET_VALIDATOR & REGISTER trong server.py, client.py; 7/7 lỗi chặn <0.02 ms (Hình 1.2) |
| 25% — Edge-Case & Security Considerations | Nguyên tắc Client không đáng tin cậy & bắt buộc Server thẩm định lại toàn diện (Mục 2–3) [1], [2] | 4/4 ca giả mạo & biên (bỏ qua Client, trùng tên, tuổi 12/121) bị chặn 100%; 4/4 unittest PASS |

### 2. Cấu trúc dự án độc lập (Mã nguồn, Dữ liệu mẫu & Báo cáo)
- `client.py` — Mã nguồn Python độc lập
- `main.py` — Mã nguồn Python độc lập
- `server.py` — Mã nguồn Python độc lập
- `test_lab01.py` — Mã nguồn Python độc lập
- `sample_forms.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `requirements.txt` & `.gitignore` — Khai báo môi trường và cấu hình Git độc lập
- `REPORT_Lab01.docx` — Báo cáo thực hành chuyên biệt (chuẩn 2 màu đen trắng, 11pt, 3 sơ đồ)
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
python main.py --demo --rtt 100   # Tùy chỉnh WAN RTT (mặc định 100 ms)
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
![Kết quả chạy chương trình Lab 01](screenshots/run_output.png)

### 5. Sơ đồ kiến trúc & Kết quả định lượng
![Hình 1.2: Kiến trúc tập trung so với kiến trúc phân tách Client–Server kèm thẩm định chống giả mạo [1], [2].](figures/fig1_arch.png)

![Hình 1.3: So sánh tổng thời gian thực thi và số vòng WAN RTT giữa hai kiến trúc trên 10 lượt đăng ký.](figures/fig2_metrics.png)
