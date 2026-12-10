# Kế hoạch & Phân công công việc Tuần 2

- **Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)
- **Thời gian thực hiện:** 12/12/2026 – 17/12/2026
- **Sinh viên thực hiện:**
1. Huỳnh Trương Tuyết Như — MSSV: `24110041`
2. Nguyễn Hoàng Phương Như — MSSV: `24110042`
- **Mục tiêu:** Triển khai các tính năng cốt lõi trên AWS & Kiểm tra từng thành phần
- **Định mức thời gian:** Tối thiểu 8 giờ / thành viên (Dự kiến phân bổ: 10 giờ / thành viên).

---

## 1. Bảng phân công chi tiết

| Giai đoạn & Nhiệm vụ | Huỳnh Trương Tuyết Như (`24110041`)<br>*(Data & API Gateway)* | Nguyễn Hoàng Phương Như (`24110042`)<br>*(Step Functions & Thông báo)* |
| :--- | :--- | :--- |
| **1. Lập trình & Deploy các hàm Lambda (Python `boto3`)**<br>*(4h/người: 12–13/12)* | Viết mã nguồn và triển khai 2 hàm Lambda (gắn `LabRole`, Tags và biến môi trường theo `docs/data-schema.md`, tạm điền `TEMP` cho `STATE_MACHINE_ARN`):<br>1. `SubmitLeaveFunction`: Kiểm tra dữ liệu đầu vào, sinh mã `requestId`, lưu trạng thái `PENDING` vào `LeaveRequests` (`PutItem` chống trùng mã) và gọi `StartExecution` kèm trường số nguyên `timeoutSeconds`.<br>2. `ProcessApprovalCallbackFunction`: Nhận `requestId`, `decision`, `taskToken` từ `GET /decision`, đối chiếu trạng thái `PENDING` và `taskToken` hợp lệ trong DynamoDB rồi gọi `SendTaskSuccess`. | Viết mã nguồn và triển khai 2 hàm Lambda (gắn `LabRole`, Tags và biến môi trường theo `docs/data-schema.md`, tạm điền `TEMP` cho `API_BASE_URL`):<br>1. `SendApprovalEmailFunction`: Nhận `taskToken` từ `.waitForTaskToken`, lưu tạm `taskToken` vào `LeaveRequests`, mã hóa URL (`urllib.parse.quote`) ghép liên kết duyệt từ `API_BASE_URL` và gửi qua SNS `ManagerApprovalTopic` (`MANAGER_TOPIC_ARN`).<br>2. `UpdateLeaveStatusFunction`: Cập nhật trạng thái cuối (`APPROVED` / `REJECTED` / `OVERDUE`), `reviewerNote`, `updatedAt` lên DynamoDB và xóa rỗng `taskToken` (`""`). |
| **2. Dựng API Gateway, Step Functions & Nối biến môi trường**<br>*(3h/người: 14–15/12)* | - Khởi tạo Amazon API Gateway (`REST API`, gắn Tags) mở 2 tuyến giao tiếp:<br>&nbsp;&nbsp;• `POST /leaves`: Tiếp nhận đơn mới và kết nối tới `SubmitLeaveFunction`.<br>&nbsp;&nbsp;• `GET /decision`: Tiếp nhận phản hồi phê duyệt từ email và kết nối tới `ProcessApprovalCallbackFunction`.<br>- Deploy API lấy `API_BASE_URL` thật cập nhật vào biến môi trường cho `SendApprovalEmailFunction`. | - Khởi tạo Step Functions State Machine (`LeaveApprovalWorkflow`, `Standard Workflow`, gắn `LabRole` & Tags) với định nghĩa ASL gồm: `WaitBeforeNotify` (`Wait` 5 giây), `SendApprovalEmail` (`.waitForTaskToken` + `"TimeoutSecondsPath": "$.timeoutSeconds"`), `CheckDecision` (`Choice`), `PrepareApproved`/`PrepareRejected`/`PrepareOverdue`, `FinalizeRequest` (`Parallel` gồm `UpdateLeaveStatusFunction` và `NotifyEmployeeTask` gọi trực tiếp `sns:publish` tới `EmployeeNotificationTopic`), cùng `Retry/Catch` bắt `States.Timeout`.<br>- Lấy `STATE_MACHINE_ARN` thật cập nhật vào biến môi trường cho `SubmitLeaveFunction`. |
| **3. Kiểm thử (Unit & E2E), Đẩy Git & Minh chứng**<br>*(3h/người: 16–17/12)* | - Kiểm thử độc lập 2 hàm Lambda và 2 tuyến API (`POST /leaves`, `GET /decision`) bằng Postman / curl.<br>- Phối hợp chạy kiểm thử tích hợp đầu-cuối (End-to-End) trên hộp thư thật.<br>- Cập nhật tên tài nguyên chính thức vào bảng 2.1 và biến môi trường vào bảng 2.2 của `docs/data-schema.md`.<br>- Đẩy mã nguồn 2 hàm Lambda lên Git, chụp ảnh minh chứng và cập nhật `worklog-week-2.md`. | - Kiểm thử độc lập 2 hàm Lambda và chạy thử khung State Machine `LeaveApprovalWorkflow` cho 3 kịch bản (`APPROVED`, `REJECTED`, `OVERDUE`).<br>- Phối hợp chạy kiểm thử tích hợp đầu-cuối (End-to-End) cho cả 3 kịch bản.<br>- Đẩy mã nguồn 2 hàm Lambda và file định nghĩa ASL (`.asl.json`) lên Git.<br>- Chụp ảnh minh chứng và cập nhật `worklog-week-2.md`. |

---

Tài liệu Kế hoạch tuần 3 gồm tích hợp, bảo mật, giám sát (CloudWatch) và bảng phân công thực hiện sẽ được cập nhật tại thư mục `week_3/` khi nhóm bắt đầu giai đoạn triển khai tiếp theo.
