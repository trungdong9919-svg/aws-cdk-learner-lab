# BÁO CÁO TIẾN ĐỘ TUẦN 1

- **Đề tài** — AWS CDK in a Restricted-Permission Environment: synth and Deploy via CloudFormation
- **Môn học** — Cloud Computing, Đợt 2, HK1 2026–2027
- **Mã đề tài** — 813
- **Giảng viên hướng dẫn** — Huỳnh Xuân Phụng
- **Kỳ báo cáo** — 03/12–12/12/2026

| Thành viên | Vai trò | Phần phụ trách |
| --- | --- | --- |
| `trungdong9919-svg` | Trưởng nhóm | Thiết kế kiến trúc, viết mã CDK, triển khai CloudFormation và kiểm thử API trên Learner Lab. |

## 1. GITHUB CỦA ĐỀ TÀI

- Mã nguồn công khai trên nhánh `main`. [Mở repository](https://github.com/trungdong9919-svg/aws-cdk-learner-lab)
- Giới thiệu đề tài, cấu trúc mã nguồn và cách chạy. [README.md](../README.md)
- Commit `dc77dc1` được tạo lúc 09:03:40 ngày 11/12/2026 (UTC+7) và chứa mã triển khai tuần 1. [Xem commit](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/dc77dc1b59dec3f598047dc8a900987fb7d419f0) · [Lịch sử commit](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commits/main/)
- Ảnh CloudFormation, tóm tắt trạng thái stack, kết quả kiểm tra tại máy và nhật ký kiểm thử API. [Minh chứng tuần 1](../evidence/week1/README.md)

```text
aws-cdk-learner-lab/
├── README.md
├── app/
│   ├── handler.py
│   └── test_handler.py
├── diagrams/
│   └── architecture.md
├── docs/
│   ├── deployment.md
│   ├── week1-design-notes.md
│   └── week1-report.md
├── evidence/
│   └── week1/
│       ├── README.md
│       ├── api-smoke-test.txt
│       ├── cloudformation-stacks.png
│       ├── local-checks.txt
│       └── stack-check.txt
├── iac/
│   ├── app.ts
│   ├── stack.ts
│   ├── stack.test.ts
│   └── templates/
│       ├── CdkLabFoundation.template.json
│       └── CdkLabApplication.template.json
└── scripts/
    └── lab.py
```

| Thư mục | Nội dung chính |
| --- | --- |
| [`iac/`](../iac/) | Mã CDK TypeScript, kiểm thử CDK và hai mẫu CloudFormation trong `iac/templates/`. |
| [`app/`](../app/) | Hàm Lambda xử lý ghi chú và kiểm thử Python. |
| [`scripts/`](../scripts/) | Script triển khai hai stack, xem trạng thái, kiểm thử API và dọn tài nguyên. |
| [`diagrams/`](../diagrams/) và [`docs/`](../docs/) | Sơ đồ hệ thống, hướng dẫn triển khai và báo cáo tiến độ. |
| [`evidence/week1/`](../evidence/week1/) | Ảnh CloudFormation và nhật ký kiểm thử API. |

## 2. KIẾN TRÚC VÀ MINH CHỨNG TUẦN 1

**Mục tiêu tuần 1.** Chốt sơ đồ, dựng hạ tầng nền, áp dụng thẻ tài nguyên và kiểm tra cách triển khai trong giới hạn quyền của Learner Lab. Thiết kế tách phần mạng và lưu tệp khỏi vòng đời ứng dụng ghi chú. [Ghi chú thiết kế và lý do chọn phương án](week1-design-notes.md)

**Stack nền.** Cấu hình một VPC, hai subnet cô lập ở hai vùng sẵn sàng, bảng định tuyến và bucket S3 riêng tư. Bucket chặn truy cập công khai, yêu cầu kết nối mã hóa và dùng SSE-S3. Gắn thẻ `Project` và `Owner` cho các tài nguyên hỗ trợ. [Mẫu stack nền](../iac/templates/CdkLabFoundation.template.json)

**Stack ứng dụng.** API Gateway xác thực yêu cầu bằng AWS IAM rồi gọi Lambda. Lambda chạy trong subnet cô lập, ghi và đọc ghi chú trong DynamoDB qua gateway endpoint. CloudWatch lưu log Lambda để theo dõi lỗi. [Sơ đồ kiến trúc](../diagrams/architecture.md) · [Mẫu stack ứng dụng](../iac/templates/CdkLabApplication.template.json)

**Triển khai trong Learner Lab.** CDK dùng `BootstraplessSynthesizer` để tạo hai mẫu JSON. CloudFormation dùng `LabRole` có sẵn. Triển khai stack nền trước, lấy `VpcId`, `SubnetIds` và `RouteTableIds`, rồi truyền các giá trị này sang stack ứng dụng. [Mã CDK](../iac/stack.ts) · [Hướng dẫn triển khai](deployment.md)

## 3. BẢNG TIẾN ĐỘ VÀ KẾT QUẢ KIỂM THỬ

| Mốc ghi nhận (UTC+7) | Công việc | Kết quả | Minh chứng |
| --- | --- | --- | --- |
| 11/12, 08:57:56 và 09:01:23 | Tạo stack nền tại `us-east-1`, kiểm tra `LabRole` và lấy kết quả đầu ra. | `CREATE_COMPLETE`. Đã ghi nhận VPC, subnet, bảng định tuyến và bucket S3. | [Ảnh CloudFormation](../evidence/week1/cloudformation-stacks.png) · [Kết quả kiểm tra stack](../evidence/week1/stack-check.txt) |
| 11/12, 09:01:39 và 09:07:36 | Tạo stack ứng dụng với thông số mạng của stack nền và đối chiếu lại hai stack. | `CREATE_COMPLETE`. Stack trả về `ApiUrl` và `TableName`. | [Kết quả kiểm tra stack](../evidence/week1/stack-check.txt) |
| 11/12, 09:03:40 | Lưu mã CDK, mã ứng dụng, bộ kiểm thử và mẫu CloudFormation vào Git. | Commit `dc77dc1` nằm trong kỳ báo cáo. | [Mã tại commit tuần 1](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/dc77dc1b59dec3f598047dc8a900987fb7d419f0) |
| 11/12 | Kiểm tra kiểu TypeScript, chạy bộ kiểm thử CDK và Python, tổng hợp mẫu. | 2/2 kiểm thử CDK và 4/4 kiểm thử Python đạt. | [Kết quả kiểm tra tại máy](../evidence/week1/local-checks.txt) |
| 11/12, 09:07:39 | Kiểm thử API trực tiếp trên AWS Learner Lab. | `/health`, ghi và đọc cùng một ghi chú trả `200`. Thiếu tiêu đề trả `400`, ghi chú chưa tồn tại trả `404`, thiếu chữ ký trả `403`. | [Nhật ký kiểm thử](../evidence/week1/api-smoke-test.txt) |

Các mốc trong bảng ghi thời điểm thao tác trên hệ thống. Thời lượng làm việc được khai riêng ở biểu mẫu của môn.

## 4. KẾ HOẠCH TUẦN 2

| Công việc dự kiến | Tiêu chí kiểm tra |
| --- | --- |
| Rà cấu hình API Gateway, Lambda và DynamoDB. | Xác định được route, hàm xử lý và bảng dữ liệu tương ứng. |
| Kiểm thử ghi mới, đọc lại và ghi đè cùng một mã ghi chú. | Nội dung trả về khớp giá trị được ghi gần nhất. |
| Bổ sung kiểm thử đầu vào sai và kiểm tra xác thực AWS IAM. | Mã HTTP phản ánh đúng từng trường hợp và phân biệt lỗi xác thực với lỗi dữ liệu. |
| Đối chiếu log Lambda và lưu kết quả kiểm thử. | Có nhật ký hoặc ảnh minh chứng, commit mã nguồn và báo cáo cho tuần 2. |

## 5. KHAI BÁO CÔNG CỤ HỖ TRỢ

Khai báo công cụ AI đã được điền ở biểu mẫu nộp báo cáo của môn.
