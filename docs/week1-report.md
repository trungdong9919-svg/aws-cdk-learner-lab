# Tiến độ tuần 1

Đề tài 813 môn Điện toán đám mây. Minh chứng dưới đây được ghi trong AWS Learner Lab ngày 11/12/2026, khu vực `us-east-1`.

## Hạ tầng và cách triển khai

Stack nền tạo VPC, hai subnet cô lập và bucket S3 riêng tư. Các tài nguyên hỗ trợ gắn thẻ được gắn `Project` và `Owner`. [Sơ đồ kiến trúc](../diagrams/architecture.md)

CDK tổng hợp hai mẫu CloudFormation bằng `BootstraplessSynthesizer`. Mã Lambda nằm trong mẫu ứng dụng. CloudFormation dùng `LabRole` có sẵn và tạo stack nền trước để stack ứng dụng lấy thông tin VPC, subnet và bảng định tuyến.

## Kết quả đã ghi nhận

| Phần kiểm tra | Kết quả |
| --- | --- |
| Triển khai | Hai stack đạt `CREATE_COMPLETE`. |
| Tại máy | TypeScript qua kiểm tra kiểu, 2 kiểm thử CDK và 4 kiểm thử Python đạt. |
| API trên AWS | Kiểm tra `/health`, ghi và đọc ghi chú đều thành công. Dữ liệu đọc khớp dữ liệu đã ghi. |
| Trường hợp lỗi | Thiếu tiêu đề trả 400, ghi chú chưa tồn tại trả 404 và yêu cầu không ký trả 403. |

Xem [ảnh trạng thái và kết quả kiểm thử](../evidence/week1/README.md). Mã nguồn và mẫu dùng trong lượt kiểm tra nằm ở commit `dc77dc1`. Xem [hướng dẫn chạy lại](../README.md).

## Việc tiếp theo

Kiểm tra riêng trường hợp ghi đè và dữ liệu không hợp lệ. Đối chiếu dữ liệu trong DynamoDB với các phản hồi API và log Lambda.
