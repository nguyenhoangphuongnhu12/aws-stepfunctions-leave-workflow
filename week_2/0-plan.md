# Kế hoạch & Phân công công việc - Tuần 2

- **Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)
- **Thời gian thực hiện:** 12/12/2026 – 17/12/2026
- **Sinh viên thực hiện:**
1. Huỳnh Trương Tuyết Như — MSSV: `24110041`
2. Nguyễn Hoàng Phương Như — MSSV: `24110042`
- **Mục tiêu:** Triển khai các tính năng cốt lõi trên AWS & Kiểm tra từng thành phần
- **Định mức thời gian:** Tối thiểu 8 giờ / thành viên (Dự kiến phân bổ: 10 giờ / thành viên).

---

## 1. Bảng phân công chi tiết

**Cách triển khai:** Hai thành viên dựng song song hệ thống đầy đủ trên tài khoản AWS Academy Learner Lab của mình (`590183819064` và `170159391325`). Bảng dưới phân công người phụ trách chính từng phần (viết mã nguồn, cấu hình, đẩy lên Git và chụp minh chứng phần mình phụ trách); người còn lại dùng chung mã nguồn trên Git để triển khai trọn bộ trên tài khoản riêng.

| Giai đoạn & Nhiệm vụ | Huỳnh Trương Tuyết Như (`24110041`)<br>*(Data & API Gateway)* | Nguyễn Hoàng Phương Như (`24110042`)<br>*(Step Functions & Thông báo)* |
| :--- | :--- | :--- |
| **0. Đồng bộ nền tảng Tuần 1 trên cả hai tài khoản**<br>*(0.5h/người: trước khi nối biến môi trường)* | Tài khoản `590183819064`: kiểm tra/bổ sung đủ `ManagerApprovalTopic`, `EmployeeNotificationTopic` (Tags, subscription `Confirmed`) và `LabRole` theo cấu hình Tuần 1. | Tài khoản `170159391325`: kiểm tra/bổ sung đủ bảng DynamoDB `LeaveRequests` (`requestId` kiểu `String`, `On-demand`, Tags) theo cấu hình Tuần 1. |
| **1. Lập trình & Deploy các hàm Lambda (Python `boto3`)**<br>*(3.5h/người: 12–13/12)* | Viết mã nguồn và triển khai 2 hàm Lambda (gắn `LabRole`, Tags, timeout `15s` và biến môi trường theo `docs/data-schema.md`, tạm điền `TEMP` cho `STATE_MACHINE_ARN`, đặt `TIMEOUT_SECONDS = 300`):<br>1. `SubmitLeaveFunction`: Kiểm tra dữ liệu đầu vào, sinh mã `requestId`, lưu bản ghi `PENDING` vào `LeaveRequests` (`PutItem` chống trùng mã) và gọi `StartExecution` với `name = requestId`, kèm số nguyên `timeoutSeconds` đọc từ `TIMEOUT_SECONDS`. Nếu `StartExecution` lỗi thì chuyển đơn sang `ERROR` và trả mã `500`.<br>2. `ProcessApprovalCallbackFunction`: Nhận `requestId`, `decision`, `taskToken` từ `GET /decision`, khóa đơn bằng `UpdateItem` có điều kiện (`#status = :pending AND taskToken = :token`, xóa rỗng `taskToken`, giữ `PENDING`) rồi gọi `SendTaskSuccess` trả đủ `decision`, `reviewerNote`, `updatedAt`. Lượt bấm lại hoặc sai token trả mã `409`. | Viết mã nguồn và triển khai 2 hàm Lambda (gắn `LabRole`, Tags, timeout `15s` và biến môi trường theo `docs/data-schema.md`, tạm điền `TEMP` cho `API_BASE_URL`):<br>1. `SendApprovalEmailFunction`: Nhận `taskToken` từ `.waitForTaskToken`, lưu `taskToken` vào `LeaveRequests` trước, sau đó mã hóa URL (`urllib.parse.quote(token, safe='')`) ghép liên kết duyệt từ `API_BASE_URL` và gửi qua SNS `ManagerApprovalTopic` (`MANAGER_TOPIC_ARN`).<br>2. `UpdateLeaveStatusFunction`: Cập nhật trạng thái cuối (`APPROVED` / `REJECTED` / `OVERDUE` / `ERROR`), `reviewerNote`, `updatedAt` lên DynamoDB và xóa rỗng `taskToken` (`""`). Riêng `ERROR` chỉ ghi khi đơn còn `PENDING`. |
| **2. Dựng API Gateway, Step Functions & Nối biến môi trường**<br>*(3h/người: 14–15/12)* | - Khởi tạo Amazon API Gateway `LeaveApprovalAPI` (`REST API`, `Lambda Proxy Integration`, gắn Tags) mở 2 tuyến:<br>&nbsp;&nbsp;• `POST /leaves` → `SubmitLeaveFunction`<br>&nbsp;&nbsp;• `GET /decision` → `ProcessApprovalCallbackFunction`<br>- Deploy API lên stage `prod`, lấy `API_BASE_URL` thật (gồm `/prod`, không có `/` ở cuối) cập nhật vào `SendApprovalEmailFunction`.<br>- Đối chiếu tên tài nguyên và biến môi trường với bảng 2.1, 2.2 của `docs/data-schema.md`. | - Khởi tạo Step Functions State Machine (`LeaveApprovalWorkflow`, `Standard Workflow`, gắn `LabRole` & Tags) với định nghĩa ASL gồm: `WaitBeforeNotify` (`Wait` 5s), `SendApprovalEmail` (`.waitForTaskToken` + `"TimeoutSecondsPath": "$.timeoutSeconds"`), `CheckDecision` (`Choice`), `PrepareApproved`/`PrepareRejected`/`PrepareOverdue`, `FinalizeRequest` (`Parallel` gồm `UpdateLeaveStatusFunction` và `NotifyEmployeeTask` gọi trực tiếp `sns:publish` tới `EmployeeNotificationTopic`), `WorkflowSucceeded`, cùng nhánh lỗi `MarkErrorStatus` → `SystemErrorFail` (`Retry` lỗi Lambda tạm thời; `Catch` `States.Timeout` → `PrepareOverdue` và `States.ALL` → `MarkErrorStatus`).<br>- Lấy `STATE_MACHINE_ARN` thật cập nhật vào `SubmitLeaveFunction`. |
| **3. Kiểm thử (Unit & E2E), Báo cáo & Minh chứng**<br>*(3h/người: 16–17/12)* | - Kiểm thử 2 hàm Lambda và 2 tuyến API bằng Postman/curl (gồm các ca `201`, thiếu dữ liệu `400`, sai token/bấm lại link `409`).<br>- Chạy kiểm thử E2E trên tài khoản `590183819064` cho kịch bản `OVERDUE` và nhánh lỗi `ERROR`.<br>- Đẩy mã nguồn 2 hàm Lambda lên `week_2/src/`, tải 19 ảnh minh chứng phần phụ trách (gồm cấu hình, ảnh/log chạy thử 2 hàm Lambda, API Gateway, SNS và kết quả test `201`/`400`/`409`, `OVERDUE`, `ERROR`) lên `week_2/evidence/`.<br>- Hoàn thiện phần mình phụ trách trong `week_2/docs/`, cập nhật `week_2/README.md` và `week_2/worklog-week-2.md`. | - Kiểm thử 2 hàm Lambda và chạy kiểm thử E2E trên tài khoản `170159391325` cho 2 kịch bản `APPROVED` và `REJECTED`.<br>- Đẩy mã nguồn 2 hàm Lambda và file định nghĩa ASL (`.asl.json`, giữ placeholder `<..._ARN>`) lên `week_2/src/`.<br>- Tải 23 ảnh minh chứng phần phụ trách (gồm cấu hình, ảnh/log chạy thử 2 hàm Lambda, DynamoDB, Step Functions và kết quả E2E `APPROVED`/`REJECTED`) lên `week_2/evidence/`.<br>- Hoàn thiện phần mình phụ trách trong `week_2/docs/`, cập nhật `week_2/README.md` và `week_2/worklog-week-2.md`. |

