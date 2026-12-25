# BÁO CÁO TIẾN ĐỘ TUẦN 3

- **Đề tài 813** — AWS CDK in a Restricted-Permission Environment: synth and Deploy via CloudFormation
- **Môn học** — Cloud Computing, đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn** — Huỳnh Xuân Phụng

| Họ và tên | MSSV | Vai trò |
| --- | --- | --- |
| Lê Trung Đông | 24110201 | Trưởng nhóm, phụ trách rà hạ tầng, kiểm thử, giám sát và báo cáo tuần 3 |

**Tổng thời gian làm cá nhân trong tuần 3 là 8,5 giờ**, gồm 8 giờ cho công việc kỹ thuật và 0,5 giờ tổng hợp báo cáo. Số giờ từng dòng là ước tính phân bổ theo đầu việc.

## 1. Mã nguồn và minh chứng

- [Repository GitHub](https://github.com/trungdong9919-svg/aws-cdk-learner-lab) · [README tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-3#readme) · [Commit mã nguồn tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/078bd0b7f20978feff5640749d2ac38ac5c4eacb).
- [Sơ đồ kiến trúc](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/diagrams/architecture.md) · [Mẫu CloudFormation](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/078bd0b7f20978feff5640749d2ac38ac5c4eacb/iac/templates) · [Kiểm thử CDK](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/iac/stack.test.ts) · [Script kiểm chứng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/scripts/lab.py).
- [Nhật ký kiểm thử tại máy tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-3/evidence/week3/local-checks.txt).
- [Minh chứng AWS tuần 2](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2) gồm ảnh trạng thái stack, ảnh CloudWatch và nhật ký kiểm thử để đối chiếu.

## 2. Kết quả kiểm thử và kiểm chứng

| Nội dung kiểm tra | Kết quả |
| --- | --- |
| Mạng cho Lambda | Stack nền có hai subnet cô lập, không có NAT Gateway hay Internet Gateway. Lambda không có luật inbound và chỉ cho egress TCP 443. DynamoDB gateway endpoint gắn vào hai bảng định tuyến nhận từ stack nền. |
| LabRole và phân quyền API | Mẫu dùng LabRole có sẵn và không tạo IAM Role mới. Cả ba API dùng AWS_IAM. Chính sách endpoint chỉ cho GetItem và PutItem trên bảng Notes. Principal của endpoint là ký tự đại diện, nên quyền truy cập vẫn phụ thuộc quyền IAM của bên gọi. |
| CloudWatch Alarm | Kiểm thử xác nhận alarm theo metric Errors của đúng hàm Lambda, dùng Sum và ngưỡng từ 1 lỗi trong chu kỳ 5 phút. Dữ liệu thiếu không được tính là vi phạm ngưỡng. |
| Kiểm tra tại máy | TypeScript hợp lệ, 3/3 kiểm thử CDK và 7/7 kiểm thử Python đạt. CDK synth sinh được hai mẫu CloudFormation có nội dung khớp mẫu trong repo khi bỏ qua khác biệt xuống dòng. [Nhật ký kiểm thử](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-3/evidence/week3/local-checks.txt). |
| Kiểm chứng trên Learner Lab | Lệnh verify-week3 kiểm tra role của stack và Lambda, đọc cấu hình và trạng thái alarm, rồi chạy lại 17 ca API và đối chiếu 14 log dự kiến theo mã yêu cầu. Lượt AWS tuần 3 chưa được xác nhận. |

## 3. Tiến độ công việc trong tuần

| Công việc | Kết quả hoàn thành | Giờ ước tính | Minh chứng |
| --- | --- | ---: | --- |
| Rà VPC, subnet và bảng định tuyến. | Đối chiếu đường đi từ Lambda trong subnet cô lập tới DynamoDB qua gateway endpoint. | 2,0 | [Cấu hình CDK](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/iac/stack.ts) |
| Rà LabRole, security group và chính sách endpoint. | Kiểm tra role có sẵn, ba route AWS_IAM, egress HTTPS và giới hạn hai thao tác trên bảng Notes. | 2,0 | [Mã hạ tầng và kiểm thử](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/iac/stack.test.ts) |
| Bổ sung kiểm thử CloudWatch Alarm và chạy lại CDK synth. | Xác nhận metric, ngưỡng, chu kỳ và hàm được theo dõi. Sinh mẫu cho hai stack và chạy lại bộ kiểm thử cục bộ. | 2,0 | [Kiểm thử CDK](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/iac/stack.test.ts) · [Hai mẫu](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/078bd0b7f20978feff5640749d2ac38ac5c4eacb/iac/templates) |
| Bổ sung lệnh kiểm chứng AWS và quy trình tra lỗi. | Viết lệnh kiểm tra cấu hình alarm, role, API và log. Ghi các bước tra lỗi theo mã yêu cầu. | 2,0 | [Script kiểm chứng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/scripts/lab.py) · [Hướng dẫn](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/078bd0b7f20978feff5640749d2ac38ac5c4eacb/docs/deployment.md) |
| Tổng hợp báo cáo và liên kết minh chứng. | Đối chiếu nội dung với repo và ghi rõ trạng thái kiểm chứng trên AWS. | 0,5 | [Báo cáo tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commits/week-3/docs/week3-report.md) |

## 4. Vấn đề gặp phải và kế hoạch tuần 4

Phiên AWS Learner Lab chưa sẵn sàng để xác nhận kết quả tuần 3. Khi có phiên hợp lệ, chạy verify-week3 và lưu trạng thái alarm, mã phản hồi API và các dòng log tương ứng.

### Tra lỗi theo mã yêu cầu

1. Lấy X-Notes-Request-Id từ header phản hồi. Với 403 không có header này, kiểm tra hạn phiên, chữ ký SigV4 và quyền execute-api:Invoke trước.
2. Tìm mã trong CloudWatch Logs, log group /aws/lambda/cdk-lab-813-application-api. So đường dẫn, mã HTTP và thời điểm với yêu cầu đã gửi. Không dán nội dung ghi chú hay thông tin xác thực vào log.
3. Khi GET /health trả 200 nhưng ghi hoặc đọc lỗi, kiểm tra bảng Notes, bảng định tuyến, gateway endpoint và quyền truy cập bảng của LabRole.
4. HTTP 400 hoặc 404 do Lambda trả theo logic ứng dụng không tự tăng metric Lambda Errors. Khi kiểm tra alarm, xem metric và trạng thái alarm riêng. Script kiểm tra cấu hình và in trạng thái hiện tại.

Hoàn tất kiểm thử tổng thể và minh chứng trên AWS, rà chi phí và ghi lại tài nguyên cần giữ cho demo. Chốt báo cáo, quay demo và dọn tài nguyên theo thứ tự stack ứng dụng rồi stack nền.

## 5. Khai báo sử dụng AI

Em phụ trách chính việc thực hiện đề tài và chịu trách nhiệm về báo cáo. Em dùng OpenAI Codex (GPT-6) để hỗ trợ rà cấu hình, bổ sung mã kiểm thử và chỉnh báo cáo.
