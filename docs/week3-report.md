# Báo cáo tiến độ tuần 3 — Đề tài 813

**Lê Trung Đông · MSSV 24110201 · Trưởng nhóm**  
**Hạn nộp 15:00 ngày 25/12/2026 (giờ Việt Nam)**

## 1. Công việc và kết quả

| Công việc | Kết quả đã kiểm tra |
| --- | --- |
| Rà mạng cho Lambda | Stack nền có hai subnet cô lập và không tạo NAT Gateway hay Internet Gateway. Lambda không có luật inbound. Egress giới hạn TCP 443, còn endpoint đi theo hai bảng định tuyến nhận từ stack nền. |
| Rà quyền LabRole và gateway endpoint | Mẫu dùng LabRole có sẵn, không sinh IAM Role mới. Ba API dùng AWS_IAM. Chính sách endpoint chỉ cho GetItem và PutItem trên ARN của bảng Notes. Principal của endpoint là ký tự đại diện, nên quyền thực tế còn phụ thuộc quyền IAM. Quyền LabRole trong tài khoản đợi kiểm tra trực tiếp trên AWS. |
| Kiểm tra CloudWatch Alarm | Kiểm thử CDK xác nhận tên metric Errors, thống kê Sum, ngưỡng từ 1 lỗi trong một chu kỳ 5 phút và dữ liệu thiếu được coi là không vi phạm. Alarm theo đúng tên hàm của stack. |
| Tự động kiểm chứng tích hợp | Bổ sung lệnh verify-week3 đọc role của stack và Lambda, kiểm tra cấu hình alarm đang triển khai, rồi chạy lại bộ 17 ca API và đối chiếu 14 log theo request ID. |
| Chạy lại các bước tại máy | TypeScript đạt, 3/3 kiểm thử CDK, 7/7 kiểm thử Python. CDK synth thành công cho cả hai stack. Nội dung hai mẫu vừa sinh khớp mẫu trong repo khi bỏ qua khác biệt xuống dòng. |

Mốc AWS đã có minh chứng là kết quả tuần 2. Lượt tuần 3 trên tài khoản Learner Lab cần một phiên AWS hợp lệ để ghi trạng thái alarm, kết quả API và CloudWatch theo thời điểm mới.

## 2. Tra lỗi theo mã yêu cầu

1. Lấy X-Notes-Request-Id từ header phản hồi. Với 403 không có header này, kiểm tra hạn phiên, chữ ký SigV4 và quyền execute-api:Invoke trước.
2. Tìm mã trong CloudWatch Logs, log group /aws/lambda/cdk-lab-813-application-api. So đường dẫn, mã HTTP và thời điểm với yêu cầu đã gửi. Không dán nội dung ghi chú hay thông tin xác thực vào log.
3. Khi GET /health trả 200 nhưng ghi hoặc đọc lỗi, kiểm tra bảng Notes, bảng định tuyến, gateway endpoint và quyền truy cập bảng của LabRole.
4. HTTP 400 hoặc 404 do Lambda trả theo logic ứng dụng không tự tăng metric Lambda Errors. Khi kiểm tra alarm, xem metric và trạng thái alarm riêng. Script kiểm tra cấu hình và in trạng thái hiện tại.

## 3. Khung giờ dự kiến ngày 25/12 (UTC+7)

| Khung giờ | Đầu việc |
| --- | --- |
| 13:00–13:30 | Đối chiếu nhận xét, rà mạng và quyền, chạy test và sinh mẫu. |
| 13:30–14:20 | Kiểm tra stack, Lambda, alarm và chạy lại các ca API trên Learner Lab nếu phiên AWS sẵn sàng. |
| 14:20–14:50 | Rà minh chứng, link commit, nội dung báo cáo và khai báo AI. |
| 14:50–15:00 | Dự phòng để kiểm tra lại nội dung khi dán lên website. |

Số giờ cá nhân thực tế: [điền số giờ đã thực hiện trong tuần].

## 4. Mã nguồn và minh chứng

- [Mã nguồn và báo cáo tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/week-3)
- [Kiểm thử hạ tầng](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-3/iac/stack.test.ts)
- [Lệnh kiểm chứng tuần 3](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/blob/week-3/scripts/lab.py)
- [Minh chứng AWS tuần 2 để đối chiếu](https://github.com/trungdong9919-svg/aws-cdk-learner-lab/tree/bb04bcb34ba54112347d7a17482c7a2dfedd0acd/evidence/week2)

## 5. Khai báo sử dụng AI

OpenAI Codex (GPT-6) hỗ trợ đọc nhận xét, bổ sung kiểm thử CDK, viết lệnh kiểm chứng cấu hình AWS, chạy kiểm thử cục bộ và soạn báo cáo tuần 3.

## 6. Kế hoạch tuần 4

Hoàn tất kiểm thử tổng thể và minh chứng trên AWS, rà chi phí và ghi lại tài nguyên cần giữ cho demo. Chốt báo cáo, quay demo và dọn tài nguyên theo thứ tự stack ứng dụng rồi stack nền.
