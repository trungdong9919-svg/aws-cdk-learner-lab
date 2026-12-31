# AWS CDK trên AWS Learner Lab

**Đề tài 813 · Cloud Computing · GVHD Huỳnh Xuân Phụng**

Dự án xây dựng API ghi chú bằng AWS CDK và triển khai qua CloudFormation trong môi trường Learner Lab. Mã TypeScript tổng hợp hai mẫu JSON. CloudFormation dùng `LabRole` có sẵn, còn Lambda chạy mã Python để ghi và đọc ghi chú.

[Báo cáo tuần 1](docs/week1-report.md) · [Báo cáo tuần 2](docs/week2-report.md) · [Báo cáo tuần 3](docs/week3-report.md) · [Minh chứng tuần 2](evidence/week2/README.md) · [Kiến trúc](diagrams/architecture.md) · [Hướng dẫn triển khai](docs/deployment.md)

[Báo cáo tuần 4](docs/week4-report.md) · [Tổng kết Phase 1](docs/final-report.md) · [Kịch bản demo](docs/week4-demo.md)

## Kiến trúc

```mermaid
flowchart LR
    CDK["AWS CDK"] --> Synth["cdk synth"] --> CF["CloudFormation + LabRole"]
    CF --> Base["Stack nền"]
    CF --> App["Stack ứng dụng"]
    Base -->|VPC, subnet, bảng định tuyến| App
```

| Stack | Tài nguyên chính |
| --- | --- |
| `cdk-lab-813-foundation` | VPC, hai subnet cô lập, bảng định tuyến và bucket S3 riêng tư. |
| `cdk-lab-813-application` | API Gateway, Lambda, gateway endpoint, DynamoDB và CloudWatch. |

Stack ứng dụng lấy `VpcId`, `SubnetIds` và `RouteTableIds` từ stack nền. API Gateway xác thực bằng AWS IAM rồi gọi Lambda. Hàm ghi hoặc đọc dữ liệu trong DynamoDB qua gateway endpoint và gửi log đến CloudWatch. [Xem luồng ghi và đọc](diagrams/architecture.md)

CDK dùng `BootstraplessSynthesizer` để tạo mẫu triển khai trong giới hạn của Learner Lab. Mã Lambda nằm trực tiếp trong mẫu ứng dụng. Có thể tải hai mẫu đã tổng hợp lên CloudFormation từ [thư mục `iac/templates/`](iac/templates/).

## Cấu trúc mã nguồn

```text
aws-cdk-learner-lab/
├── app/               Mã Lambda và kiểm thử Python
├── diagrams/          Sơ đồ luồng triển khai và xử lý ghi chú
├── docs/              Hướng dẫn triển khai và báo cáo theo tuần
├── evidence/week1/    Ảnh CloudFormation và kết quả kiểm thử API
├── iac/               Mã CDK, kiểm thử CDK và mẫu CloudFormation
└── scripts/           Triển khai, kiểm thử trên AWS và dọn tài nguyên
```

Điểm bắt đầu để đọc mã là [cấu hình hai stack](iac/stack.ts), [hàm xử lý yêu cầu](app/handler.py) và [script thao tác với Learner Lab](scripts/lab.py).

## Chạy tại máy

Cần Node.js 22 trở lên và Python 3.11 trở lên. Chạy từ thư mục gốc của repo.

```sh
npm ci
npm run typecheck
npm test
python -m unittest discover -s app -v
npm run synth
```

Mẫu mới xuất hiện trong `cdk.out/`. Sau khi sửa cấu hình CDK hoặc hàm Lambda, chạy lại `npm run synth` để mẫu chứa phiên bản mã mới.

## Triển khai và kiểm thử trên AWS

Khởi động Learner Lab, lấy phiên AWS tạm và cài `boto3` bằng `python -m pip install boto3`. Thay `ACCOUNT_ID` bằng mã tài khoản lab và `OWNER_TAG` bằng giá trị thẻ người phụ trách. Script mặc định dùng `us-east-1` và các mẫu trong `cdk.out/`.

```sh
python scripts/lab.py foundation --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py application --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py status --account ACCOUNT_ID --owner OWNER_TAG
python scripts/lab.py smoke --account ACCOUNT_ID --owner OWNER_TAG
```

Lệnh `smoke` gửi yêu cầu có chữ ký AWS IAM, ghi một ghi chú rồi đọc lại để so dữ liệu. Các bước dùng Console, xử lý lỗi và dọn tài nguyên nằm trong [hướng dẫn triển khai](docs/deployment.md).

## Kết quả và tiến độ

| Mốc | Nội dung |
| --- | --- |
| Tuần 1 · Đã ghi nhận | Hai stack đạt `CREATE_COMPLETE` tại `us-east-1` ngày 11/12/2026. Đạt 2/2 kiểm thử CDK và 4/4 kiểm thử Python. Lượt thử API ghi nhận các mã `200`, `400`, `404` và `403` theo từng trường hợp. |
| Tuần 2 | Kiểm thử ghi, đọc, ghi đè, đầu vào sai và xác thực IAM. Đối chiếu phản hồi với log Lambda bằng mã yêu cầu. [Kết quả tuần 2](evidence/week2/README.md) |
| Tuần 3 | Đã kiểm chứng mạng, LabRole và CloudWatch trên Learner Lab. 17/17 ca API và 14/14 log khớp. [Kết quả AWS](evidence/week3/aws-verification.txt) |
| Tuần 4 | Đạt 3/3 ca CDK, 7/7 ca Python, 17/17 ca API và 14/14 log Lambda. Đã soạn báo cáo, kịch bản và quy trình dọn tài nguyên sau demo. [Nhật ký tại máy](evidence/week4/local-checks.txt) · [Nhật ký AWS](evidence/week4/aws-verification.txt) |

Mã nguồn và hai mẫu CloudFormation của lượt triển khai tuần 1 nằm ở commit `dc77dc1`. [Xem commit tuần 1](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/dc77dc1b59dec3f598047dc8a900987fb7d419f0)

Có sử dụng ChatGPT (OpenAI Codex, GPT-6) để hỗ trợ kỹ thuật và soạn tài liệu.
