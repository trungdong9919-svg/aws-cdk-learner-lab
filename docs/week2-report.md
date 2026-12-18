# BÁO CÁO TIẾN ĐỘ TUẦN 2

- **Đề tài 813** — AWS CDK in a Restricted-Permission Environment: synth and Deploy via CloudFormation
- **Môn học** — Cloud Computing, đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn** — Huỳnh Xuân Phụng

| Họ và tên | MSSV | Vai trò |
| --- | --- | --- |
| Lê Trung Đông | 24110201 | Trưởng nhóm, phụ trách ứng dụng ghi chú, kiểm thử API, minh chứng và báo cáo tuần 2 |

**Tổng thời gian thực hiện trong tuần 2 là 13 giờ**, gồm 8 giờ cho công việc tuần 2 và 5 giờ làm bù cho tuần 1. Tuần 1 đã ghi nhận 3 giờ.

## 1. Mã nguồn và minh chứng

- [Repository GitHub](https://github.com/trungdong9919-svg/aws-cdk-learner-lab) · [README tuần 2](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-2#readme).
- [Commit mã nguồn tuần 2 `b15d891`](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/b15d891713a790b0f3621144543b90e222336ca7).
- [Mã Lambda](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/app/handler.py) · [Script triển khai và kiểm thử](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/scripts/lab.py) · [Mẫu CloudFormation](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/iac/templates/CdkLabApplication.template.json) · [Sơ đồ kiến trúc](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/diagrams/architecture.md).
- [Minh chứng tuần 2](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-2/evidence/week2) gồm ảnh CloudFormation, ảnh CloudWatch và nhật ký kiểm thử.

## 2. Kết quả triển khai và kiểm thử

Ngày 18/12, stack nền `cdk-lab-813-foundation` tiếp tục cung cấp VPC và các subnet cho Lambda. Lúc 07:03 (UTC+7), CloudFormation cập nhật thành công stack `cdk-lab-813-application` bằng `LabRole`. API và bảng DynamoDB từ tuần 1 tiếp tục được sử dụng. [Ảnh trạng thái stack](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/cloudformation-update.png)

Trên Learner Lab tại `us-east-1`, bộ kiểm thử gửi **17 yêu cầu** đến API ghi chú. Kết quả được chia theo hành vi cần kiểm tra.

| Nội dung kiểm tra | Số ca | Kết quả trên AWS |
| --- | ---: | --- |
| Kiểm tra dịch vụ và đọc ghi chú chưa tồn tại | 2 | `GET /health` có chữ ký trả `200`. Đọc một mã ghi chú chưa được tạo trả `404`. |
| Ghi, đọc và cập nhật DynamoDB | 4 | Ghi mới, đọc lại, ghi đè rồi đọc lần nữa đều trả `200`. Lần đọc cuối trả đúng nội dung tiếng Việt vừa cập nhật. |
| Kiểm tra dữ liệu đầu vào | 7 | Thiếu tiêu đề, tiêu đề toàn khoảng trắng, JSON sai cú pháp, trường dữ liệu sai kiểu, tiêu đề quá dài, nội dung quá dài và mã ghi chú sai định dạng đều trả `400`. |
| Kiểm tra dữ liệu sau lần ghi lỗi | 1 | Đọc lại cùng mã ghi chú trả `200`. Giá trị trong bảng vẫn khớp với lần cập nhật hợp lệ gần nhất. |
| Xác thực IAM trên API Gateway | 3 | Gọi `GET /health`, `GET /notes/{id}` và `PUT /notes/{id}` khi thiếu chữ ký đều nhận `403` tại API Gateway. |

Có **14 yêu cầu đến Lambda**. Mỗi phản hồi mang mã `X-Notes-Request-Id` để đối chiếu với CloudWatch. Ví dụ, lần gửi JSON sai trả `400` và xuất hiện trong log của `PUT /notes/{id}` với mã `4ad1489a-a627-44f2-aeee-6e5e66868c4d`. Ba yêu cầu thiếu chữ ký bị chặn trước khi gọi Lambda. [Nhật ký 17 ca kiểm thử](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/aws-verification.txt) · [Ảnh log Lambda](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/lambda-logs.png)

## 3. Tiến độ công việc trong tuần

Tổng thời gian đã thực hiện là **13 giờ**. Số giờ từng dòng là ước tính phân bổ theo đầu việc.

### 3.1. Phần làm bù cho tuần 1 — 5 giờ

| Công việc | Kết quả hoàn thành | Giờ ước tính | Minh chứng |
| --- | --- | ---: | --- |
| Bổ sung ghi chú về cách triển khai CDK khi Learner Lab hạn chế quyền IAM. | Mô tả cách sinh mẫu CloudFormation, đóng gói mã Lambda trong mẫu và dùng `LabRole` để triển khai. | 1,5 | [Ghi chú thiết kế](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/196d71de84453591f3ab5d488950f63b6694b613/docs/week1-design-notes.md) |
| Đối chiếu sơ đồ hai stack với cấu hình đã triển khai. | Ghi rõ ba đầu ra mạng `VpcId`, `SubnetIds`, `RouteTableIds` và đường Lambda truy cập DynamoDB qua gateway endpoint. | 2,0 | [Sơ đồ](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/196d71de84453591f3ab5d488950f63b6694b613/diagrams/architecture.md) · [Đầu ra hai stack](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/196d71de84453591f3ab5d488950f63b6694b613/evidence/week1/stack-check.txt) |
| Bổ sung minh chứng cho từng kết quả đã nêu ở báo cáo tuần 1. | Gắn kết quả 2/2 bài kiểm thử CDK, 4/4 bài kiểm thử Python và trạng thái stack vào báo cáo để tiện kiểm tra lại. | 1,5 | [Kết quả kiểm thử tuần 1](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/196d71de84453591f3ab5d488950f63b6694b613/evidence/week1/local-checks.txt) · [Commit bổ sung](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/196d71de84453591f3ab5d488950f63b6694b613) |

### 3.2. Công việc của tuần 2 — 8 giờ

| Công việc | Kết quả hoàn thành | Giờ ước tính | Minh chứng |
| --- | --- | ---: | --- |
| Bổ sung mã yêu cầu vào phản hồi của Lambda để tra cứu từng lần gọi. | Phản hồi có `X-Notes-Request-Id`. Dòng log ghi mã yêu cầu, đường dẫn và mã HTTP, tránh ghi nội dung ghi chú. | 1,5 | [Mã xử lý Lambda](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/b15d891713a790b0f3621144543b90e222336ca7/app/handler.py) |
| Kiểm thử Lambda tại máy với dữ liệu sai và trường hợp cập nhật ghi chú. | 7/7 bài kiểm thử Python đạt, bao gồm từ chối dữ liệu sai trước khi ghi bảng và đọc lại đúng giá trị sau khi ghi đè. | 1,0 | [Các ca kiểm thử Python](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/b15d891713a790b0f3621144543b90e222336ca7/app/test_handler.py) · [Kết quả chạy](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/local-checks.txt) |
| Kiểm tra cấu hình CDK và sinh mẫu CloudFormation. | TypeScript hợp lệ, 2/2 bài kiểm thử CDK đạt. Mẫu ứng dụng có đủ ba đường dẫn dùng `AWS_IAM`. | 1,0 | [Kiểm thử hạ tầng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/b15d891713a790b0f3621144543b90e222336ca7/iac/stack.test.ts) · [Mẫu ứng dụng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/b15d891713a790b0f3621144543b90e222336ca7/iac/templates/CdkLabApplication.template.json) |
| Cập nhật stack ứng dụng và kiểm tra thao tác ghi, đọc trên bảng đang dùng. | Stack đạt `UPDATE_COMPLETE`. API ghi mới, đọc và ghi đè được một ghi chú trên Learner Lab. | 1,5 | [Ảnh CloudFormation](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/cloudformation-update.png) · [Nhật ký ghi và đọc](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/aws-verification.txt#L8-L13) |
| Chạy các ca đầu vào sai và kiểm tra chữ ký IAM trên cả ba đường dẫn. | Bảy ca dữ liệu sai trả `400`. Ba yêu cầu thiếu chữ ký trả `403`. Ghi chú cũ vẫn đọc được sau khi API từ chối cập nhật. | 1,5 | [Kịch bản kiểm thử](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/b15d891713a790b0f3621144543b90e222336ca7/scripts/lab.py) · [Phản hồi của API](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/aws-verification.txt#L14-L24) |
| Đối chiếu các phản hồi với CloudWatch, lưu ảnh và nhật ký vào GitHub. | Tìm đủ 14/14 mã yêu cầu Lambda, khớp cả đường dẫn và mã HTTP. Báo cáo có liên kết tới ảnh, log và commit. | 1,5 | [Ảnh CloudWatch](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/lambda-logs.png) · [Các dòng log đối chiếu](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2/aws-verification.txt#L25-L40) |

## 4. Vấn đề gặp phải và kế hoạch tuần 3

Python từ MSYS2 trên máy gặp lỗi xác minh chứng chỉ TLS khi gọi endpoint API. Chuyển sang Python bản Windows để chạy lại với xác minh chứng chỉ bật. Stack ứng dụng đã ở `UPDATE_COMPLETE` trước khi chạy lại, nên chỉ cần chạy kiểm thử.

Tuần 3 sẽ rà cấu hình mạng, phân quyền `LabRole` và chính sách gateway endpoint. Tiếp tục kiểm tra CloudWatch Alarm cho lỗi Lambda, ghi quy trình chẩn đoán lỗi theo mã yêu cầu và rà chi phí cũng như tài nguyên cần giữ cho buổi demo.
