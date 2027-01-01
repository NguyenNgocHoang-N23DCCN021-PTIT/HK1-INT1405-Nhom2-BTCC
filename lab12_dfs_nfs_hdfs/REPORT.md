# Lab 12: Distributed File System Simulator — NFS & HDFS

- **Môn học**: INT1405 Hệ thống Phân tán
- **Bài giảng tham chiếu**: `Lecture 12: Distributed File Systems (Lect12_distributed_file_systems.pdf — Bài giảng của Thầy Lê Hà Thanh)`
- **Phân nhóm**: `Group 1 — Attendance Labs`
- **Giao diện thực thi**: 100% Terminal — Python 3 (dự án độc lập).
- **Bản PDF chuẩn in ấn**: [REPORT_Lab12.pdf](REPORT_Lab12.pdf)

---

## 1. Mục tiêu & Yêu cầu bài thực hành
1. Cài đặt bảng tra cứu đường dẫn VFS sinh Opaque File Handle (0x...) cùng đầy đủ RPC NFS gồm LOOKUP, GETATTR, OPEN, READ và WRITE (30%) [1], [2], [3].
2. Triển khai bộ đệm Close-to-Open phía Client có hết hạn TTL theo mtime và tự động vô hiệu hóa cache khi tệp bị sửa đổi (30%) [1], [2], [3].
3. Cắt khối HDFS nhân bản 2x trên 3 DataNode, tự động khôi phục khi DataNode hỏng và trình bày kiến trúc socket sạch kèm báo cáo thiết kế (25% + 15%) [1], [2], [5].

## 2. Cơ sở lý thuyết

Hình 12.1 mô tả lưu đồ quyết định bộ đệm phía Client theo ngữ nghĩa NFS Close-to-Open và kiểm tra hết hạn TTL qua mtime, liên kết trực tiếp với sự kiện WRITE+CLOSE từ Client khác (còn kiến trúc phân mảnh HDFS 2x được minh họa tách biệt ở Hình 12.2) [1], [3], [5]:

![Hình 12.1: Lưu đồ quyết định bộ đệm NFS Close-to-Open và xác thực mtime TTL.](figures/fig0_theory.png)
*Hình 12.1: Lưu đồ quyết định bộ đệm NFS Close-to-Open và xác thực mtime TTL.*

- **Lý thuyết NFS File Handle & Tra cứu VFS (30%): **Tầng VFS ánh xạ đường dẫn thành Opaque File Handle (0x...) bất biến, giúp máy chủ NFS phục vụ không trạng thái các lời gọi LOOKUP, GETATTR, READ và WRITE [1], [3].
- **Lý thuyết Close-to-Open Caching & TTL mtime (30%): **Theo lưu đồ Hình 12.1, phép đọc trong hạn TTL trả ngay từ bộ đệm (0 RPC); khi hết TTL, Client gọi GETATTR đối chiếu mtime và tự vô hiệu hóa cache nếu có Client khác vừa WRITE+CLOSE [1], [3].
- **Lý thuyết phân mảnh HDFS & Tự phục hồi nhân bản 2x (25%): **HDFS tách Metadata Server khỏi các DataNode lưu khối vật lý nhân bản 2x; khi một DataNode hỏng, Master phát hiện khối suy giảm xuống 1x và tự sao chép sang nút sống để khôi phục đủ 2x [4], [5].
- **Lý thuyết kiến trúc Socket sạch & Tách đường điều khiển (15%): **Tách đường điều khiển Metadata khỏi kho lưu khối vật lý giúp hệ thống tệp phân tán mở rộng tuyến tính dung lượng và phục hồi độc lập khi hỏng phần cứng [1], [4], [5].

## 3. Bảng Tra cứu VFS, Ngữ nghĩa TTL & Bản đồ Phân bố Khối HDFS 2x

Bảng dưới đây ghi nhận chính xác trạng thái siêu dữ liệu VFS và bản đồ phân bố 6 khối tệp trước và sau sự cố DataNode_2 khi chạy với sample_files.json [2]:

