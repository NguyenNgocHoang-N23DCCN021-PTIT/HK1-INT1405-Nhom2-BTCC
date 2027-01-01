# Lab 07: Client-Centric Session Proxy Simulator

> **Lưu ý kiến trúc độc lập**: Thư mục này là một dự án / Git repository hoàn toàn độc lập cho **Chương 7** (tên repo đề xuất: `INT1405-Lab07-Client-Centric-Proxy`), không phụ thuộc bất kỳ mã nguồn hay script chạy chung nào bên ngoài.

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
- **Chương / Bài giảng**: `Lecture 07 — Group 1 Attendance Lab (distributed_systems_lab_assignments.xlsx)`
- **Phân nhóm chấm điểm**: `Group 1 — Attendance Labs`
- **Mô tả yêu cầu bài tập**: Xây dựng tầng Client Session Proxy giữa ứng dụng Client và 3 bản sao lưu trữ (S1, S2, S3) theo dõi cặp vector phiên V_read, V_write để cưỡng chế Monotonic Reads và Read-Your-Writes.

**Mục tiêu kỹ thuật cụ thể**:
1. Triển khai tầng Client Session Proxy theo dõi và so sánh đúng cặp vector phiên V_write, V_read trên 3 bản sao TCP S1, S2, S3 (40%) [1], [2].
2. Cưỡng chế nghiêm ngặt Monotonic Reads và Read-Your-Writes khi Client di chuyển giữa các bản sao (30%) [1], [2], [3].
3. Tạm dừng lệnh đọc tại bản sao tụt hậu, kéo Write Set còn thiếu về đồng bộ bù và trình bày báo cáo thiết kế rõ ràng (20% + 10%) [1], [2].

**Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí Rubric | Cơ sở lý thuyết | Bằng chứng thực nghiệm đạt chuẩn 10/10 |
|---|---|---|
| 40% — Session Vector Tracking & Validation | Cặp vector V_read/V_write & phép so sánh thành phần C(S_k) ≥ V_req (Mục 2–3) [1], [3] | Hàm vec_gte() trong proxy_sim.py theo dõi chính xác (1,0,0), (1,1,0) & kiểm chuẩn (4,2) |
| 30% — Monotonic Reads & RYW Enforcement | Định nghĩa 4 đảm bảo hướng Client (Mục 2, Hình 7.1) [1], [3] | Cưỡng chế thành công RYW khi chuyển S1→S2 ('Alice') & Monotonic Reads S2→S3 ('Alice_v2') |
| 20% — Stale Replica Write-Set Recovery | Cơ chế tạm dừng đọc, kéo FETCH_WRITES & áp dụng nhân quả APPLY_WRITES (Mục 2) [3] | S2 tăng (0,0,0)→(1,0,0) & S3 tăng (0,0,0)→(1,1,0) trước khi trả kết quả (Hình 7.3) |
| 10% — Code Documentation & Design Report | Đánh đổi PACELC và liên hệ Cosmos DB / MongoDB Causal Sessions (Mục 2) [4] | Mã nguồn chú thích rõ, sample_session.json, Hình 7.2 & 2/2 unittest PASS |

### 2. Cấu trúc dự án độc lập (Mã nguồn, Dữ liệu mẫu & Báo cáo)
- `main.py` — Mã nguồn Python độc lập
- `proxy_sim.py` — Mã nguồn Python độc lập
- `test_lab07.py` — Mã nguồn Python độc lập
- `sample_session.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `requirements.txt` & `.gitignore` — Khai báo môi trường và cấu hình Git độc lập
- `REPORT_Lab07.docx` — Báo cáo thực hành chuyên biệt (chuẩn 2 màu đen trắng, 11pt, 3 sơ đồ)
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
python main.py --demo             # Chạy RYW, Monotonic Reads và kiểm chứng Vector Clock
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
![Kết quả chạy chương trình Lab 07](screenshots/run_output.png)

### 5. Sơ đồ kiến trúc & Kết quả định lượng
![Hình 7.2: Kiến trúc Client Session Proxy đồng bộ Write Set giữa ba bản sao S1, S2, S3 trong Lab 07.](figures/fig1_arch.png)

![Hình 7.3: So sánh Vector Clock của bản sao cũ S2 và S3 trước và sau khi Session Proxy kéo bù dữ liệu.](figures/fig2_metrics.png)
