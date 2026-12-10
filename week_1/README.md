# Tuần 1 — Nghiên cứu dịch vụ AWS, thiết kế kiến trúc và khởi tạo tài nguyên nền tảng

**Thời gian thực hiện:** 06/12/2026 – 10/12/2026

**Nhóm thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Môi trường triển khai:** AWS Academy Learner Lab  

**Region:** `us-east-1`

**Tags:** `Project: LeaveWorkflow` | `Owner: 24110041_24110042`

## 1. Mục tiêu Tuần 1

- Nghiên cứu cơ sở lý thuyết, nguyên lý hoạt động và các thông số kỹ thuật cốt lõi của 6 dịch vụ AWS trong kiến trúc Serverless: **DynamoDB, Lambda, API Gateway, Step Functions, SNS và IAM**.
- Phân tích và chốt phương án thiết kế kiến trúc tổng thể, luồng điều phối phê duyệt đơn nghỉ phép (hỗ trợ cơ chế `.waitForTaskToken` và xử lý quá hạn) cùng mô hình dữ liệu NoSQL.
- Khảo sát quyền hạn vai trò chuẩn `LabRole` và kiểm tra hạn mức thực thi thực tế trên tài khoản AWS Academy Learner Lab.
- Khởi tạo hạ tầng thông báo bất đồng bộ Amazon SNS (`ManagerApprovalTopic` và `EmployeeNotificationTopic`), gắn đầy đủ thẻ định danh và xác nhận đăng ký email thật của nhóm.
- Khởi tạo bảng cơ sở dữ liệu Amazon DynamoDB (`LeaveRequests`, khóa chính `requestId`, chế độ `On-demand`), gắn đầy đủ thẻ định danh và xác minh môi trường qua AWS CloudShell.

## 2. Danh sách tài nguyên & thông số đã khởi tạo trên AWS

| Thành phần / Dịch vụ | Tên định danh | Chuỗi ARN / Giá trị thông số | Ghi chú cấu hình |
| :--- | :--- | :--- | :--- |
| **AWS Account & Region** | Learner Lab | Account ID: `170159391325` \| Region: `us-east-1` | Môi trường thực hành chuẩn của học phần |
| **IAM Role** | `LabRole` | `arn:aws:iam::170159391325:role/LabRole` | Dùng chung cho Lambda và Step Functions (tuân thủ giới hạn Learner Lab) |
| **SNS Topic (Quản lý)** | `ManagerApprovalTopic` | `arn:aws:sns:us-east-1:170159391325:ManagerApprovalTopic` | Loại `Standard`, gửi email kèm liên kết duyệt (`Approve` / `Reject`) |
| **SNS Topic (Nhân viên)** | `EmployeeNotificationTopic` | `arn:aws:sns:us-east-1:170159391325:EmployeeNotificationTopic` | Loại `Standard`, gửi thông báo kết quả duyệt đơn qua email |
| **SNS Subscriptions** | Email nhóm (2 địa chỉ) | Trạng thái: `Confirmed` | Đã xác nhận qua liên kết `AWS Notifications` cho cả 2 Topic |
| **AWS Lambda Quota** | `Concurrent executions` | `400` lượt thực thi đồng thời | Kiểm tra thực tế tại Service Quotas (mức mặc định AWS là `1,000`) |
| **AWS Account (Tuyết Như)** | Learner Lab (`24110041`) | Account ID: `590183819064` \| Region: `us-east-1` | Môi trường thực hành song song & khởi tạo DynamoDB |
| **DynamoDB Table** | `LeaveRequests` | `arn:aws:dynamodb:us-east-1:590183819064:table/LeaveRequests` | Partition key: `requestId` (`String`), chế độ `On-demand`, trạng thái `Active` |

## 3. Kết quả hoàn thành & Minh chứng

- [x] **Tài liệu nghiên cứu dịch vụ ([docs/1-services-research.md](./docs/1-services-research.md)):** Hoàn thiện lý thuyết và phân tích lựa chọn áp dụng cho DynamoDB (`On-demand`), Lambda (`Python/boto3`), API Gateway (`REST API`), IAM (`LabRole`), Step Functions (`Standard Workflow` + `.waitForTaskToken`) và SNS (`Standard Topic` + A2P Email).
- [x] **Tài liệu kiến trúc & dữ liệu ([docs/2-architecture-and-data.md](./docs/2-architecture-and-data.md)):** Hoàn thiện sơ đồ luồng xử lý, định nghĩa trạng thái đơn nghỉ phép và cấu trúc bảng DynamoDB.
- [x] **Khảo sát IAM ([evidence/iam-labrole.png](./evidence/iam-labrole.png)):** Xác nhận `LabRole` hoạt động hợp lệ và lưu trữ ARN phục vụ cấu hình Tuần 2.
- [x] **Khởi tạo SNS Topics ([evidence/sns-topics.png](./evidence/sns-topics.png)):** Tạo thành công `ManagerApprovalTopic` và `EmployeeNotificationTopic`.
- [x] **Gắn thẻ `ManagerApprovalTopic` ([evidence/manager-approval-topics-tags.png](./evidence/manager-approval-topics-tags.png)):** Xác nhận đủ 2 thẻ `Project: LeaveWorkflow` và `Owner: 24110041_24110042` trong tab Tags.
- [x] **Gắn thẻ `EmployeeNotificationTopic` ([evidence/employee-notification-topic-tags.png](./evidence/employee-notification-topic-tags.png)):** Xác nhận đủ 2 thẻ `Project: LeaveWorkflow` và `Owner: 24110041_24110042` trong tab Tags.
- [x] **Xác nhận Subscriptions ([evidence/sns-subscriptions-confirmed.png](./evidence/sns-subscriptions-confirmed.png)):** Hoàn tất đăng ký và xác nhận trạng thái `Confirmed` cho cả 2 email thật của nhóm.
- [x] **Khởi tạo bảng DynamoDB `LeaveRequests` ([evidence/dynamodb-leaverequests-overview.png](./evidence/dynamodb-leaverequests-overview.png)):** Tạo thành công bảng `LeaveRequests` trạng thái `Active`, khóa chính `requestId` (`String`), chế độ `On-demand`.
- [x] **Gắn thẻ `LeaveRequests` ([evidence/dynamodb-leaverequests-tags.png](./evidence/dynamodb-leaverequests-tags.png)):** Xác nhận đủ 2 thẻ `Project: LeaveWorkflow` và `Owner: 24110041_24110042` trong tab Tags.
- [x] **Xác minh môi trường qua AWS CloudShell ([evidence/cloudshell-verification.png](./evidence/cloudshell-verification.png)):** Đối chiếu Account ID `590183819064`, vùng `us-east-1` và thông số bảng `LeaveRequests` bằng AWS CLI.

## 4. Phân công và nhật ký công việc — Tuần 1
Tổng hợp phân công nhiệm vụ của hai thành viên (`24110041` và `24110042`), các mốc thực hiện trên AWS/Git, tổng thời gian làm việc (`10 giờ/người`) và phần ghi nhận công cụ AI hỗ trợ. Xem chi tiết tại [Phân công và nhật ký công việc Tuần 1](./worklog-week-1.md).

## 5. Kế hoạch triển khai Tuần 2
Xem lộ trình lập trình các hàm Lambda, dựng Step Functions ASL và cấu hình API Gateway tại [Kế hoạch triển khai Tuần 2](../week_2/0-plan.md).
