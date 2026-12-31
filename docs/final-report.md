# TỔNG KẾT PHASE 1 · ĐỀ TÀI 813

**Sinh viên** Lê Trung Đông (24110201)

**Giảng viên hướng dẫn** Huỳnh Xuân Phụng

## 1. Bài toán và cách triển khai

Đề tài xây dựng API ghi chú với AWS CDK trong tài khoản Learner Lab. Quy trình bootstrap thông thường cần cấp thêm quyền để tạo tài nguyên hỗ trợ triển khai. Đề tài dùng `BootstraplessSynthesizer` để sinh hai mẫu JSON và giao việc tạo tài nguyên cho CloudFormation với `LabRole` được cấp sẵn. Mã Python của Lambda được đưa vào mẫu ứng dụng qua `Code.ZipFile`. Cách làm này phù hợp với hàm nhỏ và giảm phụ thuộc vào bước tải gói mã lên kho riêng.

## 2. Kiến trúc

| Thành phần | Vai trò |
| --- | --- |
| Stack nền | Tạo VPC, hai subnet cô lập, hai bảng định tuyến và bucket S3 riêng tư để lưu tệp dự án. |
| Stack ứng dụng | Nhận đầu ra mạng rồi tạo API Gateway, Lambda, DynamoDB, gateway endpoint và tài nguyên CloudWatch. |
| Luồng yêu cầu | Máy khách ký SigV4. API Gateway xác thực IAM rồi gọi Lambda. Lambda ghi và đọc ghi chú trong DynamoDB qua gateway endpoint. |
| Giám sát | Lambda ghi mã yêu cầu và mã HTTP vào CloudWatch Logs. Alarm theo dõi metric Errors ở chu kỳ 5 phút. |

[Sơ đồ và luồng xử lý](../diagrams/architecture.md) · [Mã CDK](../iac/stack.ts) · [Mẫu CloudFormation](../iac/templates)

## 3. Kết quả và phạm vi kiểm chứng

- Lượt kiểm tra tại máy tuần 4 đạt 3/3 ca CDK và 7/7 ca Python. Hai mẫu vừa synth khớp nội dung với bản lưu trong repo. [Nhật ký](../evidence/week4/local-checks.txt)
- Lượt kiểm chứng Learner Lab ngày 31/12 tại `us-east-1` xác nhận hai stack đang hoạt động với LabRole. Đạt 17/17 ca API và 14/14 log khớp theo mã yêu cầu. [Nhật ký AWS tuần 4](../evidence/week4/aws-verification.txt)
- Alarm ở trạng thái OK tại thời điểm đọc. Chưa có lượt thử lỗi Lambda để quan sát chuyển trạng thái. Hai stack được giữ cho buổi quay demo và chưa có minh chứng xóa.

## 4. Giới hạn, chi phí và dọn tài nguyên

Phiên AWS tạm hết hạn có thể làm yêu cầu ký SigV4 bị từ chối. Thứ tự triển khai là stack nền rồi stack ứng dụng, vì stack ứng dụng cần ID mạng. Khi dọn, thực hiện theo thứ tự ngược lại. Nếu bucket còn tệp, sao lưu dữ liệu cần giữ và làm trống bucket trước. Lưu ảnh trạng thái stack, kết quả kiểm thử và mức chi phí thực tế trước khi đóng lab.

Thiết kế tránh NAT Gateway, dùng DynamoDB theo yêu cầu và giới hạn log ở 7 ngày. Workbench hiển thị đã dùng 0,10 USD trên ngân sách 50 USD ở lần kiểm tra ngày 31/12. Số này tính cho cả tài khoản lab. Chi phí cuối đợt sẽ ghi sau khi dọn. Hướng phát triển sau Phase 1 là đóng gói construct có mặc định an toàn và thêm kiểm tra chính sách cho construct.

[Báo cáo tuần 4](week4-report.md) · [Hướng dẫn thao tác](deployment.md) · [Kịch bản demo](week4-demo.md)

## 5. Công cụ hỗ trợ

ChatGPT (OpenAI Codex, GPT-6) hỗ trợ rà và chỉnh phần kỹ thuật, kiểm tra tại máy, biên tập tài liệu và chuẩn bị kịch bản.
