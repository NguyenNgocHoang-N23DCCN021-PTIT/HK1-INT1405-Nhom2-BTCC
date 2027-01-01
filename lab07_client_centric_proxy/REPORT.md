# Lab 07: Client-Centric Session Proxy Simulator

- **Môn học**: INT1405 Hệ thống Phân tán
- **Bài giảng tham chiếu**: `Lecture 07: Consistency Models in Distributed Systems (Lect07_consistency_models.pdf — Bài giảng của Thầy Lê Hà Thanh)`
- **Phân nhóm**: `Group 1 — Attendance Labs`
- **Giao diện thực thi**: 100% Terminal — Python 3 (dự án độc lập).
- **Bản PDF chuẩn in ấn**: [REPORT_Lab07.pdf](REPORT_Lab07.pdf)

---

## 1. Mục tiêu & Yêu cầu bài thực hành
1. Triển khai tầng Client Session Proxy theo dõi và so sánh đúng cặp vector phiên V_write, V_read trên 3 bản sao TCP S1, S2, S3 (40%) [1], [2].
2. Cưỡng chế nghiêm ngặt Monotonic Reads và Read-Your-Writes khi Client di chuyển giữa các bản sao (30%) [1], [2], [3].
3. Tạm dừng lệnh đọc tại bản sao tụt hậu, kéo Write Set còn thiếu về đồng bộ bù và trình bày báo cáo thiết kế rõ ràng (20% + 10%) [1], [2].

## 2. Cơ sở lý thuyết

Hình 7.1 trình bày biểu đồ dòng thời gian khi Client di chuyển giữa các bản sao S1, S2, S3, cho thấy cách Session Proxy tạm dừng lệnh đọc tại bản sao cũ và kéo Write Set bổ sung để bảo toàn Read-Your-Writes và Monotonic Reads [1], [3]:

![Hình 7.1: Biểu đồ dòng thời gian cưỡng chế Read-Your-Writes và Monotonic Reads qua Session Proxy.](figures/fig0_theory.png)
*Hình 7.1: Biểu đồ dòng thời gian cưỡng chế Read-Your-Writes và Monotonic Reads qua Session Proxy.*

- **Lý thuyết theo dõi & Kiểm tra Vector phiên (40%): **Session Proxy duy trì cặp vector phiên V_write (mốc ghi mới nhất) và V_read (mốc đọc cao nhất) cho mỗi Client [1], [3]. Trước khi đọc tại S_k, Proxy kiểm điều kiện C(S_k) ≥ V_req theo từng chiều để phát hiện bản sao tụt hậu [3].
- **Lý thuyết Monotonic Reads & Read-Your-Writes (30%): **Read-Your-Writes (C(S_k) ≥ V_write) bảo đảm Client luôn thấy dữ liệu mình vừa ghi, còn Monotonic Reads (C(S_k) ≥ V_read) ngăn đọc ngược thời gian khi đổi bản sao (bổ sung cùng hai mô hình Monotonic Writes và Writes-Follow-Reads trong họ nhất quán hướng Client) [1], [3].
- **Lý thuyết kéo Write-Set & Phục hồi nhân quả (20%): **Khi phát hiện S_k cũ (ô đen trên Hình 7.1), Proxy tạm dừng đọc, gọi FETCH_WRITES kéo các bản ghi thiếu có mã uid duy nhất rồi gửi APPLY_WRITES áp dụng lũy đẳng theo thứ tự nhân quả để nâng C(S_k) đạt ngưỡng [1], [3].
- **Lý thuyết kiến trúc ứng dụng & Đánh đổi PACELC (10%): **Theo định lý PACELC [4], ngay cả khi không phân vùng, hệ thống vẫn đánh đổi Độ trễ lấy Nhất quán; mô hình Session Proxy này chính là nền tảng của Session Token trong Cosmos DB và Causal Sessions trong MongoDB [1], [4].

## 3. Kiểm chứng Vector Phiên & Giao thức Đồng bộ Bù Write Set

