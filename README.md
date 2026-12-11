# AWS CDK trong AWS Academy Learner Lab

Đề tài 813 của môn Điện toán đám mây. CDK viết bằng TypeScript để tổng hợp hai mẫu JSON. CloudFormation dùng `LabRole` có sẵn để triển khai API ghi chú trên AWS Learner Lab.

[Sơ đồ kiến trúc](diagrams/architecture.md) · [Báo cáo tuần 1](docs/week1-report.md) · [Minh chứng tuần 1](evidence/week1/README.md)

## Đọc mã nguồn theo thứ tự

| Phần | Tệp cần mở | Nội dung |
| --- | --- | --- |
| 1. Hạ tầng | [iac/](iac/) | Stack nền tạo VPC, subnet và S3. Stack ứng dụng tạo API Gateway, Lambda, DynamoDB và CloudWatch. |
| 2. Xử lý ghi chú | [app/](app/) | Mã Lambda đọc, ghi và kiểm tra dữ liệu ghi chú. |
| 3. Triển khai | [scripts/lab.py](scripts/lab.py) | Kiểm tra tài khoản, triển khai hai stack theo thứ tự và kiểm thử API trên AWS. |
| 4. Kiểm thử tại máy | [iac/stack.test.ts](iac/stack.test.ts), [app/test_handler.py](app/test_handler.py) | Kiểm tra cấu hình hạ tầng và hành vi của mã Lambda. |

Hai mẫu CloudFormation được lưu trong `iac/templates/` để đối chiếu hoặc tải lên Console. Khi sửa cấu hình trong `iac/stack.ts`, chạy lại `npm run synth`.

- [Mẫu stack nền](iac/templates/CdkLabFoundation.template.json)
- [Mẫu stack ứng dụng](iac/templates/CdkLabApplication.template.json)

## Chạy tại máy

Cần Node.js 22 trở lên và Python 3.11 trở lên.

```sh
npm ci
npm run typecheck
npm test
python -m unittest discover -s app -v
npm run synth
```

Mẫu mới nằm trong `cdk.out`. CDK dùng `BootstraplessSynthesizer` và đưa mã Lambda vào mẫu CloudFormation để triển khai trong giới hạn quyền của Learner Lab.

## Triển khai trong Learner Lab

Khởi động Learner Lab và lấy phiên tạm tại **AWS Details → AWS CLI**. Cài `boto3` nếu môi trường Python chưa có. Thay `ACCOUNT_ID` và `OWNER` bằng mã tài khoản lab và nhãn của nhóm. Script mặc định dùng `us-east-1` và mẫu trong `cdk.out`. Có thể thêm `--region us-west-2` để chọn khu vực còn lại được lab cho phép, hoặc `--templates iac/templates` để dùng hai mẫu trong repo.

```sh
python scripts/lab.py foundation --account ACCOUNT_ID --owner OWNER
python scripts/lab.py application --account ACCOUNT_ID --owner OWNER
python scripts/lab.py status --account ACCOUNT_ID --owner OWNER
python scripts/lab.py smoke --account ACCOUNT_ID --owner OWNER
```

Stack nền xuất `VpcId`, `SubnetIds` và `RouteTableIds` để stack ứng dụng dùng lại. Bước `smoke` kiểm tra ghi và đọc cùng một ghi chú, dữ liệu không hợp lệ, mã ghi chú chưa có và yêu cầu thiếu chữ ký AWS IAM.

Nếu triển khai từ Console, tải mẫu stack nền lên CloudFormation và chọn `LabRole` ở phần **Permissions**. Sau khi stack nền hoàn tất, lấy ba giá trị ở tab **Outputs** để nhập vào stack ứng dụng cùng khu vực.

## Kiểm tra lỗi và dọn tài nguyên

Nếu stack tạo lỗi, mở **Events** của CloudFormation. Nếu API đã nhận yêu cầu nhưng Lambda xử lý lỗi, mở CloudWatch Logs. Dùng phiên tạm và quyền do Learner Lab cấp. Giữ thông tin đăng nhập ngoài repo.

Sau khi lưu minh chứng, xóa stack ứng dụng trước rồi đến stack nền. Nếu đã tải tệp vào S3, tải về tệp cần giữ và dọn các đối tượng trong bucket trước khi xóa stack nền.

```sh
python scripts/lab.py cleanup --account ACCOUNT_ID --owner OWNER
```

Ghi số chi phí hiển thị trong Learner Lab cùng thời điểm kiểm tra.

## Báo cáo theo tuần

| Tuần | Nội dung cần kiểm chứng |
| --- | --- |
| 1 | Sơ đồ, synth, phần nền VPC và S3, LabRole và thẻ tài nguyên. |
| 2 | API, Lambda, DynamoDB, kiểm thử từng chức năng. |
| 3 | Kết nối VPC, xác thực, CloudWatch và lặp lại triển khai bằng mẫu. |
| 4 | Kiểm thử toàn bộ, ghi chi phí, dọn tài nguyên, hoàn thiện báo cáo và demo tối đa 10 phút. |

ChatGPT hỗ trợ đọc yêu cầu, thiết kế, viết mã, kiểm thử, soạn tài liệu và triển khai. Nhật ký giờ của sinh viên dựa trên giờ làm thực tế do sinh viên xác nhận.
