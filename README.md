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
| [`docs/`](docs/) | Quy ước môi trường (`us-east-1`, `LabRole`, `Tags`) và lược đồ dữ liệu dùng chung ([`data-schema.md`](./docs/data-schema.md)). | Hoàn thành |
| [`week_1/`](./week_1/) | **Tuần 1:** Nghiên cứu các dịch vụ, thiết kế kiến trúc, vẽ sơ đồ, thiết lập nền tảng (IAM `LabRole`, DynamoDB, SNS) và áp dụng thẻ (`Project`, `Owner`), kèm worklog và ảnh Learner Lab tuần 1. | Hoàn thành |
| [`week_2/`](./week_2/) | **Tuần 2:** Triển khai các tính năng cốt lõi trên AWS (Step Functions ASL, Lambda, API Gateway, DynamoDB, SNS) và kiểm tra từng thành phần, kèm mã nguồn và worklog tuần 2. | Hoàn thành |
| [`week_3/`](./week_3/) | **Tuần 3:** Tích hợp, bảo mật, giám sát (CloudWatch), và tự động hóa/IaC (nếu có), kèm kết quả kiểm thử luồng End-to-End và worklog tuần 3. | Hoàn thành |
| [`week_4/`](./week_4/) | **Tuần 4:** Kiểm tra tổng thể (đủ 3 kịch bản `Approve`, `Reject`, `Overdue`), tối ưu hóa chi phí, dọn dẹp tài nguyên, viết báo cáo và bản demo (≤ 10 phút), kèm worklog tuần 4. | Hoàn thành |

## Tiến độ đã xác minh

- **Tuần 1:** Thiết kế kiến trúc Serverless và luồng xử lý 3 nhánh (`Approve`, `Reject`, `Overdue`), kiểm tra quyền `LabRole` tại `us-east-1`, khởi tạo bảng DynamoDB (`LeaveRequests`) và 2 SNS Topics kèm đầy đủ tag `Project` và `Owner`. Xem chi tiết tại [`week_1/worklog-week-1.md`](./week_1/worklog-week-1.md).
- **Tuần 2:** Viết 4 hàm Lambda (`boto3`), dựng State Machine `LeaveApprovalWorkflow` và API Gateway `LeaveApprovalAPI` trên cả hai tài khoản, chạy thử từng hàm, kiểm thử API (`201`, `400`, `409`) và E2E đủ 3 nhánh `Approve`, `Reject`, `Overdue` cùng nhánh lỗi `ERROR` (20/20 ca đạt), kèm 48 ảnh minh chứng. Xem chi tiết tại [`week_2/worklog-week-2.md`](./week_2/worklog-week-2.md).
- **Tuần 3:** Bật Request Validator cho 2 tuyến API, Throttling `Rate 10` / `Burst 20` cho stage `prod`, PITR cho bảng `LeaveRequests`, rà soát log của 4 hàm Lambda để không ghi `taskToken`. Dựng giám sát bằng CloudWatch gồm access logs của API, Logging của State Machine, retention 7 ngày, 2 truy vấn Logs Insights, 3 Alarm gửi về `LeaveWorkflowAlertTopic` và Dashboard `LeaveWorkflowDashboard`. Kiểm thử tích hợp sau khi bật bảo mật (7/7 ca đạt), kích hoạt thử đủ 3 Alarm rồi khôi phục, đóng 3 tồn đọng của Tuần 2, kèm 68 ảnh minh chứng. Phần IaC chưa thực hiện. Xem chi tiết tại [`week_3/worklog-week-3.md`](./week_3/worklog-week-3.md).
- **Tuần 4:** Đồng bộ cấu hình Tuần 3 trên cả hai tài khoản, kiểm thử lại đủ 3 kịch bản `APPROVED`, `REJECTED`, `OVERDUE` cùng nhánh `ERROR` và lượt bấm cùng lúc (8/8 ca đạt), lập bảng chi phí và đề xuất tối ưu, quay video demo `9:43`, viết báo cáo cuối, rồi dọn dẹp tài nguyên trên cả hai tài khoản (chi phí cuối `$0.8` và `$0.1` trên `$50`). Cả nhóm có 78 ảnh minh chứng. Xem kế hoạch tại [`week_4/0-plan.md`](./week_4/0-plan.md) và tổng quan tại [`week_4/README.md`](./week_4/README.md). Video demo: [https://youtu.be/K26nf0jfUkI](https://youtu.be/K26nf0jfUkI).