Bảng dưới đây trình bày chính xác điều kiện kiểm tra vector trong proxy_sim.py cho hai kịch bản phiên RYW / Monotonic Reads cùng phép kiểm chuẩn vector hai chiều nạp từ sample_session.json [2]:

| Kịch bản kiểm chứng | So sánh Vector Clock | Quyết định của Session Proxy |
| --- | --- | --- |
| Kịch bản 1 — Read-Your-Writes | S2 (0,0,0) < V_write (1,0,0) | Tạm dừng R1 → kéo W1 từ S1 → áp dụng S2=(1,0,0) → trả 'Alice' |
| Kịch bản 2 — Monotonic Reads | S3 (0,0,0) < V_read (1,1,0) | Tạm dừng R3 → kéo W1 từ S1 & S2 → S3=(1,1,0) → trả 'Alice_v2' |
| Kiểm chuẩn S1 tụt hậu | S1 (4,1) ≥ V_read (4,2) → False | Nhận diện S1 cũ (1 < 2) → Chặn đọc, yêu cầu kéo Write Set |
| Kiểm chuẩn S2 hợp lệ | S2 (5,3) ≥ V_read (4,2) → True | Nhận diện S2 mới (5≥4, 3≥2) → Phục vụ đọc trực tiếp |

- **Liên hệ thực tế: **Việc đặt cơ chế theo dõi phiên tại tầng Session Proxy giúp tách biệt logic nhất quán khỏi ứng dụng Client, đồng thời phục hồi minh bạch khi bộ cân bằng tải chuyển hướng sang máy chủ cũ.

## 4. Kiến trúc triển khai & Sơ đồ giao thức

Trong mã nguồn độc lập Lab 07, proxy_sim.py dựng 3 máy chủ TCP ReplicaStoreServer (S1, S2, S3) hỗ trợ 4 RPC (WRITE, GET_CLOCK, FETCH_WRITES, APPLY_WRITES) cùng ClientSessionProxy; main.py nạp kịch bản từ sample_session.json. Hình 7.2 minh họa kiến trúc Proxy và luồng kéo Write Set:

![Hình 7.2: Kiến trúc Client Session Proxy đồng bộ Write Set giữa ba bản sao S1, S2, S3 trong Lab 07.](figures/fig1_arch.png)
*Hình 7.2: Kiến trúc Client Session Proxy đồng bộ Write Set giữa ba bản sao S1, S2, S3 trong Lab 07.*

## 5. Kết quả thực nghiệm, Số liệu & Biểu đồ đánh giá

Bảng dưới đây ghi nhận sự tiến hóa của Vector Clock tại từng bản sao trước và sau khi Session Proxy đồng bộ bù trong các kịch bản thực nghiệm:

| Kịch bản | Bản sao đích | Clock trước đọc | Điều kiện cưỡng chế | Clock & giá trị trả về |
| --- | --- | --- | --- | --- |
| Read-Your-Writes | S2 | (0, 0, 0) — cũ | C(S2) ≥ V_write (1, 0, 0) | (1, 0, 0) → 'Alice' |
| Monotonic Reads | S3 | (0, 0, 0) — cũ | C(S3) ≥ V_read (1, 1, 0) | (1, 1, 0) → 'Alice_v2' |
| Kiểm chuẩn Vector | S1 vs. S2 | (4, 1) vs. (5, 3) | C(S_k) ≥ V_read (4, 2) | S1 STALE (False); S2 FRESH (True) |

Hình 7.3 trực quan hóa sự cập nhật của các thành phần Vector Clock tại bản sao cũ S2 và S3 trước và sau quá trình Proxy kéo bù Write Set:

![Hình 7.3: So sánh Vector Clock của bản sao cũ S2 và S3 trước và sau khi Session Proxy kéo bù dữ liệu.](figures/fig2_metrics.png)
*Hình 7.3: So sánh Vector Clock của bản sao cũ S2 và S3 trước và sau khi Session Proxy kéo bù dữ liệu.*