| Đối tượng / Giai đoạn | Thông số VFS & Bản đồ khối HDFS | Kết quả xác minh thực nghiệm |
| --- | --- | --- |
| VFS Lookup '/docs/file.txt' (30%) | Opaque FileHandle = 0x01FE61; mtime đầu = 17000000 | CLIENT_1 Cache HIT trong hạn TTL 0.35s (0 RPC) |
| CLIENT_2 WRITE + CLOSE (30%) | mtime mới = 17000050; Chunks mới = [104, 105, 106] | CLIENT_1 hết TTL thấy mtime lệch → Invalidate cache |
| Bản đồ khối trước sự cố (25%) | 101:[DN1,DN2], 102:[DN2,DN3], 104:[DN1,DN2], 105:[DN2,DN3] | Đủ hệ số nhân bản 2x trên 3 thư mục DataNode thật |
| Sau sập DataNode_2 (25%) | Tái nhân bản khối 101, 102, 104, 105 sang DN1 & DN3 | Khôi phục đủ 2x; CLIENT_3 đọc toàn vẹn 100% nội dung |

- **Liên hệ thực tế: **Kiến trúc tách đường điều khiển Metadata khỏi luồng lưu trữ khối nhân bản của GFS/HDFS [4], [5] tiếp tục được áp dụng rộng rãi trong Amazon S3, Ceph và các hồ dữ liệu quy mô lớn.

## 4. Kiến trúc triển khai & Sơ đồ giao thức

Dự án độc lập Lab 12 gồm dfs_sim.py (DFSMetadataServer quản lý VFS, cắt khối 32 B ra datanodes/DataNode_1..3 và fail_datanode_and_recover() cùng NFSClient), sample_files.json và main.py. Hình 12.2 minh họa kiến trúc 3 Client, VFS/HDFS Master và cơ chế tự phục hồi 2x:

![Hình 12.2: Kiến trúc Lab 12 gồm 3 Client, VFS/HDFS Master và cơ chế tự phục hồi 2x khi DataNode_2 sập.](figures/fig1_arch.png)
*Hình 12.2: Kiến trúc Lab 12 gồm 3 Client, VFS/HDFS Master và cơ chế tự phục hồi 2x khi DataNode_2 sập.*

## 5. Kết quả thực nghiệm, Số liệu & Biểu đồ đánh giá

Bảng dưới đây tổng hợp đầy đủ 3 giai đoạn kiểm chứng từ Lookup, Close-to-Open TTL cho đến tự phục hồi mất DataNode_2 trên Terminal:

| Giai đoạn thực nghiệm | Thao tác / Sự cố | Siêu dữ liệu & khối chịu ảnh hưởng | Kết quả xác minh |
| --- | --- | --- | --- |
| Bước 1: Lookup & Cache Hit | CLIENT_1 LOOKUP → OPEN → READ | FH 0x01FE61, mtime 17000000 | Cache HIT trong hạn TTL 0.35s (0 RPC) |
| Bước 2: Write & TTL | CLIENT_2 WRITE+CLOSE → CLIENT_1 READ | mtime 17000050, Chunks 104–106 | mtime lệch → Invalidate cache, đọc mới |
| Bước 3: Phục hồi DataNode_2 | fail_datanode_and_recover('DataNode_2') | Tái nhân bản khối 101, 102, 104, 105 | Khôi phục đủ 2x; CLIENT_3 đọc toàn vẹn |

Biểu đồ kép trong Hình 12.3 trực quan hóa sự phân bố lại các khối HDFS trên 3 DataNode sau sự cố DataNode_2 cùng chi phí RPC khi Cache HIT, hết TTL và tái nhân bản 4 khối:

![Hình 12.3: Phân bố khối HDFS trên DataNode_1..3 và chi phí xác thực TTL / tái nhân bản 2x.](figures/fig2_metrics.png)
*Hình 12.3: Phân bố khối HDFS trên DataNode_1..3 và chi phí xác thực TTL / tái nhân bản 2x.*

