# Lab 03: Logical Clock Simulator — Lamport & Vector Clocks

- **Môn học**: INT1405 Hệ thống Phân tán
- **Bài giảng tham chiếu**: `Lecture 03: Time, Physical Clocks, and Clock Synchronization (Lect03_time_and_synchronization.pdf — Bài giảng của Thầy Lê Hà Thanh)`
- **Phân nhóm**: `Group 1 — Attendance Labs`
- **Giao diện thực thi**: 100% Terminal — Python 3 (dự án độc lập).
- **Bản PDF chuẩn in ấn**: [REPORT_Lab03.pdf](REPORT_Lab03.pdf)

---

## 1. Mục tiêu & Yêu cầu bài thực hành
1. Cài đặt cơ chế cập nhật chính xác cho đồng hồ Lamport trên các sự kiện cục bộ, gửi và nhận (25%) [1], [2], [3].
2. Cài đặt logic gộp cực đại từng thành phần cho đồng hồ Vector kích thước 3 trên 3 tiến trình P0, P1, P2 (35%) [1], [2], [4].
3. Đánh giá chính xác toán tử đồng thời (||) để phát hiện xung đột nhân quả và duy trì đồng bộ đa luồng sạch với nhật ký minh bạch (20% + 20%) [1], [2].

## 2. Cơ sở lý thuyết

Hình 3.1 trực quan hóa chuỗi cập nhật đồng hồ logic khi truyền thông điệp cùng cây quyết định phân biệt quan hệ nhân quả (a → b) với xung đột song song (a || b) [1], [3], [4]:

![Hình 3.1: Luồng cập nhật đồng hồ Lamport/Vector và cây quyết định nhân quả.](figures/fig0_theory.png)
*Hình 3.1: Luồng cập nhật đồng hồ Lamport/Vector và cây quyết định nhân quả.*

- **Lý thuyết cập nhật Đồng hồ Lamport (25%): **Bộ đếm vô hướng LC tăng 1 ở sự kiện cục bộ/gửi và gán LC[j] := max(LC[j], t_msg) + 1 khi nhận tin, bảo đảm chiều thuận a → b ⇒ LC(a) < LC(b) nhưng không phân biệt được sự kiện song song [1], [3].
- **Lý thuyết gộp Đồng hồ Vector (35%): **Mảng nguyên 3 chiều VC (ứng với P0, P1, P2) thực hiện gộp cực đại từng thành phần VC[k] := max(VC[k], Vm[k]) rồi tăng VC[j] += 1 khi nhận tin, đạt đẳng cấu nhân quả hai chiều a → b ⇔ VC(a) < VC(b) [1], [4].
- **Lý thuyết phát hiện xung đột đồng thời || (20%): **Hai sự kiện xảy ra song song (a || b) khi các tọa độ Vector trái chiều nhau (nhánh đen Hình 3.1B); phép kiểm tra || phải chạy ngay trước bước gộp Vector khi nhận tin để phát hiện xung đột chính xác [1], [4].
- **Lý thuyết đồng bộ đa luồng & Minh bạch nhật ký (20%): **Cách ly thanh ghi đồng hồ trong từng luồng và truyền tin hoàn toàn qua hàng đợi FIFO an toàn luồng queue.Queue triệt tiêu race condition và bảo toàn thứ tự nhật ký thực thi [1], [2].

## 3. Kiểm chứng Quy tắc Cập nhật Đồng hồ & Toán tử Song song (||)

Bảng dưới đây đối chiếu trực tiếp các công thức lý thuyết cài đặt trong simulator.py với bộ kịch bản kiểm chuẩn nạp từ sample_events.json [2]:

| Mốc % / Ca kiểm chứng | Biểu thức & Dữ liệu đầu vào | Kết quả xác minh thực nghiệm |
| --- | --- | --- |
| Lamport RECV (25%) | LC[j] := max(LC[j], t_msg) + 1 | P2 nhận tin LC=4 khi LC=1 → cập nhật chính xác LC=5 |
| Vector Merge (35%) | VC[k] := max(VC[k], Vm[k]); VC[j] += 1 | Gộp [0,0,1] với [2,2,0] → [2,2,1] → tăng j → [2,2,2] |
| Phát hiện xung đột (20%) | P2 cục bộ [0,0,1] nhận tin P1 [2,2,0] | Ghi log CONFLICT: [0,0,1] || [2,2,0] trước khi gộp |
| Đẳng cấu Vector (20%) | a=[2,1,3], b=[3,1,4], c=[2,2,2] | vc_happens_before(a, b)=True; vc_concurrent(a, c)=True |
| Đa luồng & Log (20%) | 3 luồng LogicalClockWorker + queue.Queue | 37 sự kiện, 9 CONFLICT, 0 race condition, log rõ ràng |

- **Liên hệ thực tế: **Cơ chế phát hiện xung đột song song bằng Vector Clock là nền tảng trực tiếp của Version Vectors trong Amazon Dynamo/Riak và các cấu trúc dữ liệu không xung đột CRDT [1], [4].

## 4. Kiến trúc triển khai & Sơ đồ giao thức

Trong dự án độc lập Lab 03, simulator.py triển khai LogicalClockWorker kế thừa threading.Thread với cặp hàng đợi queue.Queue an toàn luồng; main.py nạp kịch bản từ sample_events.json để chạy Phần A (kịch bản kiểm chuẩn) và Phần B (mô phỏng 3 luồng song song). Hình 3.2 minh họa biểu đồ không–thời gian của chuỗi sự kiện kiểm chuẩn:

