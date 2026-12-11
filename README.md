# AWS CDK trong AWS Academy Learner Lab

Đề tài 813 môn Điện toán đám mây. Dự án triển khai API ghi chú trên AWS Learner Lab bằng hai mẫu CloudFormation được tổng hợp từ AWS CDK. CloudFormation dùng `LabRole` do lab cấp. Mã hạ tầng viết bằng TypeScript, phần xử lý ghi chú viết bằng Python.

## Đọc dự án

| Cần xem | Nơi xem |
| --- | --- |
| Luồng triển khai và luồng ghi, đọc ghi chú | [Sơ đồ kiến trúc](diagrams/architecture.md) |
| Quy trình từ chuẩn bị đến dọn tài nguyên | [Hướng dẫn triển khai và kiểm thử](docs/deployment.md) |
| Việc đã hoàn thành ở mốc tuần 1 | [Báo cáo tuần 1](docs/week1-report.md) |
| Trạng thái stack, mã phản hồi HTTP và thời điểm chạy | [Minh chứng tuần 1](evidence/week1/README.md) |

## Hai stack trên CloudFormation

| Stack | Phần việc |
| --- | --- |
| `cdk-lab-813-foundation` | Tạo VPC, hai subnet cô lập và bucket S3 riêng tư. Trả về các ID mạng cần cho stack ứng dụng. |
| `cdk-lab-813-application` | Dùng mạng của stack nền. Tạo HTTP API, Lambda, gateway endpoint, bảng DynamoDB và cấu hình ghi log trên CloudWatch. |

API Gateway yêu cầu chữ ký AWS IAM. Lambda ghi và đọc dữ liệu từ DynamoDB qua gateway endpoint. S3 thuộc stack nền và được dùng để lưu tệp của đồ án.

## Mã nguồn và mẫu triển khai

| Cần sửa hoặc kiểm tra | Tệp |
| --- | --- |
| Khai báo hai stack và cấu hình tài nguyên | [iac/app.ts](iac/app.ts), [iac/stack.ts](iac/stack.ts) |
| Quy tắc kiểm tra và lưu ghi chú | [app/handler.py](app/handler.py) |
| Triển khai, kiểm tra trạng thái và dọn tài nguyên | [scripts/lab.py](scripts/lab.py) |
| Kiểm thử cấu hình và xử lý dữ liệu | [iac/stack.test.ts](iac/stack.test.ts), [app/test_handler.py](app/test_handler.py) |

Mẫu đã lưu trong repo gồm [mẫu stack nền](iac/templates/CdkLabFoundation.template.json) và [mẫu stack ứng dụng](iac/templates/CdkLabApplication.template.json). Sau khi sửa mã CDK hoặc hàm Lambda, chạy `npm run synth` để tạo mẫu mới trong `cdk.out`.

## Chạy kiểm tra tại máy

Chạy từ thư mục gốc của repo với Node.js và Python. Quy trình gần nhất đã được kiểm tra bằng Node.js 24 và Python 3.12.

```sh
npm ci
npm run typecheck
npm test
python -m unittest discover -s app -v
npm run synth
```

Để triển khai lên Learner Lab, xem [các bước chuẩn bị phiên AWS, tạo stack và chạy kiểm thử](docs/deployment.md).

## Tiến độ theo tuần

| Tuần | Phạm vi |
| --- | --- |
| 1 | Thiết kế kiến trúc, dựng hạ tầng nền, gắn thẻ và tổng hợp mẫu. Đã ghi nhận kết quả của cả hai stack và một lượt kiểm thử API. |
| 2 | Kiểm tra từng chức năng ghi, đọc, ghi đè và xử lý đầu vào sai. |
| 3 | Rà luồng mạng, xác thực AWS IAM, log Lambda và cảnh báo CloudWatch. |
| 4 | Kiểm thử tổng thể, tổng kết chi phí, lưu minh chứng, chuẩn bị demo và dọn tài nguyên. |

ChatGPT hỗ trợ đọc yêu cầu, thiết kế, viết mã, kiểm thử, soạn tài liệu và triển khai. Nhật ký giờ của sinh viên dựa trên giờ làm thực tế do sinh viên xác nhận.
