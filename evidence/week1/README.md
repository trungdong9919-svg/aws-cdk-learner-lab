# Minh chứng tuần 1

Minh chứng được ghi nhận ngày 11/12/2026 trong AWS Learner Lab, khu vực `us-east-1`. Mốc giờ theo UTC+7.

## Trạng thái triển khai

![CloudFormation hiển thị hai stack ở trạng thái CREATE_COMPLETE](cloudformation-stacks.png)

| Stack | Bắt đầu tạo | Trạng thái ghi nhận |
| --- | --- | --- |
| `cdk-lab-813-foundation` | 08:57:56 | `CREATE_COMPLETE` |
| `cdk-lab-813-application` | 09:01:39 | `CREATE_COMPLETE` |

Ảnh ghi tên stack, thời điểm tạo và trạng thái ở thời điểm chụp. Stack nền có bốn đầu ra `VpcId`, `SubnetIds`, `RouteTableIds`, `ArtifactsBucket`. CloudFormation sử dụng `LabRole` để triển khai.

[Bản tóm tắt kiểm tra stack](stack-check.txt) ghi kết quả stack nền lúc 09:01:23 và kết quả đối chiếu cả hai stack lúc 09:07:36.

## Kiểm tra mã nguồn và tổng hợp mẫu

Đạt kiểm tra kiểu TypeScript, 2/2 kiểm thử CDK và 4/4 kiểm thử Python. Lượt tổng hợp mẫu tạo hai tệp JSON cho CloudFormation. [Bản tóm tắt kết quả kiểm tra tại máy](local-checks.txt)

## Lượt kiểm thử API

| Thứ tự | Kiểm tra | HTTP ghi nhận |
| --- | --- | --- |
| 1 | Gọi `/health` với chữ ký AWS IAM | `200` |
| 2 | Đọc theo mã ghi chú chưa tồn tại | `404` |
| 3 | Gửi yêu cầu ghi thiếu tiêu đề | `400` |
| 4 | Ghi một ghi chú hợp lệ | `200` |
| 5 | Đọc bằng cùng mã và đối chiếu dữ liệu | `200` |
| 6 | Gọi `/health` thiếu chữ ký AWS IAM | `403` |

[Nhật ký rút gọn của lượt chạy lúc 09:07:39](api-smoke-test.txt) giữ thứ tự yêu cầu và mã trả về. Mã tài khoản và URL của phiên được lược khỏi bản đăng công khai.

[Báo cáo tuần 1](../../docs/week1-report.md) · [Cách chạy lại kiểm thử](../../docs/deployment.md#4-kiểm-thử-api-đầu-cuối)
