# Báo cáo tiến độ tuần 1

| Thông tin | Nội dung |
| --- | --- |
| Đề tài | 813 - AWS CDK in a Restricted-Permission Environment: synth and Deploy via CloudFormation |
| Môn học | Điện toán đám mây |
| Giảng viên hướng dẫn | Huỳnh Xuân Phụng |
| Kỳ báo cáo | 03/12–12/12/2026 |
| Phân công | Trưởng nhóm phụ trách kiến trúc, hạ tầng CDK, triển khai và kiểm thử |

## 1. GitHub và mã nguồn

- Repo công khai. [Mở repository](https://github.com/trungdong9919-svg/aws-cdk-learner-lab)
- Commit `dc77dc1` ngày 11/12/2026 lúc 09:03:40 (UTC+7) chứa mã đã dùng trong lượt triển khai tuần 1. [Xem commit](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/dc77dc1b59dec3f598047dc8a900987fb7d419f0)

| Thư mục | Nội dung chính |
| --- | --- |
| [`iac/`](../iac/) | Mã CDK TypeScript, kiểm thử CDK và hai mẫu CloudFormation trong `iac/templates/`. |
| [`app/`](../app/) | Hàm Lambda xử lý ghi chú và kiểm thử Python. |
| [`scripts/`](../scripts/) | Script tổng hợp quy trình triển khai hai stack, xem trạng thái, kiểm thử API và dọn tài nguyên. |
| [`diagrams/`](../diagrams/) và [`docs/`](../docs/) | Sơ đồ hệ thống, hướng dẫn triển khai và báo cáo tiến độ. |
| [`evidence/week1/`](../evidence/week1/) | Ảnh CloudFormation và nhật ký kiểm thử API. |

## 2. Kiến trúc và phần việc đã làm

**Stack nền.** Cấu hình một VPC, hai subnet cô lập ở hai vùng sẵn sàng, bảng định tuyến và bucket S3 riêng tư. Bucket chặn truy cập công khai, yêu cầu kết nối mã hóa và dùng SSE-S3. Gắn thẻ `Project` và `Owner` cho các tài nguyên hỗ trợ. [Mẫu stack nền](../iac/templates/CdkLabFoundation.template.json)

**Stack ứng dụng.** API Gateway xác thực yêu cầu bằng AWS IAM rồi gọi Lambda. Lambda chạy trong subnet cô lập, ghi và đọc ghi chú trong DynamoDB qua gateway endpoint. CloudWatch lưu log Lambda để theo dõi lỗi. [Sơ đồ kiến trúc](../diagrams/architecture.md) · [Mẫu stack ứng dụng](../iac/templates/CdkLabApplication.template.json)

**Triển khai trong Learner Lab.** CDK dùng `BootstraplessSynthesizer` để tạo hai mẫu JSON. CloudFormation dùng `LabRole` có sẵn. Triển khai stack nền trước, lấy `VpcId`, `SubnetIds` và `RouteTableIds`, rồi truyền các giá trị này sang stack ứng dụng. [Mã CDK](../iac/stack.ts) · [Hướng dẫn triển khai](deployment.md)

## 3. Tiến độ, kiểm thử và minh chứng

| Mốc ghi nhận (UTC+7) | Công việc | Kết quả | Minh chứng |
| --- | --- | --- | --- |
| 11/12, 08:57:56 và 09:01:23 | Tạo stack nền tại `us-east-1`, kiểm tra `LabRole` và lấy kết quả đầu ra. | `CREATE_COMPLETE`. Đã ghi nhận VPC, subnet, bảng định tuyến và bucket S3. | [Ảnh CloudFormation](../evidence/week1/cloudformation-stacks.png) |
| 11/12, 09:01:39 | Tạo stack ứng dụng với thông số mạng của stack nền. | `CREATE_COMPLETE`. Stack trả về `ApiUrl` và `TableName`. | [Minh chứng triển khai](../evidence/week1/README.md) |
| 11/12, 09:03:40 | Lưu mã CDK, mã ứng dụng, bộ kiểm thử và mẫu CloudFormation vào Git. | Commit `dc77dc1` nằm trong kỳ báo cáo. | [Mã tại commit tuần 1](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/dc77dc1b59dec3f598047dc8a900987fb7d419f0) |
| 11/12 | Kiểm tra kiểu TypeScript, chạy bộ kiểm thử CDK và Python, tổng hợp mẫu. | 2/2 kiểm thử CDK và 4/4 kiểm thử Python đạt. | [Kiểm thử CDK](../iac/stack.test.ts) · [Kiểm thử Python](../app/test_handler.py) |
| 11/12, 09:07:39 | Kiểm thử API trực tiếp trên AWS Learner Lab. | `/health`, ghi và đọc cùng một ghi chú trả `200`. Thiếu tiêu đề trả `400`, ghi chú chưa tồn tại trả `404`, thiếu chữ ký trả `403`. | [Nhật ký kiểm thử](../evidence/week1/api-smoke-test.txt) |

Các mốc trong bảng là thời điểm kỹ thuật ghi nhận từ hệ thống. Thời lượng làm việc của sinh viên được ghi trong bản khai trên website của môn.

## 4. Kế hoạch tuần 2

| Công việc dự kiến | Tiêu chí kiểm tra |
| --- | --- |
| Rà cấu hình API Gateway, Lambda và DynamoDB. | Xác định được route, hàm xử lý và bảng dữ liệu tương ứng. |
| Kiểm thử ghi mới, đọc lại và ghi đè cùng một mã ghi chú. | Nội dung trả về khớp giá trị được ghi gần nhất. |
| Bổ sung kiểm thử đầu vào sai và kiểm tra xác thực AWS IAM. | Mã HTTP phản ánh đúng từng trường hợp và phân biệt lỗi xác thực với lỗi dữ liệu. |
| Đối chiếu log Lambda và lưu kết quả kiểm thử. | Có nhật ký hoặc ảnh minh chứng, commit mã nguồn và báo cáo cho tuần 2. |

## 5. Khai báo công cụ hỗ trợ

Khai báo công cụ AI đã được điền ở biểu mẫu nộp báo cáo của môn.
