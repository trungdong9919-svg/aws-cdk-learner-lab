# Hướng dẫn triển khai và kiểm thử

Chạy các lệnh ở thư mục gốc của repo. Tài liệu này áp dụng cho hai stack `cdk-lab-813-foundation` và `cdk-lab-813-application` trong AWS Academy Learner Lab.

## 1. Chuẩn bị công cụ và phiên AWS

- Dùng Node.js 22 trở lên và Python 3.11 trở lên. Cài `boto3` vào môi trường Python dùng để chạy script.
- Khởi động Learner Lab, mở **AWS Details → AWS CLI** và nạp thông tin phiên tạm vào môi trường cục bộ. Script đối chiếu mã tài khoản trong phiên với giá trị `--account` trước khi gửi lệnh tới CloudFormation.
- Thay `ACCOUNT_ID` bằng mã tài khoản lab và `OWNER_TAG` bằng giá trị thẻ người phụ trách của đề tài. Mặc định script dùng `us-east-1`. Nếu chọn `us-west-2`, thêm `--region us-west-2` vào mọi lệnh của cùng một lượt triển khai.

```sh
python -m pip install boto3
npm ci
```

## 2. Kiểm tra và tổng hợp mẫu

```sh
npm run typecheck
npm test
python -m unittest discover -s app -v
npm run synth
```

Kiểm thử CDK đối chiếu cấu hình mạng, S3, quyền và thành phần ứng dụng. Kiểm thử Python kiểm tra hàm xử lý với các sự kiện giả lập. Lệnh synth tạo `CdkLabFoundation.template.json` và `CdkLabApplication.template.json` trong `cdk.out/`. Khi dùng các mẫu đã lưu trong repo, thêm `--templates iac/templates` cho lệnh `foundation` và `application` ở bước kế tiếp.

Mã hạ tầng dùng `BootstraplessSynthesizer`. Hàm Lambda được đưa trực tiếp vào mẫu CloudFormation dưới `Code.ZipFile`.

## 3. Tạo stack nền rồi tạo stack ứng dụng

```sh
python scripts/lab.py foundation --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py application --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py status --account ACCOUNT_ID --owner OWNER_TAG
```

Script gọi `ValidateTemplate` trước khi gửi yêu cầu tạo hoặc cập nhật stack. Sau khi stack nền hoàn tất, script đọc `VpcId`, `SubnetIds` và `RouteTableIds` để truyền vào stack ứng dụng. `ArtifactsBucket` là đầu ra riêng để tìm bucket S3.

Khi chạy lệnh `status` lần đầu, kiểm tra cả hai stack ở `CREATE_COMPLETE` và stack ứng dụng trả về `ApiUrl` và `TableName`. Nếu cập nhật stack, trạng thái thành công có thể là `UPDATE_COMPLETE`.

### Triển khai trực tiếp trên Console

1. Trong CloudFormation, tải lên mẫu stack nền, nhập `Owner`, chọn `LabRole` ở phần **Permissions** và đặt tên `cdk-lab-813-foundation`. Ở phần **Tags**, thêm `Project` với giá trị `CdkLearnerLab` và `Owner` với cùng giá trị vừa nhập.
2. Chờ `CREATE_COMPLETE`. Sang **Outputs** để lấy `VpcId`, `SubnetIds` và `RouteTableIds`.
3. Tải lên mẫu stack ứng dụng cùng khu vực, nhập ba giá trị trên và cùng `Owner`, chọn `LabRole` rồi đặt tên `cdk-lab-813-application`. Thêm hai thẻ ở cấp stack giống bước 1.
4. Chờ stack ứng dụng ở trạng thái `CREATE_COMPLETE` rồi mở **Outputs** để xem `ApiUrl` và `TableName`. Hai thẻ ở cấp stack giúp script xác định đúng tài nguyên khi chạy `status`, `smoke` hoặc `cleanup`.

## 4. Kiểm thử API đầu cuối

```sh
python scripts/lab.py smoke --account ACCOUNT_ID --owner OWNER_TAG
```

Script đọc `ApiUrl`, ký yêu cầu bằng SigV4, tạo một mã ghi chú mới rồi thử cả luồng ghi và đọc. Khi đọc lại, script so nội dung trả về với dữ liệu đã ghi. Kiểm thử cũng gửi yêu cầu thiếu tiêu đề, truy vấn ghi chú chưa có và gửi một yêu cầu thiếu chữ ký. Lượt chạy đạt kết thúc bằng `Smoke test passed`.

`GET /health` cho biết API gọi được Lambda. Thao tác ghi rồi đọc cùng một mã kiểm tra thêm đường nối đến DynamoDB. [Xem mã HTTP từ lượt chạy tuần 1](../evidence/week1/README.md).

## 5. Tìm nguyên nhân khi lỗi

| Dấu hiệu | Kiểm tra trước |
| --- | --- |
| Script báo sai tài khoản | Xem phiên AWS tạm, mã `--account` và khu vực của stack. |
| Stack ứng dụng yêu cầu dựng stack nền | Xem trạng thái stack nền, hai thẻ ở cấp stack và ba đầu ra mạng. |
| CloudFormation báo không có quyền hoặc `CREATE_FAILED` | Mở **Events** và đọc lý do của tài nguyên đầu tiên báo lỗi. Kiểm tra khu vực, quyền `LabRole` được cấp và mẫu nhập vào. |
| API trả 403 trước khi ghi chú được xử lý | Kiểm tra chữ ký AWS IAM, thời hạn phiên và quyền gọi API. |
| `/health` trả 200 nhưng thao tác ghi, đọc lỗi | Kiểm tra log Lambda, tên bảng, bảng định tuyến và gateway endpoint. |

## 6. Lưu minh chứng và dọn tài nguyên

Ghi khu vực, thời điểm triển khai, trạng thái hai stack, kết quả kiểm thử và mức chi phí Learner Lab đang hiển thị. Khi cần dọn, tải về tệp cần giữ và dọn các đối tượng đã tải vào bucket S3 của đề tài. Sau đó chạy:

```sh
python scripts/lab.py cleanup --account ACCOUNT_ID --owner OWNER_TAG
```

Script xóa stack ứng dụng trước vì nó sử dụng mạng của stack nền. Sau khi hoàn tất, kiểm tra lại trạng thái trong CloudFormation. Lệnh chỉ nhắm tới hai stack của đề tài có thẻ đúng.

[Quay lại README](../README.md)
