# Tuần 2 — Triển khai tính năng cốt lõi trên AWS & Kiểm tra từng thành phần

**Thời gian thực hiện:** 15/12/2026 – 18/12/2026

**Nhóm thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Môi trường triển khai:** AWS Academy Learner Lab (2 tài khoản `590183819064` và `170159391325`)

**Region:** `us-east-1`

**Tags:** `Project: LeaveWorkflow` | `Owner: 24110041_24110042`

## 1. Mục tiêu Tuần 2

- Lập trình và triển khai 4 hàm AWS Lambda bằng Python `boto3`: `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction`, `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction`.
- Dựng State Machine `LeaveApprovalWorkflow` (`Standard Workflow`) với `.waitForTaskToken`, `Wait`, `Choice`, `Parallel`, `Retry/Catch` và nhánh quá hạn `States.Timeout`.
- Dựng REST API `LeaveApprovalAPI` gồm 2 tuyến `POST /leaves` và `GET /decision`, deploy lên stage `prod`.
- Nối biến môi trường giữa các thành phần, gắn đủ Tags và dùng `LabRole` cho mọi tài nguyên trên cả hai tài khoản.
- Kiểm thử từng hàm Lambda, các mã phản hồi API (`201`, `400`, `409`) và chạy E2E đủ 3 kịch bản `APPROVED`, `REJECTED`, `OVERDUE` cùng nhánh lỗi `ERROR`.

## 2. Danh sách tài nguyên đã triển khai

| Dịch vụ | Tên tài nguyên | Cấu hình chính | Người phụ trách chính |
| :--- | :--- | :--- | :--- |
| **AWS Lambda** | `SubmitLeaveFunction` | Nhận đơn, `PutItem` (`PENDING`), `StartExecution` với `name = requestId` | Tuyết Như (`24110041`) |
| **AWS Lambda** | `ProcessApprovalCallbackFunction` | Khóa đơn bằng `UpdateItem` có điều kiện, gọi `SendTaskSuccess` | Tuyết Như (`24110041`) |
| **AWS Lambda** | `SendApprovalEmailFunction` | Lưu `taskToken`, gửi email duyệt qua `ManagerApprovalTopic` | Phương Như (`24110042`) |
| **AWS Lambda** | `UpdateLeaveStatusFunction` | Ghi trạng thái cuối, xóa rỗng `taskToken` | Phương Như (`24110042`) |
| **AWS Step Functions** | `LeaveApprovalWorkflow` | `Standard`, `LabRole`, định nghĩa ASL 12 state (10 state chính và 2 state con trong `FinalizeRequest`) | Phương Như (`24110042`) |
| **Amazon API Gateway** | `LeaveApprovalAPI` | `REST API` Regional, `Lambda Proxy Integration`, stage `prod` | Tuyết Như (`24110041`) |
| **Amazon DynamoDB** | `LeaveRequests` | Bổ sung trên `170159391325`: PK `requestId` (`String`), `On-demand` | Phương Như (`24110042`) |
| **Amazon SNS** | `ManagerApprovalTopic`, `EmployeeNotificationTopic` | Bổ sung trên `590183819064`, subscription email `Confirmed` | Tuyết Như (`24110041`) |

