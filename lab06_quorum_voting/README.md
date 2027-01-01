# Lab 06: Quorum-Based Key-Value Store — Quy Tắc Biểu Quyết Gifford

> **Lưu ý kiến trúc độc lập**: Thư mục này là một dự án / Git repository hoàn toàn độc lập cho **Chương 6** (tên repo đề xuất: `INT1405-Lab06-Quorum-Voting`), không phụ thuộc bất kỳ mã nguồn hay script chạy chung nào bên ngoài.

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
- **Chương / Bài giảng**: `Lecture 06 — Group 1 Attendance Lab (distributed_systems_lab_assignments.xlsx)`
- **Phân nhóm chấm điểm**: `Group 1 — Attendance Labs`
- **Mô tả yêu cầu bài tập**: Cài đặt và kiểm chứng hai bất đẳng thức biểu quyết Gifford Quorum (NR + NW > N và NW > N/2) trên kho Key-Value mô phỏng cho các cấu hình Read-Heavy, Balanced, Write-Heavy và kiểm thử chịu lỗi.

**Mục tiêu kỹ thuật cụ thể**:
1. Cài đặt bộ kiểm tra toán học cho hai bất đẳng thức Gifford Quorum (NR + NW > N và NW > N/2) cùng biểu quyết có trọng số (45%) [1], [2], [3].
2. Kiểm thử đầy đủ các cấu hình Read-Heavy (1,5), Balanced (3,3), Write-Heavy (4,3), chịu lỗi nút sập và cấu hình lỗi (2,2), (4,2) từ sample_configs.json (35%) [2], [3].
3. Xuất nhật ký thực nghiệm rõ ràng và phân tích sự đánh đổi giữa độ trễ, tính sẵn sàng và khả năng chịu lỗi của từng cấu hình Quorum (20%) [1], [2].

**Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí Rubric | Cơ sở lý thuyết | Bằng chứng thực nghiệm đạt chuẩn 10/10 |
|---|---|---|
| 45% — Gifford Quorum Inequality Validation | Hai bất đẳng thức NR+NW>N, NW>N/2 & Weighted Voting (Mục 2, Hình 6.1) [1], [3] | Kiểm chuẩn 6 hồ sơ sample_configs.json + Weighted [2,2,1,1,1]; chặn (2,2), (4,2) |
| 35% — Read/Write Configuration Tests | Cận chịu lỗi đọc N−NR, ghi N−NW và phân tích Read/Write-Heavy (Mục 2–3) [1] | Thực nghiệm Read-Heavy, Balanced, Write-Heavy, sập 1–3 nút & chứng minh đọc cũ (2,2) |
| 20% — Documentation & Trace Output | Tổng hợp đánh đổi độ trễ–sẵn sàng trong Cassandra/Chubby (Mục 2–3) [1], [2] | Log console 4 bước rõ ràng, Hình 6.2–6.3 & 4/4 unittest PASS |

### 2. Cấu trúc dự án độc lập (Mã nguồn, Dữ liệu mẫu & Báo cáo)
- `main.py` — Mã nguồn Python độc lập
- `quorum_store.py` — Mã nguồn Python độc lập
- `test_lab06.py` — Mã nguồn Python độc lập
- `sample_configs.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `requirements.txt` & `.gitignore` — Khai báo môi trường và cấu hình Git độc lập
- `REPORT_Lab06.docx` — Báo cáo thực hành chuyên biệt (chuẩn 2 màu đen trắng, 11pt, 3 sơ đồ)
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
python main.py --demo             # Đọc sample_configs.json và kiểm thử Gifford Quorum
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
![Kết quả chạy chương trình Lab 06](screenshots/run_output.png)

### 5. Sơ đồ kiến trúc & Kết quả định lượng
![Hình 6.2: Đối chiếu giao thoa hợp lệ (3,3) tại R3 và lỗi tách rời đọc dữ liệu cũ ở cấu hình (2,2) [2], [3].](figures/fig1_arch.png)

![Hình 6.3: So sánh khả năng chịu lỗi đọc và lỗi ghi giữa các cấu hình Gifford Quorum trên N = 5 và N = 7.](figures/fig2_metrics.png)
