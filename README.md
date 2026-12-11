# AWS CDK trong AWS Academy Learner Lab

Đề tài 813 của môn Cloud Computing. Ứng dụng ghi chú gồm API Gateway HTTP API, Lambda và DynamoDB. Mã hạ tầng viết bằng TypeScript. CDK chỉ tổng hợp mẫu và CloudFormation dùng quyền `LabRole` có sẵn để triển khai.

## Kiến trúc

- **CdkLabFoundation** tạo VPC, hai subnet cô lập, hai bảng định tuyến và bucket S3 riêng tư để lưu mẫu hoặc minh chứng. Stack không tạo NAT Gateway, Internet Gateway, EC2 hay IAM role. Các tài nguyên hỗ trợ gắn hai thẻ `Project` và `Owner`.
- **CdkLabApplication** nhận thông tin VPC từ stack nền. API yêu cầu xác thực AWS IAM. Lambda chạy trong hai subnet cô lập, dùng `LabRole` và đến DynamoDB qua gateway endpoint. CloudWatch lưu log Lambda trong 7 ngày và theo dõi lỗi.
- Mã Python của Lambda nằm trực tiếp trong thuộc tính `Code.ZipFile` của mẫu CloudFormation. CDK không cần tải gói mã lên bucket do bootstrap tạo.

Sơ đồ và kết quả tuần 1 có trong báo cáo PDF. Các tệp `*.template.json` ở thư mục gốc là mẫu đã tổng hợp. Mỗi lần sửa mã, chạy synth lại trước khi triển khai.

## Chạy tại máy

Cần Node.js 22 trở lên và Python 3.11 trở lên.

```sh
npm ci
npm run typecheck
npm test
python -m unittest -v test_handler
npm run synth
```

Kết quả synth nằm trong `cdk.out`. Bộ test CDK kiểm tra mạng cô lập, S3 chặn truy cập công khai, `LabRole`, xác thực API, DynamoDB và CloudWatch. Bộ test Python kiểm tra tạo/đọc ghi chú, dữ liệu lỗi và trường hợp không tìm thấy.

## Triển khai trong Learner Lab

Khởi động Learner Lab. Dùng phiên tạm do lab cung cấp ở `AWS Details → AWS CLI`. Cài thư viện `boto3` nếu máy chưa có. Chỉ dùng `us-east-1` hoặc `us-west-2`. Thay `ACCOUNT_ID` và `OWNER` bằng mã tài khoản lab và nhãn của nhóm. Có thể thêm `--templates .` để dùng mẫu đã lưu trong kho.

```sh
python lab.py foundation --account ACCOUNT_ID --owner OWNER
python lab.py application --account ACCOUNT_ID --owner OWNER
python lab.py status --account ACCOUNT_ID --owner OWNER
python lab.py smoke --account ACCOUNT_ID --owner OWNER
```

`lab.py` xác nhận AWS Account ID, truyền ARN của `LabRole` cho CloudFormation và chuyển các đầu ra VPC sang stack ứng dụng. Kiểm thử thật gửi yêu cầu có chữ ký SigV4, xác minh ghi và đọc cùng một ghi chú, lỗi 400/404 và từ chối yêu cầu không có chữ ký. Không lưu thông tin đăng nhập trong repo.

Nếu dùng Console, chọn **CloudFormation → Create stack → Upload a template file**, chọn mẫu và nhập tham số. Chọn `LabRole` ở phần **Permissions**. Sau khi stack nền xong, lấy `VpcId`, `SubnetIds` và `RouteTableIds` trong **Outputs** để nhập vào stack ứng dụng cùng Region.

## Giới hạn và dọn dẹp

- `cdk bootstrap` chuẩn cần hạ tầng và role do chính nó tạo. Kết quả đồ án dùng `BootstraplessSynthesizer`, `cdk synth` và CloudFormation với role sẵn có.
- Nếu Learner Lab chặn một tài nguyên, xem **Events** của stack, ghi rõ hoạt động hoặc quyền bị chặn và dựa trên quyền do lớp cấp. Không sửa quyền hoặc trust policy của `LabRole`.
- Xóa stack ứng dụng rồi xóa stack nền sau khi lấy minh chứng. Tải về các tệp cần giữ và dọn các đối tượng đã tự tải vào bucket trước khi xóa stack nền.

```sh
python lab.py cleanup --account ACCOUNT_ID --owner OWNER
```

Ghi số chi phí được Learner Lab hiển thị cùng thời điểm kiểm tra. Số liệu ngân sách có thể cập nhật chậm.

## Báo cáo theo tuần

| Tuần | Nội dung cần kiểm chứng |
| --- | --- |
| 1 | Sơ đồ, synth, phần nền VPC và S3, LabRole và thẻ tài nguyên. |
| 2 | API, Lambda, DynamoDB, kiểm thử từng chức năng. |
| 3 | Kết nối VPC, xác thực, CloudWatch và lặp lại triển khai bằng mẫu. |
| 4 | Kiểm thử toàn bộ, ghi chi phí, dọn tài nguyên, hoàn thiện báo cáo và demo tối đa 10 phút. |

ChatGPT hỗ trợ đọc yêu cầu, thiết kế, viết mã, kiểm thử, soạn tài liệu và triển khai. Nhật ký giờ của sinh viên dựa trên giờ làm thực tế do sinh viên xác nhận.

## Tài liệu

- [AWS CDK stack synthesis](https://docs.aws.amazon.com/cdk/v2/guide/customize-synth.html)
- [CloudFormation service role](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-iam-servicerole.html)
- [Lambda inline source in CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-properties-lambda-function-code.html)
