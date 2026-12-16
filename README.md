# Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

- **Mã học phần:** CLCO332779 - Cloud Computing (Đợt 2 - HK1 2026-2027)
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **Thành viên nhóm:**
  1. **Nguyễn Hoàng Phương Như** - MSSV: `24110042`
  2. **Huỳnh Trương Tuyết Như** - MSSV: `24110041`
- **Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (`LabRole`)

Mỗi tuần có thư mục riêng ở cấp repository để giảng viên theo dõi báo cáo tiến độ, mã nguồn, worklog và ảnh minh chứng. Nội dung báo cáo được trình bày bằng Markdown (`.md`) kèm liên kết trực tiếp tới các tệp và minh chứng tương ứng.

## Cấu trúc thư mục

| Thư mục / Tệp | Nội dung chính | Trạng thái |
| :--- | :--- | :---: |
| [`docs/`](docs/) | Quy ước môi trường (`us-east-1`, `LabRole`, `Tags`) và lược đồ dữ liệu dùng chung (`data-schema.md`). | Hoàn thành |
| [`week_1/`](./week_1/) | **Tuần 1:** Nghiên cứu các dịch vụ, thiết kế kiến trúc, vẽ sơ đồ, thiết lập nền tảng (IAM `LabRole`, DynamoDB, SNS) và áp dụng thẻ (`Project`, `Owner`), kèm worklog và ảnh Learner Lab tuần 1. | Hoàn thành |
| [`week_2/`](./week_2/) | **Tuần 2:** Triển khai các tính năng cốt lõi trên AWS (Step Functions ASL, Lambda, API Gateway, DynamoDB, SNS) và kiểm tra từng thành phần, kèm mã nguồn và worklog tuần 2. | Kế hoạch |
| `week_3/` | **Tuần 3:** Tích hợp, bảo mật, giám sát (CloudWatch), và tự động hóa/IaC (nếu có), kèm kết quả kiểm thử luồng End-to-End và worklog tuần 3. | Kế hoạch |
| `week_4/` | **Tuần 4:** Kiểm tra tổng thể (đủ 3 kịch bản `Approve`, `Reject`, `Overdue`), tối ưu hóa chi phí, dọn dẹp tài nguyên, viết báo cáo và bản demo (≤ 10 phút), kèm worklog tuần 4. | Kế hoạch |

## Tiến độ đã xác minh

- **Tuần 1:** Thiết kế kiến trúc Serverless và luồng xử lý 3 nhánh (`Approve`, `Reject`, `Overdue`); kiểm tra quyền `LabRole` tại `us-east-1`, khởi tạo bảng DynamoDB (`LeaveRequests`) và 2 SNS Topics kèm đầy đủ tag `Project` và `Owner`. Xem chi tiết tại [`week_1/worklog-week-1.md`](./week_1/worklog-week-1.md).
- **Tuần 2:** *Đang triển khai* Viết 4 hàm Lambda (`boto3`), dựng State Machine `LeaveApprovalWorkflow` và API Gateway `LeaveApprovalAPI`, chạy thử từng hàm, kiểm thử 3 nhánh `Approve`, `Reject`, `Overdue` và nhánh lỗi `ERROR`, kèm ảnh minh chứng. Xem chi tiết tại [`week_2/worklog-week-2.md`](./week_2/worklog-week-2.md).
- **Tuần 3:** *Chưa triển khai.*
- **Tuần 4:** *Chưa triển khai.*
