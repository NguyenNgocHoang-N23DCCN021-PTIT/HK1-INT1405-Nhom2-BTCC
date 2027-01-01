# Lab 03: Logical Clock Simulator — Lamport & Vector Clocks

> **Lưu ý kiến trúc độc lập**: Thư mục này là một dự án / Git repository hoàn toàn độc lập cho **Chương 3** (tên repo đề xuất: `INT1405-Lab03-Logical-Clocks`), không phụ thuộc bất kỳ mã nguồn hay script chạy chung nào bên ngoài.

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
- **Chương / Bài giảng**: `Lecture 03 — Group 1 Attendance Lab (distributed_systems_lab_assignments.xlsx)`
- **Phân nhóm chấm điểm**: `Group 1 — Attendance Labs`
- **Mô tả yêu cầu bài tập**: Xây dựng bộ mô phỏng 3 tiến trình luồng song song (P0, P1, P2) giao tiếp qua hàng đợi an toàn luồng, cập nhật đồng thời đồng hồ Lamport và Vector cùng phát hiện xung đột song song (||).

**Mục tiêu kỹ thuật cụ thể**:
1. Cài đặt cơ chế cập nhật chính xác cho đồng hồ Lamport trên các sự kiện cục bộ, gửi và nhận (25%) [1], [2], [3].
2. Cài đặt logic gộp cực đại từng thành phần cho đồng hồ Vector kích thước 3 trên 3 tiến trình P0, P1, P2 (35%) [1], [2], [4].
3. Đánh giá chính xác toán tử đồng thời (||) để phát hiện xung đột nhân quả và duy trì đồng bộ đa luồng sạch với nhật ký minh bạch (20% + 20%) [1], [2].

**Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí Rubric | Cơ sở lý thuyết | Bằng chứng thực nghiệm đạt chuẩn 10/10 |
|---|---|---|
| 25% — Lamport Clock Update Mechanics | Quy tắc tăng LC + 1 & max(LC, t) + 1 cho local/send/recv (Mục 2, Hình 3.1) [1], [3] | Phần A tăng chuẩn 1→5; Phần B đạt cuối P0=10, P1=11, P2=11 (Mục 5) |
| 35% — Vector Clock Merge Logic | Gộp cực đại từng chiều trên mảng 3 phần tử & đẳng cấu nhân quả (Mục 2–3) [1], [4] | Gộp [0,0,1] & [2,2,0] → [2,2,2]; Phần B ra [9,7,1], [7,10,8], [6,8,9] (Hình 3.3) |
| 20% — Concurrency Conflict Detection (||) | Điều kiện không so sánh được giữa hai Vector trước bước gộp (Mục 2–3) [4] | Phát hiện đúng [0,0,1]||[2,2,0], [2,1,3]||[2,2,2] và 9 CONFLICT trong Phần B |
| 20% — Code Quality & Logging Transparency | Truyền tin không chia sẻ bộ nhớ qua queue.Queue chống race condition (Mục 2) [1] | 3 luồng đồng bộ sạch, 37 dòng log minh bạch, sample_events.json & 3/3 unittest PASS |

### 2. Cấu trúc dự án độc lập (Mã nguồn, Dữ liệu mẫu & Báo cáo)
- `main.py` — Mã nguồn Python độc lập
- `simulator.py` — Mã nguồn Python độc lập
- `test_lab03.py` — Mã nguồn Python độc lập
- `sample_events.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `requirements.txt` & `.gitignore` — Khai báo môi trường và cấu hình Git độc lập
- `REPORT_Lab03.docx` — Báo cáo thực hành chuyên biệt (chuẩn 2 màu đen trắng, 11pt, 3 sơ đồ)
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
python main.py --demo --steps 8   # Tùy chỉnh số bước mỗi luồng (P0, P1, P2)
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
![Kết quả chạy chương trình Lab 03](screenshots/run_output.png)

### 5. Sơ đồ kiến trúc & Kết quả định lượng
![Hình 3.2: Biểu đồ không–thời gian Lab 03 và điểm phát hiện xung đột [0,0,1] || [2,2,0] [2].](figures/fig1_arch.png)

![Hình 3.3: Thống kê 37 sự kiện mô phỏng đa luồng (9 xung đột song song) và thanh ghi đồng hồ cuối.](figures/fig2_metrics.png)
