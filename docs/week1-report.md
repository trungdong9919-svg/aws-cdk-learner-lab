# Báo cáo tiến độ tuần 1

Đề tài 813 môn Điện toán đám mây. Kỳ báo cáo từ 04/12 đến 11/12/2026. Lượt triển khai và kiểm thử có minh chứng được thực hiện trong AWS Learner Lab tại `us-east-1` ngày 11/12/2026.

## 1. Mục tiêu

Tuần 1 tập trung dựng VPC, subnet và bucket S3, áp dụng thẻ tài nguyên và kiểm tra quy trình sử dụng `LabRole`. Đề tài cần có hai mẫu CloudFormation để tách stack nền khỏi stack ứng dụng. [Xem sơ đồ kiến trúc](../diagrams/architecture.md).

## 2. Hạ tầng đã cấu hình

| Hạng mục | Kết quả |
| --- | --- |
| VPC và subnet | Dựng một VPC với hai subnet cô lập ở hai vùng sẵn sàng. `VpcId`, `SubnetIds` và `RouteTableIds` được dùng làm tham số cho stack ứng dụng. |
| S3 | Dựng bucket riêng tư, chặn truy cập công khai, bật mã hóa phía S3 và yêu cầu kết nối mã hóa. |
| Quyền và thẻ | CloudFormation dùng `LabRole` do lab cung cấp. `Project` và `Owner` được dùng để nhận diện tài nguyên của đề tài. |
| App ghi chú | Dựng sớm HTTP API, Lambda, DynamoDB và gateway endpoint. API yêu cầu xác thực AWS IAM. |

CDK tổng hợp mẫu bằng `BootstraplessSynthesizer`. Mã Python của Lambda nằm trực tiếp trong mẫu ứng dụng. Script kiểm tra tài khoản trước khi chạy `ValidateTemplate` và tạo stack nền trước stack ứng dụng.

## 3. Kiểm thử và kết quả

| Phần kiểm tra | Kết quả ghi nhận |
| --- | --- |
| Tổng hợp và triển khai | Kiểm tra kiểu TypeScript đạt. Hai mẫu tổng hợp được lưu trong repo. Hai stack trên AWS đạt `CREATE_COMPLETE`. |
| CDK | Hai kiểm thử đạt. Kiểm tra mạng cô lập, S3 riêng tư, xác thực API và cấu hình ứng dụng. |
| Python | Bốn kiểm thử đạt. Kiểm tra tạo và đọc ghi chú, nội dung sai, ghi chú chưa có và kiểm tra `/health` hoặc mã không hợp lệ. |
| API trên AWS | Kiểm tra `/health`, ghi và đọc ghi chú đều trả `200`. Dữ liệu đọc khớp dữ liệu gửi vào. |
| Các trường hợp lỗi | Thiếu tiêu đề trả `400`, ghi chú chưa tồn tại trả `404` và yêu cầu thiếu chữ ký trả `403`. |

`GET /health` chỉ kiểm tra đường gọi từ API Gateway đến Lambda. Lượt kiểm thử dùng `PUT` rồi `GET` trên cùng một mã để kiểm tra cả hai chiều ghi và đọc từ DynamoDB. [Xem ảnh và nhật ký đã rút gọn](../evidence/week1/README.md).

## 4. Mốc ghi nhận ngày 11/12/2026

| Thời điểm (UTC+7) | Mốc kỹ thuật |
| --- | --- |
| 08:57:56 | CloudFormation bắt đầu tạo stack nền. |
| 09:01:23 | Nhận trạng thái hoàn tất của stack nền và các giá trị `Outputs`. |
| 09:01:39 | CloudFormation bắt đầu tạo stack ứng dụng. |
| 09:03:40 | Git ghi nhận commit `dc77dc1`, chứa mã nguồn và hai mẫu CloudFormation. |
| 09:07:39 | Bắt đầu lượt kiểm thử API đã lưu minh chứng. |

## 5. Phạm vi kiểm tra tiếp theo

Tuần 2 tập trung kiểm thử từng chức năng, gồm ghi đè theo cùng `id`, đầu vào sai và dữ liệu đọc lại. Khi thao tác thất bại, đối chiếu phản hồi API với log Lambda và kết quả lưu trong DynamoDB. [Xem hướng dẫn chạy lại](deployment.md).