---

## 2. Điều kiện & Lưu ý trước khi chạy E2E

- **Cấu hình độc lập theo tài khoản:** Mỗi tài khoản (`590183819064` và `170159391325`) đảm bảo đủ 9 tài nguyên gắn Tags (`Project = LeaveWorkflow`, `Owner = 24110041_24110042`), dùng `LabRole`, 2 SNS Topic đã `Confirmed`, tăng timeout 4 hàm Lambda từ `3s` lên `15s`. Các biến môi trường (`MANAGER_TOPIC_ARN`, `STATE_MACHINE_ARN`, `API_BASE_URL`) và placeholder `<..._ARN>` trong `.asl.json` đều tự điền bằng ARN/URL của chính tài khoản mình khi deploy.
- **Giả lập kịch bản biên:** Test `OVERDUE` bằng cách tạm đổi `TIMEOUT_SECONDS = 60` trên `SubmitLeaveFunction` (chạy xong đổi lại `300`); test nhánh `ERROR` bằng cách tạm đổi `MANAGER_TOPIC_ARN` trên `SendApprovalEmailFunction` thành ARN không tồn tại (chạy xong khôi phục lại).
- **Quy tắc minh chứng:** Ảnh chụp AWS Console hiển thị rõ Account ID, Region `us-east-1`, đồng hồ hệ thống; che mờ `taskToken` trước khi đẩy lên `week_2/evidence/`. Tổng số ảnh minh chứng Tuần 2 là **41 ảnh** (19 ảnh của Tuyết Như + 22 ảnh của Phương Như).
- **Quy tắc ghép nối giữa các hàm:**
  - Mã HTTP: `201` (nhận đơn), `200` (ghi nhận quyết định), `400` (thiếu/sai dữ liệu hoặc `taskToken` rỗng), `409` (đơn đã xử lý, sai token hoặc quá hạn), `500` (lỗi DynamoDB hoặc Step Functions).
  - `ProcessApprovalCallbackFunction`: nếu `SendTaskSuccess` gặp lỗi tạm thời thì ghi lại `taskToken` cũ (khi đơn còn `PENDING`) trước khi trả `500`, để quản lý bấm lại được.
  - `reviewerNote` tự sinh: `Quan ly <managerEmail> da phe duyet qua email` hoặc `Quan ly <managerEmail> da tu choi qua email`.
  - `UpdateLeaveStatusFunction`: `APPROVED`, `REJECTED`, `OVERDUE` ghi không kèm điều kiện `PENDING` để `FinalizeRequest` thử lại được; `ERROR` không thỏa điều kiện thì bỏ qua, không báo lỗi.
- **Tài liệu đối chiếu:** Cấu trúc dữ liệu theo `docs/data-schema.md`; định nghĩa ASL và mẫu email theo `week_1/docs/2-architecture-and-data.md`. Chỗ nào tài liệu thiết kế Tuần 1 khác kế hoạch này thì theo kế hoạch Tuần 2 và `docs/data-schema.md`.

---

Tài liệu Kế hoạch tuần 3 gồm tích hợp, bảo mật, giám sát (CloudWatch) và bảng phân công thực hiện sẽ được cập nhật tại `week_3` khi nhóm bắt đầu giai đoạn triển khai tiếp theo.