Nhật ký chạy thực tế trích từ sample_output.txt chứng minh Proxy ngăn chặn thành công cả đọc mất dữ liệu tự ghi lẫn đọc ngược thời gian, cùng 2/2 kiểm thử đơn vị PASS:

```text
[SCENARIO 1] Read-Your-Writes: Write W1 ('Alice') -> S1 | V_write=(1,0,0) | Route R1 -> S2 (0,0,0)
  [PROXY] Validation Failed! S2 (0,0,0) < V_write (1,0,0) -> FETCH_WRITES W1 from S1 -> APPLY to S2
  [S2] State Updated to (1,0,0) | Returns 'Alice' -> Read-Your-Writes Preserved!
[SCENARIO 2] Monotonic Reads: External write 'Alice_v2' on S2 -> R2 updates V_read=(1,1,0) -> Route R3 -> S3 (0,0,0)
  [PROXY] Validation Failed! S3 (0,0,0) < V_read (1,1,0) -> Fetch W1 from S1 & S2 -> S3=(1,1,0) -> Returns 'Alice_v2'
[SCENARIO 3] Vector Check (V_read=(4,2)): S1=(4,1) -> False (STALE) | S2=(5,3) -> True (FRESH)
[UNITTEST] test_lab07.py: Ran 2 tests in 0.043s -> OK
```

## 6. Bảng đối chiếu các tiêu chí của bài tập

Bảng dưới đây đối chiếu 1–1 cả cơ sở lý thuyết và báo cáo thực nghiệm theo từng mốc yêu cầu của bài tập Chương 07 [2]:

| Mốc % & Tiêu chí bài tập | Cơ sở lý thuyết trình bày | Báo cáo thực nghiệm & Bằng chứng | Đánh giá |
|---|---|---|---|
| 40% — Session Vector Tracking & Validation | Cặp vector V_read/V_write & phép so sánh thành phần C(S_k) ≥ V_req (Mục 2–3) [1], [3] | Hàm vec_gte() trong proxy_sim.py theo dõi chính xác (1,0,0), (1,1,0) & kiểm chuẩn (4,2) | Đạt |
| 30% — Monotonic Reads & RYW Enforcement | Định nghĩa 4 đảm bảo hướng Client (Mục 2, Hình 7.1) [1], [3] | Cưỡng chế thành công RYW khi chuyển S1→S2 ('Alice') & Monotonic Reads S2→S3 ('Alice_v2') | Đạt |
| 20% — Stale Replica Write-Set Recovery | Cơ chế tạm dừng đọc, kéo FETCH_WRITES & áp dụng nhân quả APPLY_WRITES (Mục 2) [3] | S2 tăng (0,0,0)→(1,0,0) & S3 tăng (0,0,0)→(1,1,0) trước khi trả kết quả (Hình 7.3) | Đạt |
| 10% — Code Documentation & Design Report | Đánh đổi PACELC và liên hệ Cosmos DB / MongoDB Causal Sessions (Mục 2) [4] | Mã nguồn chú thích rõ, sample_session.json, Hình 7.2 & 2/2 unittest PASS | Đạt |

## 7. Tài liệu tham khảo
[1] Tanenbaum, A. S., & van Steen, M. (2007). Distributed Systems: Principles and Paradigms (2nd ed.). Prentice Hall. Ch. 7 (Sec. 7.3 Client-Centric Consistency Models, pp. 289–295, 315–317).
[2] Bài giảng của Thầy Lê Hà Thanh (2026). Môn học phần INT1405 – Hệ thống Phân tán, Lecture 07: Consistency Models in Distributed Systems (Lect07_consistency_models.pdf). Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông – Phân viện TP. Hồ Chí Minh.
[3] Terry, D. B., et al. (1994). Session Guarantees for Weakly Consistent Replicated Data. PDIS '94, 140–149.
[4] Abadi, D. J. (2012). PACELC: Consistency Tradeoffs in Modern Distributed Databases. IEEE Computer, 45(2).
