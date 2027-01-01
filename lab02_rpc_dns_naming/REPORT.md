# Lab 02: Communication & Naming Lab — RPC Stub & Hệ thống Vùng DNS

- **Môn học**: INT1405 Hệ thống Phân tán
- **Bài giảng tham chiếu**: `Lecture 02: Communication and Naming (Lect02_Distributed_Communication_and_Naming.pdf — Bài giảng của Thầy Lê Hà Thanh)`
- **Phân nhóm**: `Group 1 — Attendance Labs`
- **Giao diện thực thi**: 100% Terminal — Python 3 (dự án độc lập).
- **Bản PDF chuẩn in ấn**: [REPORT_Lab02.pdf](REPORT_Lab02.pdf)

---

## 1. Mục tiêu & Yêu cầu bài thực hành
1. Cấu hình đúng cặp RPC Client Stub – Server Stub đóng gói nhị phân Big-Endian và cây vùng DNS gồm các bản ghi A, NS, CNAME (40%) [1], [2].
2. Kiểm chứng nhật ký thực thi cho cả lời gọi RPC đầu–cuối lẫn hai cơ chế phân giải DNS Lặp (Iterative) và Đệ quy có bộ đệm (Recursive) (40%) [1], [2].
3. Tổng hợp ngắn gọn hành vi truyền thông và phân giải tên quan sát được từ thực nghiệm (20%) [1], [2].

## 2. Cơ sở lý thuyết

Hình 2.1 liên kết trực tiếp đường ống đóng gói khung nhị phân RPC Big-Endian (!IBI) với chuỗi ủy quyền vùng phân cấp DNS gồm các bản ghi NS, CNAME và A [1], [2]:

![Hình 2.1: Đường ống đóng gói khung RPC Big-Endian và chuỗi ủy quyền vùng DNS.](figures/fig0_theory.png)
*Hình 2.1: Đường ống đóng gói khung RPC Big-Endian và chuỗi ủy quyền vùng DNS.*

- **Lý thuyết RPC Stub & Cấu hình Vùng DNS (40%): **Client Stub và Server Stub tuần tự hóa tham số theo thứ tự byte mạng Big-Endian (Hình 2.1A) để tương thích giữa các kiến trúc máy khác nhau [1]. Trong DNS (Hình 2.1B), mỗi vùng độc lập dùng bản ghi NS để ủy quyền máy chủ tên, CNAME ánh xạ bí danh và A trỏ địa chỉ IPv4 [1], [3].
- **Lý thuyết Phân giải Lặp/Đệ quy & Gọi RPC đầu–cuối (40%): **Lời gọi RPC đầu–cuối truyền khung nhị phân qua TCP để gọi thủ tục từ xa như gọi hàm cục bộ [1]. Với DNS, phân giải Lặp chuyển tải truy vấn về Client để giảm tải cho Root, còn Đệ quy tận dụng bộ đệm TTL tại Local Resolver giúp các lần hỏi lặp hoàn tất trong 0 bước mạng [1], [2].
- **Lý thuyết Tổng hợp Hành vi Truyền thông & Định danh (20%): **Khung nhị phân RPC tối ưu kích thước truyền cho giao tiếp dịch vụ độ trễ thấp, còn cấu trúc vùng phân cấp kèm TTL giúp DNS mở rộng quy mô toàn cầu mà không tạo nút thắt tại máy chủ gốc [1], [3].

## 3. Đặc tả Khung Nhị phân RPC & Hệ thống Bản ghi Vùng DNS (dns_zones.json)

Bám sát yêu cầu cấu hình (40%) trong bài giảng Chương 02 [2], bảng dưới đây đặc tả cấu trúc khung dây RPC Big-Endian trong rpc_stub.py cùng 4 vùng DNS (., vn., ptithcm.edu.vn., cs.ptithcm.edu.vn.) trong dns_zones.json:

| Thành phần cấu hình | Định dạng khung / Bản ghi tài nguyên | Kết quả xác minh thực nghiệm |
| --- | --- | --- |
| RPC Header & ADD | 4B Độ dài + 1B Opcode + 4B ReqID (!IBI) + 2×int32 | Khung ADD(1405, 2027) dài đúng 17B Big-Endian → 3432 |
| RPC REGISTER / LOOKUP | 2B độ dài chuỗi + UTF-8 + IP + Port (!H) | Khung 37B/23B → đăng ký & tra cứu ('10.14.5.50', 9000) |
| DNS Zone '.' & 'vn.' | NS vn. → ns1.vnnic.vn; NS ptithcm.edu.vn. | Ủy quyền chính xác qua 3 tầng NS xuống cs.ptithcm |
| DNS Zone 'cs.ptithcm' | CNAME www → web01; A web01 → 10.14.5.21 (TTL 600s) | Truy đuổi CNAME ra A; Đệ quy lần 2 Cache HIT 0 bước |

- **Liên hệ thực tế: **Nguyên lý RPC Stub Big-Endian phát triển thành gRPC/Protocol Buffers trong kiến trúc microservices, còn cơ chế ủy quyền NS + Cache TTL vận hành toàn bộ hệ thống tên miền Internet toàn cầu [1], [3].

## 4. Kiến trúc triển khai & Sơ đồ giao thức

Trong mã nguồn độc lập Lab 02, rpc_stub.py cài đặt RPCServerStub và RPCClientStub qua TCP; dns_resolver.py đọc cây vùng từ dns_zones.json để thực thi cả hai phương thức resolve_iterative() và resolve_recursive(); main.py nạp bộ truy vấn từ sample_rpc_dns_queries.json. Hình 2.2 đối chiếu trực quan luồng phân giải DNS Lặp và Đệ quy có bộ đệm:

