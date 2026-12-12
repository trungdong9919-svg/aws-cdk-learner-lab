# Ghi chú thiết kế tuần 1

Đề tài 813 dùng AWS CDK để viết cấu hình hạ tầng bằng TypeScript. Hai mẫu CloudFormation được tạo từ cùng mã nguồn và triển khai trong AWS Learner Lab tại `us-east-1`.

## Chọn cách tổng hợp và triển khai

| Công việc | Cách thực hiện trong đề tài |
| --- | --- |
| Chuẩn bị tài nguyên để CDK triển khai | `cdk bootstrap` tiêu chuẩn tạo thêm tài nguyên như bucket lưu asset và IAM role. Với đề tài này, `BootstraplessSynthesizer` tổng hợp mẫu để CloudFormation triển khai trực tiếp bằng `LabRole` do lab cấp. [Tài liệu bootstrap của AWS](https://docs.aws.amazon.com/cdk/v2/guide/bootstrapping-env.html) · [Quyền của CloudFormation service role](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-iam-servicerole.html) |
| Đưa mã sang Lambda | CDK đặt mã Python của Lambda vào `Code.ZipFile` trong mẫu stack ứng dụng. Khi cập nhật `handler.py`, cần tổng hợp lại mẫu trước khi triển khai bản mới. [Tài liệu thuộc tính Code](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-properties-lambda-function-code.html) |
| Chuyển cấu hình mạng giữa hai stack | Stack nền xuất `VpcId`, `SubnetIds` và `RouteTableIds`. Script kiểm tra đúng tài khoản, trạng thái stack và hai thẻ `Project`, `Owner` trước khi dùng đầu ra cho stack ứng dụng. [Script triển khai](../scripts/lab.py) |

## Quyết định về mạng, lưu trữ và xử lý

| Thành phần | Cấu hình | Lý do |
| --- | --- | --- |
| VPC và subnet | VPC `10.10.0.0/16`, hai subnet cô lập `/24` ở hai vùng sẵn sàng. | Tạo mạng riêng cho hàm xử lý và tách mạng khỏi vòng đời của ứng dụng. |
| Gateway endpoint | Kết nối DynamoDB qua bảng định tuyến của subnet cô lập. | Cho phép Lambda ghi và đọc ghi chú qua endpoint trong VPC. |
| Bucket S3 | Chặn truy cập công khai, bắt buộc kết nối mã hóa và bật SSE-S3. | Giữ tệp của đề tài ở stack nền. |
| API Gateway và Lambda | Ba route dùng AWS IAM. Lambda ghi và đọc ghi chú theo `id` trong DynamoDB. | Kiểm tra riêng việc xác thực, xử lý đầu vào và đọc lại dữ liệu. |
| CloudWatch | Log Lambda được lưu 7 ngày. Alarm theo dõi chỉ số lỗi của Lambda. | Có log để đối chiếu khi API trả lỗi. |

Cấu hình nằm trong [mã hai stack](../iac/stack.ts). Luồng từ API Gateway đến DynamoDB và vị trí của từng dịch vụ có trong [sơ đồ kiến trúc](../diagrams/architecture.md).

## Kiểm tra từng lớp

1. `npm run typecheck` kiểm tra kiểu TypeScript, `npm test` kiểm tra cấu hình CDK và bộ `unittest` kiểm tra mã xử lý API.
2. `npm run synth` sinh hai mẫu. Script gọi `ValidateTemplate` trước khi triển khai.
3. CloudFormation xác nhận trạng thái từng stack. Sau khi stack nền hoàn tất, kiểm tra ba đầu ra mạng và tên bucket trước khi tạo stack ứng dụng.
4. Smoke test kiểm tra health, ghi, đọc và các mã lỗi `400`, `404`, `403`. Trường hợp ghi rồi đọc lại cùng một `id` xác nhận dữ liệu trả về khớp giá trị đã lưu.

[Quy trình chạy lại](deployment.md) · [Báo cáo tuần 1](week1-report.md) · [Các bản tóm tắt minh chứng](../evidence/week1/README.md)
