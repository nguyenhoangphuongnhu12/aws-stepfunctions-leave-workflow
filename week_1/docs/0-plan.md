# Kế hoạch & Phân công công việc – Tuần 1

- **Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)
- **Thời gian thực hiện:** 04/12/2026 – 11/12/2026
- **Mục tiêu:** Nghiên cứu dịch vụ, thiết kế kiến trúc, vẽ sơ đồ, thiết lập nền tảng (IAM `LabRole`, S3, DynamoDB, SNS) tại `us-east-1` và áp dụng thẻ (`Project`, `Owner`).
- **Định mức thời gian:** Tối thiểu 8 giờ / thành viên (Dự kiến phân bổ: 10 giờ / thành viên).

## 1. Bảng phân công nhiệm vụ chi tiết

| Giai đoạn & Dự kiến | Huỳnh Trương Tuyết Như (24110041)| Nguyễn Hoàng Phương Như (24110042) |
| :--- | :--- | :--- |
| **1. Nghiên cứu dịch vụ**<br>*(3h / người: 04 – 05/12)* | - Đọc tài liệu về Amazon DynamoDB (Partition Key, chế độ On-demand).<br>- Tìm hiểu AWS Lambda và Amazon API Gateway (cách nhận HTTP request và query parameters) và cơ chế phân quyền AWS IAM (LabRole). | - Đọc tài liệu về AWS Step Functions (cú pháp ASL: `Choice`, `Wait`, `Parallel`, `Retry/Catch`).<br>- Tìm hiểu cơ chế `.waitForTaskToken` và Amazon SNS. |
| **2. Thiết kế kiến trúc**<br>*(2h / người: 06 – 07/12)* | - **Làm chung (0.5h):** Cùng Phương Như chốt vùng triển khai `us-east-1`, quy ước đặt tên tài nguyên và 2 thẻ bắt buộc (`Project: LeaveWorkflow`, `Owner: 24110041_24110042`).<br>- **Cá nhân (1.5h):** Thiết kế lược đồ bảng DynamoDB `LeaveRequests` (các cột dữ liệu) và cấu trúc gói tin JSON truyền giữa các hàm Lambda. | - **Làm chung (0.5h):** Cùng Tuyết Như chốt vùng triển khai, tên tài nguyên và quy ước gắn thẻ.<br>- **Cá nhân (1.5h):** Thiết kế đặc tả luồng trạng thái (lập danh sách các State, điều kiện rẽ nhánh `Choice`, thời gian `Wait/Timeout` và kịch bản bắt lỗi `Catch`). |
| **3. Vẽ sơ đồ**<br>*(1h / người: 08/12)* | - Dựa trên bản thiết kế ở Giai đoạn 2, vẽ **Architecture Diagram** (sơ đồ kết nối tổng thể giữa `User ↔ API Gateway ↔ Step Functions ↔ Lambda ↔ DynamoDB và SNS`). | - Dựa trên bản thiết kế ở Giai đoạn 2, vẽ **Workflow Diagram** (sơ đồ luồng chi tiết bên trong Step Functions với đủ các nhánh `Choice`, `Wait`, `waitForTaskToken`, `Parallel`, `Retry/Catch`). |
| **4. Thiết lập nền tảng**<br>*(3h / người: 09/12)* | - Tạo bảng DynamoDB tên `LeaveRequests` (khóa chính `requestId` kiểu `String`, chế độ On-demand).<br>- Tạo 1 S3 Bucket (`leave-approval-artifacts-[mssv]`) để lưu code/template.<br>- Gắn đủ 2 tag `Project` và `Owner` cho DynamoDB và S3. | - Vào **IAM → Roles**, kiểm tra `LabRole` (không tạo role mới) và lưu lại chuỗi ARN.<br>- Tạo 2 SNS Topic: `ManagerApprovalTopic` và `EmployeeNotificationTopic`, đăng ký (`Subscribe`) bằng 2 email thật của nhóm và bấm *Confirm*.<br>- Gắn đủ 2 tag `Project` và `Owner` cho 2 SNS Topic. |
| **5. GitHub & Minh chứng**<br>*(1h / người: 10 – 11/12)* | - Tạo Git repository chung cho nhóm.<br>- Viết mục mô tả thiết kế dữ liệu và bảng DynamoDB vào tài liệu.<br>- Chụp ảnh minh chứng DynamoDB, S3 (thấy rõ Account ID, Region, giờ máy tính và tab Tags) + điền Worklog Tuần 1. | - Tạo cây thư mục chuẩn trên Git (`diagrams/`, `lambdas/`, `step-functions/`, `docs/`), đẩy 2 file ảnh sơ đồ lên.<br>- Viết mục đặc tả luồng và danh sách Tag vào tài liệu.<br>- Chụp ảnh minh chứng `LabRole` ARN, 2 SNS Topic đã *Confirmed* (kèm tab Tags) + điền Worklog Tuần 1. |

## 2. Kế hoạch tuần 2 *(Chưa triển khai)*

Tài liệu Kế hoạch tuần 2 *(gồm thứ tự triển khai dịch vụ Lambda, Step Functions, API Gateway; nội dung kiểm thử từng thành phần và bảng phân công thực hiện)* sẽ được cập nhật tại thư mục `week_2/` khi nhóm bắt đầu giai đoạn triển khai tiếp theo.
