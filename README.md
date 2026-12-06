# Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

- **Mã học phần:** CLCO332779 — Cloud Computing (Đợt 2 – HK1 2026–2027)
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Thành viên nhóm:**
  1. **[Nguyễn Hoàng Phương Như]** — MSSV: `[24110042]`
  2. **[Huỳnh Trương Tuyết Như]** — MSSV: `[24110041]`
- **Môi trường triển khai:** AWS Academy Learner Lab — Region `us-east-1` (`LabRole`)

Mỗi tuần có thư mục riêng ở cấp repository để giảng viên theo dõi báo cáo tiến độ, mã nguồn, worklog và ảnh minh chứng. Nội dung báo cáo được trình bày bằng Markdown (`.md`) kèm liên kết trực tiếp tới các tệp và minh chứng tương ứng.

## Cấu trúc thư mục

| Thư mục / Tệp | Nội dung chính | Trạng thái |
| :--- | :--- | :---: |
| [`tuan_1/`](./tuan_1/) | **Tuần 1:** Nghiên cứu các dịch vụ, thiết kế kiến trúc, vẽ sơ đồ, thiết lập nền tảng (IAM `LabRole`, S3, DynamoDB, SNS), và áp dụng thẻ (`Project`, `Owner`); kèm worklog và ảnh Learner Lab tuần 1. | Đang thực hiện |
| `tuan_2/` | **Tuần 2:** Triển khai các tính năng cốt lõi trên AWS (Step Functions ASL, Lambda, API Gateway, DynamoDB, SNS) và kiểm tra từng thành phần; kèm mã nguồn và worklog tuần 2. | Kế hoạch |
| `tuan_3/` | **Tuần 3:** Tích hợp, bảo mật, giám sát (CloudWatch), và tự động hóa/IaC (nếu có); kèm kết quả kiểm thử luồng End-to-End và worklog tuần 3. | Kế hoạch |
| `tuan_4/` | **Tuần 4:** Kiểm tra tổng thể (đủ 3 kịch bản `Approve`, `Reject`, `Overdue`), tối ưu hóa chi phí, dọn dẹp tài nguyên, và viết báo cáo và bản demo (≤ 10 phút). | Kế hoạch |
| [`docs/`](./docs/) | Sơ đồ kiến trúc tổng thể, sơ đồ luồng xử lý (`workflow-diagram`), tài liệu phân tích và báo cáo tổng hợp. | Đang thực hiện |
| `src/` | Mã nguồn các hàm Lambda (`.py`), tệp định nghĩa State Machine (`statemachine.asl.json`) và dữ liệu mẫu kiểm thử. | Kế hoạch |

## Tiến độ đã xác minh

- **Tuần 1:** *[Cập nhật khi hoàn tất]* Thiết kế kiến trúc Serverless và luồng xử lý 3 nhánh (`Approve`, `Reject`, `Overdue`); kiểm tra quyền `LabRole` tại `us-east-1`; khởi tạo bảng DynamoDB (`LeaveRequests`), S3 Bucket và 2 SNS Topics kèm đầy đủ tag `Project` và `Owner`. Xem chi tiết tại [`tuan_1/worklog_tuan_1.md`](./tuan_1/worklog_tuan_1.md).
- **Tuần 2:** *Chưa triển khai.*
- **Tuần 3:** *Chưa triển khai.*
- **Tuần 4:** *Chưa triển khai.*

## Quy tắc ghi nhận Worklog & Sử dụng AI

- **Phân công & thời lượng:** Mỗi thành viên đảm bảo tối thiểu **8 giờ/tuần**, ghi nhận trung thực thời gian tự nghiên cứu, cấu hình và kiểm thử trên AWS Learner Lab; không tính thời gian thao tác của AI vào giờ làm việc của sinh viên.
- **Minh bạch công cụ AI:** Nhóm sử dụng AI (ChatGPT / Gemini) để tham khảo cấu trúc dự án, cú pháp AWS Step Functions (ASL) và khung mã nguồn Python Boto3. Toàn bộ hạ tầng, cấu hình dịch vụ và kịch bản kiểm thử đều do nhóm trực tiếp triển khai, chạy thực tế trên AWS Learner Lab và nắm rõ để giải trình khi vấn đáp.

## Lưu ý bảo mật & Quyền riêng tư

- Tuyệt đối không đưa `aws_access_key_id`, `aws_secret_access_key`, `aws_session_token`, URL presigned hoặc thông tin đăng nhập lên repository (đã chặn qua `.gitignore`).
- Ảnh chụp minh chứng từ AWS Console phải hiển thị rõ **Account ID, Region (`us-east-1`) và thời gian**, đồng thời **che địa chỉ email người nhận** trên các ảnh chụp SNS công khai.
