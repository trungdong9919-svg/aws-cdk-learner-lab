# KỊCH BẢN DEMO · ĐỀ TÀI 813

Thời lượng dự kiến **7 phút 30 giây**, dưới giới hạn 10 phút. Chuẩn bị sẵn phiên Learner Lab, repo, terminal, CloudFormation và CloudWatch. Trước khi bấm quay, kiểm tra hai stack đã sẵn sàng và ẩn phần cấp khóa AWS. Có thể dùng ảnh hoặc nhật ký đã lưu nếu phiên lab gặp lỗi khi quay, đồng thời nói rõ đó là minh chứng từ lượt chạy trước.

## 0:00–0:40 · Giới thiệu

**Màn hình:** Mở README. Hiện tên, MSSV, đề tài.

**Lời nói:** “Em là Lê Trung Đông, mã sinh viên 24110201. Đề tài 813 của em là triển khai hạ tầng viết bằng AWS CDK trong môi trường giới hạn quyền. Em dùng một API ghi chú để minh họa toàn bộ quá trình từ sinh mẫu, triển khai đến kiểm tra kết quả trên AWS.”

## 0:40–1:45 · Kiến trúc và giới hạn quyền

**Màn hình:** Mở sơ đồ kiến trúc và chỉ lần lượt hai stack. Mở `iac/stack.ts`, tìm `BootstraplessSynthesizer` và `Code.ZipFile`.

**Lời nói:** “Stack nền tạo VPC, hai subnet cô lập, bảng định tuyến và bucket S3. Stack ứng dụng lấy đầu ra mạng để dựng API Gateway, Lambda và DynamoDB. Lambda truy cập DynamoDB qua gateway endpoint. Vì Learner Lab giới hạn quyền tạo IAM role, em dùng CDK để sinh mẫu JSON rồi dùng CloudFormation với LabRole có sẵn. Hàm Python nhỏ nên mã được đặt trực tiếp trong mẫu.”

## 1:45–2:45 · Sinh mẫu và kiểm thử

**Màn hình:** Chạy `npm run synth`, mở hai mẫu vừa sinh trong `cdk.out/`. Nếu muốn rút ngắn, mở nhật ký đã chạy trước.

**Lời nói:** “Từ cùng một mã nguồn CDK, lệnh synth sinh hai mẫu cho stack nền và stack ứng dụng. Kiểm thử CDK kiểm tra các tài nguyên và cấu hình như IAM, mạng và alarm. Kiểm thử Python kiểm tra hàm nhận dữ liệu hợp lệ, từ chối dữ liệu sai và đọc lại ghi chú. Lượt kiểm tra cuối tại máy đạt ba ca CDK và bảy ca Python.”

## 2:45–4:50 · Chứng minh chạy trên AWS

**Màn hình:** Trong CloudFormation, hiện khu vực, thời gian, hai stack và tab **Outputs** của stack ứng dụng. Chạy lệnh smoke từ thư mục gốc với phiên AWS đã nạp trước khi bấm quay.

```powershell
python scripts/lab.py smoke --account ACCOUNT_ID --owner OWNER_TAG --region us-east-1
```

**Lời nói:** “CloudFormation triển khai stack nền trước, rồi dùng ID subnet và bảng định tuyến để triển khai stack ứng dụng. Lệnh này lấy URL thật từ CloudFormation. Yêu cầu hợp lệ được ký bằng SigV4. Em ghi rồi đọc lại cùng một mã ghi chú. Hai ca lỗi kiểm tra việc từ chối dữ liệu sai và xử lý ghi chú chưa tồn tại. Ca thiếu chữ ký bị API Gateway từ chối.”

## 4:50–6:10 · Log và giới hạn của alarm

**Màn hình:** Mở CloudWatch Logs, vào log group `/aws/lambda/cdk-lab-813-application-api`. Dùng mã yêu cầu từ lần kiểm chứng hoặc chọn một dòng đúng đường dẫn và HTTP status. Mở Alarm và đi qua metric, ngưỡng, chu kỳ.

**Lời nói:** “Em dùng mã yêu cầu để tìm dòng log tương ứng. Yêu cầu 403 thiếu chữ ký bị chặn trước Lambda nên không có dòng log Lambda. Alarm theo dõi lỗi thực thi của Lambda. Mã 400 hoặc 404 do ứng dụng chủ động trả về không được tính là lỗi thực thi. Trong minh chứng trước, alarm ở trạng thái OK. Em chưa thực hiện ca gây lỗi để xác nhận alarm chuyển trạng thái.”

## 6:10–7:30 · Chi phí, dọn tài nguyên và kết luận

**Màn hình:** Mở báo cáo và thanh chi phí Learner Lab nếu có. Hiện kết quả `inventory` hoặc hướng dẫn dọn. Ghi số chi phí đúng theo màn hình và nói rõ số đó là của tài khoản hay riêng đề tài.

**Lời nói:** “Để giảm chi phí, thiết kế không dùng NAT Gateway, bảng DynamoDB tính theo yêu cầu và log chỉ giữ một tuần. Sau demo em lưu minh chứng và dọn stack ứng dụng trước, stack nền sau. Kết quả chính của đề tài là có thể dùng CDK tạo hạ tầng chạy được trong Learner Lab qua CloudFormation và LabRole.”

**Sau khi dừng quay:** Lưu video, chạy `inventory` để lưu danh sách tài nguyên, chuẩn bị bucket để dọn rồi thực hiện theo [hướng dẫn dọn](deployment.md#6-lưu-minh-chứng-và-dọn-tài-nguyên). Xác nhận hai stack đã biến mất và cập nhật ảnh chi phí cuối đợt khi hệ thống hiển thị.