![Hình 2.2: Đối chiếu luồng phân giải DNS Lặp (Iterative) và Đệ quy có bộ đệm (Recursive + Cache).](figures/fig1_arch.png)
*Hình 2.2: Đối chiếu luồng phân giải DNS Lặp (Iterative) và Đệ quy có bộ đệm (Recursive + Cache).*

## 5. Kết quả thực nghiệm, Số liệu & Biểu đồ đánh giá

Bảng dưới đây tổng hợp đầy đủ các kết quả đo đạc thực nghiệm cho lời gọi RPC đầu–cuối và phân giải DNS Lặp/Đệ quy khi chạy Lab 02:

| Mô-đun kiểm chứng | Truy vấn / Lời gọi đầu vào | Kết quả đo thực tế | Trạng thái |
| --- | --- | --- | --- |
| RPC Stub ADD | add(1405, 2027) qua TCP | Khung Big-Endian 17B → trả về 3432 | Đạt |
| RPC REGISTER & LOOKUP | auth.ptithcm → 10.14.5.50:9000 | Khung 37B / 23B → tra cứu chính xác endpoint | Đạt |
| DNS Iterative Resolution | www.cs.ptithcm.edu.vn (NS+CNAME+A) | 5 bước (3 NS referrals + CNAME + A → 10.14.5.21) | Đạt |
| DNS Recursive + Cache | www.cs.ptithcm.edu.vn (lần 1 & 2) | Lần 1: 5 bước + Cache STORE; Lần 2: 0 bước (HIT) | Đạt |

Biểu đồ cột đôi trong Hình 2.3 trực quan hóa hiệu quả của bộ đệm DNS trong chế độ đệ quy (giảm từ 5 bước về 0 bước) cùng kích thước gọn nhẹ của khung nhị phân RPC Big-Endian:

![Hình 2.3: Số bước truy vấn DNS (Iterative vs. Recursive Cache HIT) và kích thước khung RPC Big-Endian.](figures/fig2_metrics.png)
*Hình 2.3: Số bước truy vấn DNS (Iterative vs. Recursive Cache HIT) và kích thước khung RPC Big-Endian.*

Nhật ký thực thi trích từ sample_output.txt xác nhận đầy đủ chuỗi hex Big-Endian RPC đầu–cuối, 5 bước phân giải DNS, Cache HIT 0 bước và 4/4 kiểm thử đơn vị PASS:

```text
[PART A] Binary RPC Client/Server Stub (Big-Endian over TCP)
  [RPC CLIENT STUB] Call #1 ADD(1405, 2027) | Big-Endian Wire (17B): 00 00 00 0D 01 00 00 00 01 00 00 05 7D 00 00 07 EB
  [RPC SERVER STUB] Unmarshaled ADD(req=1, a=1405, b=2027) -> 3432
  [RPC RESULT] register_service('auth.ptithcm') -> True | lookup_service -> ('10.14.5.50', 9000)
[PART B] Hierarchical DNS Zone Resolution (A, NS, CNAME)
  [ITERATIVE] Step 1(.) -> Step 2(vn.) -> Step 3(ptithcm.edu.vn.) -> Step 4(CNAME web01) -> Step 5(A 10.14.5.21)
  [RECURSIVE] 1st call: [CACHE STORE] 10.14.5.21 | 2nd call: [CACHE HIT] 10.14.5.21 (0 upstream hops!)
[UNITTEST] test_lab02.py: Ran 4 tests in 0.673s -> OK
```

## 6. Bảng đối chiếu các tiêu chí của bài tập

Bảng dưới đây đối chiếu 1–1 cả cơ sở lý thuyết và báo cáo thực nghiệm theo từng mốc yêu cầu của bài tập Chương 02 [2]:

| Mốc % & Tiêu chí bài tập | Cơ sở lý thuyết trình bày | Báo cáo thực nghiệm & Bằng chứng | Đánh giá |
|---|---|---|---|
| 40% — RPC Stub / DNS Zone Configuration | Lý thuyết Parameter Marshaling Big-Endian & cây vùng DNS A/NS/CNAME (Mục 2–3, Hình 2.1) [1] | rpc_stub.py (17B/37B/23B Big-Endian) & dns_zones.json 4 vùng đủ A, NS, CNAME | Đạt |
| 40% — Resolution & Query Trace Verification | Cơ chế gọi RPC đầu–cuối và phân giải Lặp vs. Đệ quy có Cache TTL (Mục 2, Hình 2.2) [1], [2] | Log đầy đủ 3 lời gọi RPC đầu–cuối, DNS Iterative 5 bước & Recursive Cache HIT 0 bước | Đạt |
| 20% — Short Lab Summary | Tổng hợp hiệu quả khung nhị phân RPC & khả năng mở rộng vùng DNS có Cache (Mục 2) [1], [3] | Bảng tổng hợp Mục 5, biểu đồ Hình 2.3 & 4/4 kiểm thử đơn vị PASS | Đạt |

## 7. Tài liệu tham khảo
[1] Tanenbaum, A. S., & van Steen, M. (2007). Distributed Systems: Principles and Paradigms (2nd ed.). Prentice Hall. Ch. 4 (Sec. 4.2 RPC, pp. 115–130) & Ch. 5 (Sec. 5.3 Structured Naming / DNS, pp. 199–215).
[2] Bài giảng của Thầy Lê Hà Thanh (2026). Môn học phần INT1405 – Hệ thống Phân tán, Lecture 02: Communication and Naming (Lect02_Distributed_Communication_and_Naming.pdf). Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông – Phân viện TP. Hồ Chí Minh.
[3] Mockapetris, P. (1987). Domain Names — Implementation and Specification (RFC 1035). IETF.
