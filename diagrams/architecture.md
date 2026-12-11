# Sơ đồ kiến trúc

Ứng dụng là một HTTP API có ba đường dẫn để kiểm tra hoạt động, ghi và đọc ghi chú. Thiết kế tách phần mạng và lưu tệp thành stack nền, còn API và xử lý ghi chú nằm trong stack ứng dụng.

## Tổng hợp mẫu và triển khai

```mermaid
flowchart LR
    Source["CDK TypeScript"] --> Synth["cdk synth"]
    Synth --> Templates["Hai mẫu CloudFormation JSON"]
    Templates --> Deploy["CloudFormation dùng LabRole"]
    Deploy --> Foundation["Stack nền (VPC, subnet và S3)"]
    Deploy --> Application["Stack ứng dụng (API, Lambda và DynamoDB)"]
    Foundation -->|VpcId, SubnetIds, RouteTableIds| Application
```

| Thành phần | Cấu hình chính |
| --- | --- |
| VPC và mạng con | Một VPC, hai subnet cô lập ở hai vùng sẵn sàng và bảng định tuyến tương ứng. Thiết kế dùng gateway endpoint để đến DynamoDB. |
| Bucket S3 | Chặn truy cập công khai, bật mã hóa SSE-S3 và yêu cầu kết nối mã hóa. Bucket dùng để lưu tệp của đề tài. |
| CloudFormation | Dùng `LabRole` có sẵn để tạo tài nguyên từ hai mẫu. Stack ứng dụng nhận các thông số mạng từ stack nền. |
| Lambda | Chạy mã Python, dùng `LabRole` làm quyền thực thi, đọc tên bảng từ biến môi trường `TABLE_NAME`. |
| DynamoDB | Khóa chính `id`, tính phí theo lượt sử dụng, truy cập từ VPC qua gateway endpoint. |
| CloudWatch | Log Lambda lưu 7 ngày. Cảnh báo `LambdaErrors` theo dõi chỉ số `Errors` theo khoảng 5 phút. |

## Luồng xử lý

```mermaid
flowchart LR
    Client["Yêu cầu có chữ ký AWS IAM"] --> API["API Gateway"]
    subgraph VPC["VPC - hai subnet cô lập"]
        Lambda["Lambda"] --> Endpoint["Gateway endpoint"]
    end
    API --> Lambda
    Endpoint --> Dynamo["DynamoDB"]
    Lambda --> Logs["CloudWatch Logs"]
```

1. Client ký yêu cầu AWS trước khi gọi API. Ba route dùng xác thực `AWS_IAM`.
2. API Gateway gọi Lambda. Đường dẫn `/health` dùng để xác nhận API và Lambda phản hồi.
3. Với yêu cầu ghi, Lambda kiểm tra `id`, `title`, `text` rồi gọi `PutItem`. Với yêu cầu đọc, Lambda tìm theo `id` và đọc nhất quán bằng `GetItem`.
4. Gateway endpoint chuyển yêu cầu đến dịch vụ DynamoDB. Chính sách của endpoint giới hạn hai thao tác `GetItem` và `PutItem` trên bảng của stack.

## Quy tắc của API

| Phương thức và đường dẫn | Kết quả |
| --- | --- |
| `GET /health` | `200` nếu API chuyển yêu cầu đến Lambda thành công. |
| `PUT /notes/{id}` | Ghi mới hoặc ghi đè theo `id`. Trả `200` khi thành công và `400` khi dữ liệu sai. |
| `GET /notes/{id}` | `200` kèm dữ liệu nếu tìm thấy và `404` nếu ghi chú chưa tồn tại. |

`id` dài 1–64 ký tự, dùng chữ, số, dấu gạch ngang hoặc gạch dưới. `title` sau khi bỏ khoảng trắng ở đầu và cuối dài 1–120 ký tự. `text` có thể để trống và dài tối đa 2.000 ký tự.

[Mã hạ tầng](../iac/stack.ts) · [Hàm xử lý API](../app/handler.py) · [Hướng dẫn triển khai](../docs/deployment.md)