![Hình 3.2: Biểu đồ không–thời gian Lab 03 và điểm phát hiện xung đột [0,0,1] || [2,2,0].](figures/fig1_arch.png)
*Hình 3.2: Biểu đồ không–thời gian Lab 03 và điểm phát hiện xung đột [0,0,1] || [2,2,0].*

## 5. Kết quả thực nghiệm, Số liệu & Biểu đồ đánh giá

Khi thực thi Phần B với 3 luồng chạy song song thật (8 bước/luồng, seed = 42), bảng dưới đây ghi nhận giá trị thanh ghi cuối cùng và tổng hợp sự kiện của từng tiến trình:

| Tiến trình | Lamport cuối | Vector cuối | Kết quả tổng hợp Phần B (37 sự kiện) |
| --- | --- | --- | --- |
| P0 | 10 | [9, 7, 1] | 8 LOCAL, 10 SEND, 10 RECV và 9 CONFLICT (||) |
| P1 | 11 | [7, 10, 8] | 0 race condition; đồng bộ sạch qua queue.Queue |
| P2 | 11 | [6, 8, 9] | Phát hiện chính xác [0,0,1] || [2,2,0] & [2,1,3] || [2,2,2] |

Biểu đồ thống kê trong Hình 3.3 trực quan hóa phân bố 37 sự kiện ghi nhận được trong Phần B (gồm 9 xung đột song song) cùng giá trị thanh ghi cuối của ba tiến trình:

![Hình 3.3: Thống kê 37 sự kiện mô phỏng đa luồng (9 xung đột song song) và thanh ghi đồng hồ cuối.](figures/fig2_metrics.png)
*Hình 3.3: Thống kê 37 sự kiện mô phỏng đa luồng (9 xung đột song song) và thanh ghi đồng hồ cuối.*

Nhật ký Terminal trích từ sample_output.txt trình bày chuỗi sự kiện kiểm chuẩn Phần A, kết quả tổng hợp Phần B, xác minh toán tử nhân quả và 3/3 kiểm thử đơn vị PASS:

```text
[PART A] Canonical Event Trace (Loaded from sample_events.json)
  [P0] LOCAL EVENT   | Lamport: 1 | Vector: [1, 0, 0]
  [P0] SEND MSG to P1| Lamport: 2 | Vector: [2, 0, 0]
  [P1] RECV MSG fr P0| Lamport: 3 | Vector: [2, 1, 0]
  [P2] LOCAL EVENT   | Lamport: 1 | Vector: [0, 0, 1]
  [P1] SEND MSG to P2| Lamport: 4 | Vector: [2, 2, 0]
  [P2] RECV MSG fr P1| Lamport: 5 | Vector: [2, 2, 2]
  [P2] CONFLICT DETECTED with P1! Vector [0,0,1] || [2,2,0]
[PART B] Total Logged Events: 37 | Concurrency Conflicts Detected (||): 9
  Final: P0(LC=10, VC=[9,7,1]) | P1(LC=11, VC=[7,10,8]) | P2(LC=11, VC=[6,8,9])
[CHECK] VC(a)->VC(b)? True | VC(a)||VC(c)? True
[UNITTEST] test_lab03.py: Ran 3 tests in 0.314s -> OK
```

## 6. Bảng đối chiếu các tiêu chí của bài tập

Bảng dưới đây đối chiếu 1–1 cả cơ sở lý thuyết và báo cáo thực nghiệm theo từng mốc yêu cầu của bài tập Chương 03 [2]:

| Mốc % & Tiêu chí bài tập | Cơ sở lý thuyết trình bày | Báo cáo thực nghiệm & Bằng chứng | Đánh giá |
|---|---|---|---|
| 25% — Lamport Clock Update Mechanics | Quy tắc tăng LC + 1 & max(LC, t) + 1 cho local/send/recv (Mục 2, Hình 3.1) [1], [3] | Phần A tăng chuẩn 1→5; Phần B đạt cuối P0=10, P1=11, P2=11 (Mục 5) | Đạt |
| 35% — Vector Clock Merge Logic | Gộp cực đại từng chiều trên mảng 3 phần tử & đẳng cấu nhân quả (Mục 2–3) [1], [4] | Gộp [0,0,1] & [2,2,0] → [2,2,2]; Phần B ra [9,7,1], [7,10,8], [6,8,9] (Hình 3.3) | Đạt |
| 20% — Concurrency Conflict Detection (||) | Điều kiện không so sánh được giữa hai Vector trước bước gộp (Mục 2–3) [4] | Phát hiện đúng [0,0,1]||[2,2,0], [2,1,3]||[2,2,2] và 9 CONFLICT trong Phần B | Đạt |
| 20% — Code Quality & Logging Transparency | Truyền tin không chia sẻ bộ nhớ qua queue.Queue chống race condition (Mục 2) [1] | 3 luồng đồng bộ sạch, 37 dòng log minh bạch, sample_events.json & 3/3 unittest PASS | Đạt |

## 7. Tài liệu tham khảo
[1] Tanenbaum, A. S., & van Steen, M. (2007). Distributed Systems: Principles and Paradigms (2nd ed.). Prentice Hall. Ch. 6 (Sec. 6.2 Logical Clocks, pp. 244–252).
[2] Bài giảng của Thầy Lê Hà Thanh (2026). Môn học phần INT1405 – Hệ thống Phân tán, Lecture 03: Time, Physical Clocks, and Clock Synchronization (Lect03_time_and_synchronization.pdf). Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông – Phân viện TP. Hồ Chí Minh.
[3] Lamport, L. (1978). Time, Clocks, and the Ordering of Events. CACM, 21(7), 558–565.
[4] Mattern, F. (1989). Virtual Time and Global States. Parallel and Distributed Algorithms, 215–226.
