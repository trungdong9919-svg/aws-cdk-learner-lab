# BÁO CÁO TIẾN ĐỘ TUẦN 2

- **Đề tài 813** — AWS CDK in a Restricted-Permission Environment: synth and Deploy via CloudFormation
- **Môn học** — Cloud Computing, đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn** — Huỳnh Xuân Phụng
- **Ngày triển khai và kiểm thử** — 18/12/2026, giờ Việt Nam (UTC+7)

| Họ và tên | MSSV | Vai trò |
| --- | --- | --- |
| Lê Trung Đông | 24110201 | Trưởng nhóm, phụ trách đề tài và rà soát kết quả tuần 2 |

**Số giờ làm thực tế của sinh viên** — … giờ (điền trước khi gửi báo cáo).

## 1. Mã nguồn và minh chứng

- [Repository GitHub](https://github.com/trungdong9919-svg/aws-cdk-learner-lab) · [README tuần 2](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-2#readme).
- [Commit mã nguồn tuần 2 `b15d891`](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commit/b15d891713a790b0f3621144543b90e222336ca7).
- [Mã Lambda](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/app/handler.py) · [Script triển khai và kiểm thử](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/scripts/lab.py) · [Mẫu CloudFormation](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/iac/templates/CdkLabApplication.template.json) · [Sơ đồ kiến trúc](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/diagrams/architecture.md).
- [Minh chứng tuần 2](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-2/evidence/week2) gồm ảnh CloudFormation, ảnh CloudWatch và nhật ký kiểm thử.

## 2. Công việc đã thực hiện

Tuần 2 kiểm tra các chức năng chính của API ghi chú trên AWS Learner Lab. Luồng xử lý đi qua API Gateway, Lambda và DynamoDB. API Gateway kiểm tra chữ ký SigV4 và quyền gọi API trước khi chuyển yêu cầu vào Lambda. Lambda kiểm tra mã ghi chú và dữ liệu đầu vào, sau đó đọc hoặc ghi bảng DynamoDB qua gateway endpoint.

| Mốc thực hiện (18/12, UTC+7) | Công việc | Kết quả |
| --- | --- | --- |
| Trước khi triển khai | Kiểm tra TypeScript, kiểm thử CDK và Python, tổng hợp hai mẫu CloudFormation. | TypeScript đạt, CDK 2/2, Python 7/7 và CDK synth thành công. |
| 07:03 | Kiểm tra hai stack và cập nhật stack ứng dụng tại `us-east-1` bằng `LabRole`. | Stack nền `CREATE_COMPLETE`, stack ứng dụng `UPDATE_COMPLETE`. Giữ bảng dữ liệu và API đang dùng từ tuần 1. |
| 07:04 | Chạy bộ kiểm thử trên API của stack ứng dụng. | 17/17 ca đạt, gồm ghi mới, đọc, ghi đè, đầu vào sai, ghi chú chưa có và cả ba route khi thiếu chữ ký. |
| 07:04 | Đối chiếu phản hồi HTTP với log CloudWatch. | Khớp 14/14 mã yêu cầu Lambda với route và mã HTTP tương ứng. |

[Ảnh trạng thái stack](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/evidence/week2/cloudformation-update.png) · [Ảnh log Lambda](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/evidence/week2/lambda-logs.png) · [Nhật ký chạy trên AWS](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-2/evidence/week2/aws-verification.txt)

## 3. Kết quả kiểm thử API và Lambda

| Tình huống | Kết quả quan sát |
| --- | --- |
| `GET /health` có chữ ký | `200`, trả trạng thái `ok`. |
| Đọc mã ghi chú mới trước khi tạo | `404`, trả lỗi ghi chú chưa tồn tại. |
| Ghi mới, đọc, ghi đè rồi đọc lại cùng mã | Bốn phản hồi `200`. Nội dung cuối khớp bản cập nhật, kể cả chữ tiếng Việt. |
| Thiếu tiêu đề, tiêu đề trắng hoặc dài quá giới hạn, JSON sai cấu trúc, sai kiểu nội dung, nội dung vượt giới hạn và mã ghi chú sai | Bảy ca trả `400`. Đọc lại sau các lần ghi sai vẫn trả bản cập nhật đã lưu. |
| Không ký `GET /health`, `GET /notes/{id}` và `PUT /notes/{id}` | Cả ba trả `403` từ API Gateway và không có mã yêu cầu do Lambda trả về. |
| CloudWatch Logs | Có 14 bản ghi tương ứng với 14 yêu cầu đã đến được Lambda. Các bản ghi chứa mã yêu cầu, route và mã trạng thái. |

Mỗi phản hồi từ Lambda có mã `X-Notes-Request-Id`. Script dùng mã này để tìm đúng dòng log trong `/aws/lambda/cdk-lab-813-application-api`. Ví dụ, ca gửi JSON sai trả `400` và khớp với log `PUT /notes/{id}` có mã `4ad1489a-a627-44f2-aeee-6e5e66868c4d`. Nhật ký chỉ ghi thông tin cần đối chiếu, không ghi nội dung ghi chú hoặc thông tin xác thực.

## 4. Vấn đề gặp phải và kế hoạch tuần 3

Python từ MSYS2 trên máy gặp lỗi xác minh chứng chỉ TLS khi gọi endpoint API. Chuyển sang Python bản Windows để chạy lại với xác minh chứng chỉ bật. Stack ứng dụng đã ở `UPDATE_COMPLETE` trước khi chạy lại, nên chỉ cần chạy kiểm thử.

Tuần 3 sẽ rà cấu hình mạng, phân quyền `LabRole` và chính sách gateway endpoint. Tiếp tục kiểm tra CloudWatch Alarm cho lỗi Lambda, ghi quy trình chẩn đoán lỗi theo mã yêu cầu và rà chi phí cũng như tài nguyên cần giữ cho buổi demo.

## 5. Khai báo công cụ hỗ trợ

OpenAI Codex hỗ trợ chỉnh mã Lambda và bộ kiểm thử, chạy triển khai và kiểm chứng trên Learner Lab, chụp minh chứng và soạn báo cáo. Số giờ trong báo cáo là thời gian tham gia thực tế do sinh viên xác nhận.
