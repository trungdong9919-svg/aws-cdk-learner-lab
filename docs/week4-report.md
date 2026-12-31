# BÁO CÁO TIẾN ĐỘ TUẦN 4

- **Đề tài 813** — AWS CDK in a Restricted-Permission Environment: synth and Deploy via CloudFormation
- **Môn học** — Điện toán đám mây, đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn** — Huỳnh Xuân Phụng

| Họ và tên | MSSV | Vai trò | Giờ làm cá nhân |
| --- | --- | --- | ---: |
| Lê Trung Đông | 24110201 | Trưởng nhóm, phụ trách đề tài và trình bày demo | 8 giờ |

## 1. Mã nguồn và kết quả

- [Mã nguồn nhánh tuần 4](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-4) · [Lịch sử commit tuần 4](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/commits/week-4/) · [Sơ đồ kiến trúc](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/diagrams/architecture.md).
- [Hai mẫu CloudFormation](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-4/iac/templates) · [Nhật ký kiểm tra tuần 4](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/local-checks.txt) · [Kết quả AWS đã được đối chiếu ở tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week3/aws-verification.txt).

## 2. Kiểm thử tổng thể

| Hạng mục | Kết quả | Minh chứng |
| --- | --- | --- |
| Kiểm tra kiểu và kiểm thử tại máy | TypeScript đạt, CDK **3/3**, Python **7/7**. | [Nhật ký tuần 4](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/local-checks.txt) |
| Tổng hợp mẫu | Sinh đủ hai mẫu. Nội dung JSON khớp với hai mẫu trong repo. | [Nhật ký tuần 4](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/local-checks.txt) |
| Kiểm thử lại trên Learner Lab | Ngày 31/12, lần chạy tại `us-east-1` xác nhận stack nền `CREATE_COMPLETE` và stack ứng dụng `UPDATE_COMPLETE`, cả hai dùng LabRole. Đạt **17/17** ca API và **14/14** log Lambda khớp. Alarm ở trạng thái OK. | [Nhật ký AWS tuần 4](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/aws-verification.txt) |
| Rà tài nguyên trước khi dọn | Bổ sung lệnh `inventory` để lấy danh sách tài nguyên thuộc đúng hai stack. Lệnh `cleanup` kiểm tra thẻ của cả hai stack và trạng thái bucket trước khi xóa. Kiểm tra mô phỏng xác nhận script dừng khi sai Owner hoặc bucket chưa trống, và xóa theo đúng thứ tự khi hợp lệ. | [Script](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/scripts/lab.py) · [Kiểm tra mô phỏng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/cleanup-guards.txt) |

API dùng IAM cho ba đường dẫn. Các ca 403 không ký bị chặn ở API Gateway trước khi tới Lambda. Lỗi 400 hoặc 404 do mã ứng dụng trả về không làm tăng metric Lambda Errors. Alarm được đối chiếu cấu hình và trạng thái trong lần chạy tuần 3.

## 3. Chi phí và quy trình dọn

Thiết kế giữ VPC cô lập, không dùng NAT Gateway hoặc EC2 chạy thường trực. Lambda dùng 128 MB, DynamoDB dùng chế độ theo yêu cầu, log Lambda giữ 7 ngày và API có giới hạn lưu lượng mặc định 5 yêu cầu/giây với burst 10. Bucket S3 chặn truy cập công khai và hủy multipart upload dang dở sau một ngày.

**Chi phí ghi nhận trước khi dọn:** Learner Lab hiển thị **0,10 USD đã dùng trên ngân sách 50 USD** trong phiên kiểm tra ngày 31/12/2026. Đây là số tổng của tài khoản lab tại thời điểm xem. Chi phí cuối đợt sẽ cập nhật theo số hiển thị sau khi quay và dọn tài nguyên.

Trước khi dọn, lưu kết quả API, log, ảnh hai stack và danh sách tài nguyên. Quay demo trước để còn môi trường chạy. Sau đó sao lưu hoặc làm trống bucket nếu có dữ liệu cần giữ, xóa stack ứng dụng trước rồi xóa stack nền. Sau khi xóa, kiểm tra lại hai tên stack. [Hướng dẫn triển khai](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/docs/deployment.md)

## 4. Nhật ký công việc tuần 4

Tổng thời gian làm cá nhân trong tuần là **8 giờ**. Số giờ từng dòng là ước tính phân bổ theo đầu việc.

| Đầu việc | Giờ ước tính | Minh chứng |
| --- | ---: | --- |
| Rà mã CDK, chạy kiểm thử CDK và Python tại máy, sinh và đối chiếu hai mẫu CloudFormation | 2,0 | [Nhật ký máy](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/local-checks.txt) |
| Kiểm thử lại trên Learner Lab, kiểm tra hai stack và đối chiếu phản hồi API với log Lambda | 2,5 | [Nhật ký AWS](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/aws-verification.txt) |
| Đối chiếu mức sử dụng ngân sách, kiểm kê tài nguyên và kiểm tra quy trình dọn stack | 2,0 | [Lệnh inventory và cleanup](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/scripts/lab.py) · [Kiểm tra mô phỏng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/evidence/week4/cleanup-guards.txt) |
| Hoàn thiện báo cáo, sắp xếp minh chứng và chuẩn bị nội dung trình bày | 1,5 | [Tổng kết Phase 1](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-4/docs/final-report.md) |

## 5. Khai báo sử dụng AI

Sử dụng **ChatGPT (OpenAI Codex, GPT-6)** để hỗ trợ rà mã, cập nhật script kiểm kê và dọn stack, chạy kiểm tra tại máy và trên Learner Lab, soạn báo cáo và kịch bản. Khi nộp, chọn **Có** ở ô sử dụng AI và nhập tên công cụ cùng phạm vi hỗ trợ như trên.
