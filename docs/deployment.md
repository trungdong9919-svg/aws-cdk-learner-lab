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

### Kiểm thử tuần 2 và đối chiếu CloudWatch Logs

Cập nhật stack ứng dụng bằng mẫu mới để Lambda trả mã yêu cầu trong header `X-Notes-Request-Id`. Nếu stack nền đã chạy, có thể cập nhật trực tiếp stack ứng dụng.

```powershell
python scripts/lab.py application --account ACCOUNT_ID --owner OWNER_TAG --templates iac/templates
python -u scripts/lab.py verify-week2 --account ACCOUNT_ID --owner OWNER_TAG 2>&1 |
    Tee-Object -FilePath week2-run.txt
```

Lệnh `verify-week2` kiểm tra 14 yêu cầu ký SigV4 và 3 yêu cầu không ký. Các ca kiểm thử gồm ghi, đọc, ghi đè, đọc ghi chú chưa có và gửi dữ liệu sai. Sau các lượt ghi bị từ chối, script đọc lại và so với bản cập nhật gần nhất. Mỗi lượt dùng một mã ghi chú mới.

Script đối chiếu `route` và mã HTTP theo mã yêu cầu Lambda trong log group `/aws/lambda/cdk-lab-813-application-api`. Các yêu cầu không ký phải bị API Gateway từ chối và không có header do Lambda tạo. Phiên AWS chạy kiểm thử cần quyền `execute-api:Invoke` và `logs:FilterLogEvents` cho tài nguyên tương ứng. Có thể mất một lúc để log xuất hiện.

Trên Windows, nếu Python từ MSYS2 báo lỗi xác minh chứng chỉ, dùng Python bản Windows với kho chứng chỉ của hệ điều hành hoặc cấu hình CA tin cậy cho môi trường Python đang chạy.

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
python scripts/lab.py inventory --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py cleanup --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py status --account ACCOUNT_ID --owner OWNER_TAG
```

`inventory` đọc tài nguyên qua CloudFormation và không sửa tài nguyên. Lưu kết quả trước khi quay hoặc xóa. `cleanup` kiểm tra thẻ của cả hai stack và cần quyền kiểm tra S3 qua `s3:ListBucketVersions`. Nếu bucket còn đối tượng, phiên bản hoặc dấu xóa, script dừng để bảo toàn dữ liệu. Sau bước này, script xóa stack ứng dụng trước vì nó sử dụng mạng của stack nền. Kiểm tra `DELETE_COMPLETE` hoặc `not found` cho cả hai stack và lưu ảnh chi phí khi Learner Lab đã cập nhật. Chạy cleanup sau khi thu đủ minh chứng demo.

[Quay lại README](../README.md)

## Kiểm chứng tuần 3

Trong phiên Learner Lab hợp lệ, chạy lệnh sau từ thư mục gốc của repo.

```powershell
python -u scripts/lab.py verify-week3 --account ACCOUNT_ID --owner OWNER_TAG --region us-east-1
```

Lệnh kiểm tra LabRole của stack và Lambda, cấu hình alarm lỗi Lambda rồi tái sử dụng bộ kiểm thử API và đối chiếu CloudWatch Logs của tuần 2. Cần quyền đọc Lambda và CloudWatch Alarm bên cạnh các quyền đã nêu cho tuần 2. Trạng thái alarm được in ra để lưu làm minh chứng. Lệnh không chủ động gây lỗi Lambda hoặc đổi trạng thái alarm.
