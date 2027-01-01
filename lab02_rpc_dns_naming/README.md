# Lab 02: Communication & Naming Lab — RPC Stub & Hệ thống Vùng DNS

> **Lưu ý kiến trúc độc lập**: Thư mục này là một dự án / Git repository hoàn toàn độc lập cho **Chương 2** (tên repo đề xuất: `INT1405-Lab02-RPC-DNS-Naming`), không phụ thuộc bất kỳ mã nguồn hay script chạy chung nào bên ngoài.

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
- **Chương / Bài giảng**: `Lecture 02 — Group 1 Attendance Lab (distributed_systems_lab_assignments.xlsx)`
- **Phân nhóm chấm điểm**: `Group 1 — Attendance Labs`
- **Mô tả yêu cầu bài tập**: Cấu hình cặp RPC Client–Server Stub (tuần tự hóa nhị phân Big-Endian) và hệ thống vùng DNS phân cấp với đầy đủ bản ghi A, NS, CNAME; kiểm chứng nhật ký phân giải Lặp/Đệ quy và gọi RPC đầu–cuối.

**Mục tiêu kỹ thuật cụ thể**:
1. Cấu hình đúng cặp RPC Client Stub – Server Stub đóng gói nhị phân Big-Endian và cây vùng DNS gồm các bản ghi A, NS, CNAME (40%) [1], [2].
2. Kiểm chứng nhật ký thực thi cho cả lời gọi RPC đầu–cuối lẫn hai cơ chế phân giải DNS Lặp (Iterative) và Đệ quy có bộ đệm (Recursive) (40%) [1], [2].
3. Tổng hợp ngắn gọn hành vi truyền thông và phân giải tên quan sát được từ thực nghiệm (20%) [1], [2].

**Bảng tiêu chí chấm điểm (Full Grading Rubric — 10 điểm)**:

| Mốc % & Tiêu chí Rubric | Cơ sở lý thuyết | Bằng chứng thực nghiệm đạt chuẩn 10/10 |
|---|---|---|
| 40% — RPC Stub / DNS Zone Configuration | Lý thuyết Parameter Marshaling Big-Endian & cây vùng DNS A/NS/CNAME (Mục 2–3, Hình 2.1) [1] | rpc_stub.py (17B/37B/23B Big-Endian) & dns_zones.json 4 vùng đủ A, NS, CNAME |
| 40% — Resolution & Query Trace Verification | Cơ chế gọi RPC đầu–cuối và phân giải Lặp vs. Đệ quy có Cache TTL (Mục 2, Hình 2.2) [1], [2] | Log đầy đủ 3 lời gọi RPC đầu–cuối, DNS Iterative 5 bước & Recursive Cache HIT 0 bước |
| 20% — Short Lab Summary | Tổng hợp hiệu quả khung nhị phân RPC & khả năng mở rộng vùng DNS có Cache (Mục 2) [1], [3] | Bảng tổng hợp Mục 5, biểu đồ Hình 2.3 & 4/4 kiểm thử đơn vị PASS |

### 2. Cấu trúc dự án độc lập (Mã nguồn, Dữ liệu mẫu & Báo cáo)
- `dns_resolver.py` — Mã nguồn Python độc lập
- `main.py` — Mã nguồn Python độc lập
- `rpc_stub.py` — Mã nguồn Python độc lập
- `test_lab02.py` — Mã nguồn Python độc lập
- `dns_zones.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `sample_rpc_dns_queries.json` — Dữ liệu mẫu / Đặc tả đầu vào
- `requirements.txt` & `.gitignore` — Khai báo môi trường và cấu hình Git độc lập
- `REPORT_Lab02.docx` — Báo cáo thực hành chuyên biệt (chuẩn 2 màu đen trắng, 11pt, 3 sơ đồ)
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
python main.py --demo             # Chạy RPC Big-Endian Stub & DNS Iterative/Recursive + Cache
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
![Kết quả chạy chương trình Lab 02](screenshots/run_output.png)

### 5. Sơ đồ kiến trúc & Kết quả định lượng
![Hình 2.2: Đối chiếu luồng phân giải DNS Lặp (Iterative) và Đệ quy có bộ đệm (Recursive + Cache) [1], [2].](figures/fig1_arch.png)

![Hình 2.3: Số bước truy vấn DNS (Iterative vs. Recursive Cache HIT) và kích thước khung RPC Big-Endian.](figures/fig2_metrics.png)