Tên tài nguyên và biến môi trường thống nhất theo [lược đồ dữ liệu dùng chung](../docs/data-schema.md). Chi tiết cấu hình từng tài khoản xem tại [Chi tiết triển khai — mục 2](./docs/1-implementation-details.md#2-tài-nguyên-đã-khởi-tạo-trên-hai-tài-khoản).

## 3. Mã nguồn

| Tệp | Nội dung |
| :--- | :--- |
| [`src/lambda/submit_leave.py`](./src/lambda/submit_leave.py) | `SubmitLeaveFunction` |
| [`src/lambda/process_approval_callback.py`](./src/lambda/process_approval_callback.py) | `ProcessApprovalCallbackFunction` |
| [`src/lambda/send_approval_email_function.py`](./src/lambda/send_approval_email_function.py) | `SendApprovalEmailFunction` |
| [`src/lambda/update_leave_status_function.py`](./src/lambda/update_leave_status_function.py) | `UpdateLeaveStatusFunction` |
| [`src/step_functions/leave-approval-workflow.asl.json`](./src/step_functions/leave-approval-workflow.asl.json) | Định nghĩa ASL của `LeaveApprovalWorkflow` (chứa ARN của tài khoản `170159391325`, cần thay Account ID khi triển khai trên tài khoản khác) |

## 4. Kết quả hoàn thành & Minh chứng

Tổng cộng **48 ảnh minh chứng** tại [`evidence/`](./evidence/): 23 ảnh của Tuyết Như (tài khoản `590183819064`) và 25 ảnh của Phương Như (tài khoản `170159391325`).

**Lambda (cấu hình & chạy thử)**
- [x] **`SubmitLeaveFunction`:** `LabRole`, timeout `15s`, đủ 2 Tags, biến môi trường `STATE_MACHINE_ARN` / `TABLE_NAME` / `TIMEOUT_SECONDS = 300`, test trả `201`, `REQ-20261216-GDSG` ([role](./evidence/lambda-submit-leave-role.png), [tags](./evidence/lambda-submit-leave-tags.png), [env](./evidence/lambda-submit-leave-env.png), [timeout](./evidence/lambda-submit-leave-timeout.png), [test](./evidence/lambda-submit-leave-test.png)).
- [x] **`ProcessApprovalCallbackFunction`:** `LabRole`, timeout `15s`, đủ 2 Tags, `TABLE_NAME`, test sai token trả `409` ([role](./evidence/lambda-process-callback-role.png), [tags](./evidence/lambda-process-callback-tags.png), [env](./evidence/lambda-process-callback-env.png), [timeout](./evidence/lambda-process-callback-timeout.png), [test](./evidence/lambda-process-callback-test.png)).
- [x] **`SendApprovalEmailFunction`:** `LabRole`, timeout `15s`, đủ 2 Tags, 3 biến môi trường, test lưu token và gửi email thành công ([role](./evidence/lambda-send-approval-email-role.png), [tags](./evidence/lambda-send-approval-email-tags.png), [env](./evidence/lambda-send-approval-email-env.png), [timeout](./evidence/lambda-send-approval-email-timeout.png), [test](./evidence/lambda-send-approval-email-test.png), [email nhận được](./evidence/email-approval-request-test.png)).
- [x] **`UpdateLeaveStatusFunction`:** `LabRole`, timeout `15s`, đủ 2 Tags, `TABLE_NAME`, test cập nhật `APPROVED` và xóa rỗng `taskToken` ([role](./evidence/lambda-update-leave-status-role.png), [tags](./evidence/lambda-update-leave-status-tags.png), [env](./evidence/lambda-update-leave-status-env.png), [timeout](./evidence/lambda-update-leave-status-timeout.png), [test](./evidence/lambda-update-leave-status-test.png)).

**API Gateway, Step Functions, DynamoDB, SNS**
- [x] **`LeaveApprovalAPI`:** 2 tuyến `/decision GET` và `/leaves POST`, deploy stage `prod`, đủ 2 Tags ([resources](./evidence/api-gateway-resources.png), [stage prod](./evidence/api-gateway-stage-prod.png), [tags](./evidence/api-gateway-tags.png)).
- [x] **`LeaveApprovalWorkflow`:** `Standard`, `LabRole`, định nghĩa ASL và đủ 2 Tags ([definition](./evidence/stepfunctions-definition.png), [tags](./evidence/stepfunctions-tags.png), [sơ đồ workflow](./evidence/stepfunctions-workflow-graph.png)).
- [x] **`LeaveRequests` trên `170159391325`:** `Active`, `On-demand`, PK `requestId` ([overview](./evidence/dynamodb-leaverequests-phuongnhu.png)).
- [x] **SNS trên `590183819064`:** subscription email `Confirmed` và đủ 2 Tags cho 2 Topic ([subscriptions](./evidence/sns-subscriptions-tuyetnhu.png), [tags ManagerApprovalTopic](./evidence/sns-manager-approval-topic-tags-tuyetnhu.png), [tags EmployeeNotificationTopic](./evidence/sns-employee-notification-topic-tags-tuyetnhu.png)).

**Kiểm thử API**
- [x] **`POST /leaves` thiếu dữ liệu → `400`** ([api-post-leaves-400.png](./evidence/api-post-leaves-400.png)), **đơn hợp lệ → `201`** ([api-post-leaves-201.png](./evidence/api-post-leaves-201.png)), **bấm lại link duyệt → `409`** ([api-decision-409.png](./evidence/api-decision-409.png)).

**Kiểm thử E2E**
- [x] **`APPROVED` (`REQ-20261217-ZFFL`):** [email yêu cầu duyệt](./evidence/email-approval-request-approved.png), [bấm Approve](./evidence/e2e-approved-callback.png), [execution `Succeeded`](./evidence/stepfunctions-approved.png), [email kết quả](./evidence/email-result-approved.jpg), [DynamoDB](./evidence/dynamodb-approved.png).
- [x] **`REJECTED` (`REQ-20261217-W3AB`):** [email yêu cầu duyệt](./evidence/email-approval-request-rejected.png), [bấm Reject](./evidence/e2e-rejected-callback.png), [execution `Succeeded`](./evidence/stepfunctions-rejected.png), [email kết quả](./evidence/email-result-rejected.jpg), [DynamoDB](./evidence/dynamodb-rejected.png).
- [x] **`OVERDUE` (`REQ-20261217-GV3E`):** [execution qua nhánh `PrepareOverdue`](./evidence/stepfunctions-overdue.png), [email kết quả](./evidence/email-result-overdue.png), [DynamoDB](./evidence/dynamodb-overdue-error.png).
- [x] **`ERROR` (`REQ-20261217-RU7N`):** [execution qua `MarkErrorStatus` → `SystemErrorFail`](./evidence/stepfunctions-error.png), [DynamoDB ghi `ERROR`](./evidence/dynamodb-overdue-error.png).

## 5. Tài liệu Tuần 2

| Tài liệu | Nội dung |
| :--- | :--- |
| [`0-plan.md`](./0-plan.md) | Kế hoạch và bảng phân công Tuần 2 |
| [`docs/1-implementation-details.md`](./docs/1-implementation-details.md) | Luồng xử lý, cấu hình tài nguyên, logic 4 hàm Lambda, định nghĩa ASL, API Gateway và các cơ chế chống duyệt trùng |
| [`docs/2-testing-and-verification.md`](./docs/2-testing-and-verification.md) | 20 ca kiểm thử (cấu hình, unit, API, E2E), kết quả đối chiếu từ ảnh và các vấn đề phát hiện |

## 6. Phân công và nhật ký công việc — Tuần 2

Tổng hợp phân công của hai thành viên, nhật ký chi tiết theo mốc thời gian trên từng ảnh minh chứng, tổng thời lượng làm việc và phần ghi nhận công cụ AI hỗ trợ. Xem chi tiết tại [Phân công và nhật ký công việc Tuần 2](./worklog-week-2.md).

## 7. Kế hoạch Tuần 3

Tuần 3 tập trung vào tích hợp, bảo mật, giám sát (CloudWatch) và tự động hóa/IaC (nếu có). Kế hoạch chi tiết xem tại [`week_3/0-plan.md`](../week_3/0-plan.md).

---

[Trở về trang chủ repository](../README.md)