Nhật ký Terminal trích từ sample_output.txt xác nhận FileHandle 0x01FE61, bước vô hiệu hóa TTL, tái nhân bản 4 khối suy giảm về đủ 2x và 2/2 kiểm thử đơn vị PASS:

```text
[STEP 1] [CLIENT_1] LOOKUP '/docs/file.txt' -> FH 0x01FE61 | OPEN mtime=17000000 | READ -> Cache HIT (TTL 0.35s)
[STEP 2] [CLIENT_2] WRITE+CLOSE 0x01FE61 -> mtime=17000050, HDFS Chunks=[104, 105, 106]
  [CLIENT_1] READ -> TTL expired -> mtime (17000050 != 17000000) -> Cache Invalidated! Fresh content fetched OK.
[STEP 3] [HDFS_MASTER] DataNode_2 failed! Re-replicating Chunks 101, 102, 104, 105 -> DN1/DN3 (2x restored)
  [CLIENT_3] OPEN 0x01FE61 -> Read Intact File After DataNode_2 Crash -> Verified 100%!
[UNITTEST] test_lab12.py: Ran 2 tests in 0.304s -> OK
```

## 6. Bảng đối chiếu các tiêu chí của bài tập

Bảng dưới đây đối chiếu 1–1 cả cơ sở lý thuyết và báo cáo thực nghiệm theo từng mốc yêu cầu của bài tập Chương 12 [2]:

| Mốc % & Tiêu chí bài tập | Cơ sở lý thuyết trình bày | Báo cáo thực nghiệm & Bằng chứng | Đánh giá |
|---|---|---|---|
| 30% — NFS File Handle & VFS Lookup | Tầng VFS & Opaque File Handle không trạng thái cho RPC NFS (Mục 2, Hình 12.1) [1], [3] | LOOKUP '/docs/file.txt' → FH 0x01FE61 & đủ RPC OPEN, GETATTR, READ, WRITE | Đạt |
| 30% — Close-to-Open Caching & TTL | Ngữ nghĩa Close-to-Open và kiểm tra hết hạn TTL qua mtime (Mục 2) [1], [3] | CLIENT_1 Cache HIT trong 0.35s (0 RPC); sau CLIENT_2 ghi (mtime 17000050) → Invalidate | Đạt |
| 25% — HDFS Chunk Slicing & 2x Recovery | Tách Metadata/DataNode, cắt khối & tái nhân bản khối suy giảm (Mục 2) [4], [5] | Cắt khối 32B nhân bản 2x ra datanodes/; sập DataNode_2 tự tái nhân bản 4 khối & CLIENT_3 đọc OK | Đạt |
| 15% — Code Quality, Docs & Design Report | Tách đường điều khiển Metadata khỏi lưu trữ khối giúp dễ mở rộng (Mục 2) [1], [4] | Kiến trúc TCP sạch, sample_files.json, Hình 12.2–12.3 & 2/2 unittest PASS | Đạt |

## 7. Tài liệu tham khảo
[1] Tanenbaum, A. S., & van Steen, M. (2007). Distributed Systems: Principles and Paradigms (2nd ed.). Prentice Hall. Ch. 11 (Distributed File Systems, pp. 495–525).
[2] Bài giảng của Thầy Lê Hà Thanh (2026). Môn học phần INT1405 – Hệ thống Phân tán, Lecture 12: Distributed File Systems (Lect12_distributed_file_systems.pdf). Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông – Phân viện TP. Hồ Chí Minh.
[3] Sandberg, R., et al. (1985). Sun Network Filesystem. USENIX Summer Conf., 119–130.
[4] Ghemawat, S., Gobioff, H., & Leung, S. T. (2003). Google File System. ACM SOSP '03, 29–43.
[5] Shvachko, K., et al. (2010). Hadoop Distributed File System. IEEE MSST '10, 1–10.
