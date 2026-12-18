# Phân công và nhật ký công việc - Tuần 2

**Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

**Thành viên nhóm:**
- Huỳnh Trương Tuyết Như - MSSV: `24110041`
- Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Thời gian thực hiện:** 12/12/2026 - 17/12/2026 (Múi giờ Việt Nam `UTC+07:00`).  
**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (US East, N. Virginia), 2 tài khoản `590183819064` (Tuyết Như) và `170159391325` (Phương Như).  
**Thẻ quản lý (Tags):** `Project = LeaveWorkflow` | `Owner = 24110041_24110042`.

---

## 1. Phân công nhiệm vụ Tuần 2

| Nhóm công việc | Người phụ trách | Nội dung thực hiện & xác nhận | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Đồng bộ nền tảng Tuần 1** | Cả nhóm | Tuyết Như bổ sung 2 SNS Topic và subscription email `Confirmed` trên `590183819064`, Phương Như bổ sung bảng `LeaveRequests` (`On-demand`, PK `requestId`) trên `170159391325`. | [SNS Subscriptions](./evidence/sns-subscriptions-tuyetnhu.png), [DynamoDB 170159391325](./evidence/dynamodb-leaverequests-phuongnhu.png) |
| **Lambda nhận đơn & callback phê duyệt** | Huỳnh Trương Tuyết Như (`24110041`) | Viết và triển khai `SubmitLeaveFunction` (kiểm tra dữ liệu, sinh `requestId`, `PutItem` chống trùng, `StartExecution`) và `ProcessApprovalCallbackFunction` (khóa đơn có điều kiện, `SendTaskSuccess`, trả `409` khi bấm lại). | [submit_leave.py](./src/lambda/submit_leave.py), [process_approval_callback.py](./src/lambda/process_approval_callback.py), 10 ảnh `lambda-submit-leave-*` và `lambda-process-callback-*` |
| **Lambda gửi email & cập nhật trạng thái** | Nguyễn Hoàng Phương Như (`24110042`) | Viết và triển khai `SendApprovalEmailFunction` (lưu `taskToken`, mã hóa URL, gửi SNS) và `UpdateLeaveStatusFunction` (ghi trạng thái cuối, xóa rỗng `taskToken`, `ERROR` chỉ ghi khi còn `PENDING`). | [send_approval_email_function.py](./src/lambda/send_approval_email_function.py), [update_leave_status_function.py](./src/lambda/update_leave_status_function.py), 10 ảnh `lambda-send-approval-email-*` và `lambda-update-leave-status-*`, [email test](./evidence/email-approval-request-test.png) |
| **API Gateway** | Huỳnh Trương Tuyết Như (`24110041`) | Tạo `LeaveApprovalAPI` (REST, Lambda Proxy), 2 tuyến `POST /leaves` và `GET /decision`, gắn Tags, deploy stage `prod`, lấy `API_BASE_URL` cập nhật cho `SendApprovalEmailFunction`. | [Resources](./evidence/api-gateway-resources.png), [Stage prod](./evidence/api-gateway-stage-prod.png), [Tags](./evidence/api-gateway-tags.png) |
| **Step Functions** | Nguyễn Hoàng Phương Như (`24110042`) | Tạo `LeaveApprovalWorkflow` (`Standard`, `LabRole`, Tags), viết định nghĩa ASL 12 state (10 state chính và 2 state con trong `FinalizeRequest`), lấy `STATE_MACHINE_ARN` cập nhật cho `SubmitLeaveFunction`. | [leave-approval-workflow.asl.json](./src/step_functions/leave-approval-workflow.asl.json), [Definition](./evidence/stepfunctions-definition.png), [Tags](./evidence/stepfunctions-tags.png) |
| **Kiểm thử API, `OVERDUE` & `ERROR`** | Huỳnh Trương Tuyết Như (`24110041`) | Gọi `curl` kiểm thử `201` / `400`, bấm lại link kiểm thử `409`, chạy E2E nhánh quá hạn và nhánh lỗi trên `590183819064`. | [201](./evidence/api-post-leaves-201.png), [400](./evidence/api-post-leaves-400.png), [409](./evidence/api-decision-409.png), [Overdue](./evidence/stepfunctions-overdue.png), [Error](./evidence/stepfunctions-error.png), [DynamoDB](./evidence/dynamodb-overdue-error.png), [Email Overdue](./evidence/email-result-overdue.png) |
| **Kiểm thử E2E `APPROVED` & `REJECTED`** | Nguyễn Hoàng Phương Như (`24110042`) | Chạy trọn luồng gửi đơn → email quản lý → bấm link → Step Functions → DynamoDB → email nhân viên trên `170159391325`. | 10 ảnh `email-approval-request-*`, `e2e-*-callback`, `stepfunctions-approved/rejected`, `email-result-*`, `dynamodb-approved/rejected` |
| **Tài liệu & báo cáo Tuần 2** | Cả nhóm (`24110041` & `24110042`) | Đẩy mã nguồn và 48 ảnh minh chứng lên Git, cập nhật kế hoạch, hoàn thiện [`README.md`](./README.md), [`worklog-week-2.md`](./worklog-week-2.md), [`docs/1-implementation-details.md`](./docs/1-implementation-details.md) (theo phần phụ trách mã nguồn) và [`docs/2-testing-and-verification.md`](./docs/2-testing-and-verification.md) (theo phần phụ trách kiểm thử). | [Tổng quan Tuần 2](./README.md), [Chi tiết triển khai](./docs/1-implementation-details.md), [Kiểm thử & xác minh](./docs/2-testing-and-verification.md) |

---

## 2. Nhật ký chi tiết triển khai trên AWS (đối chiếu từ ảnh minh chứng)

Mốc thời gian dưới đây lấy từ **đồng hồ hệ thống (`UTC+07:00`)** trên thanh tác vụ và các mốc *Last updated*, *Creation date*, *Start/End time* hiển thị trong từng ảnh tại [`week_2/evidence/`](./evidence/).

### 2.1. Huỳnh Trương Tuyết Như — Account `590183819064`

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **16/12** `20:14` | Lambda `SubmitLeaveFunction` (Tags) | Xác nhận `Tags (2)`: `Owner = 24110041_24110042`, `Project = LeaveWorkflow`, ARN `...:590183819064:function:SubmitLeaveFunction`. | [lambda-submit-leave-tags.png](./evidence/lambda-submit-leave-tags.png) |
| **16/12** `20:32` | Lambda `ProcessApprovalCallbackFunction` (Env) | Biến `TABLE_NAME = LeaveRequests` (`Last updated 20:32:21`). | [lambda-process-callback-env.png](./evidence/lambda-process-callback-env.png) |
| **16/12** `20:34` | Lambda `ProcessApprovalCallbackFunction` (Tags) | Xác nhận đủ 2 thẻ. | [lambda-process-callback-tags.png](./evidence/lambda-process-callback-tags.png) |
| **16/12** `20:41` | Lambda `ProcessApprovalCallbackFunction` (Test) | Test với `REQ-20261216-DEMO` và token không khớp: trả `409` đúng thiết kế, thời gian chạy `374 ms`. | [lambda-process-callback-test.png](./evidence/lambda-process-callback-test.png) |
| **16/12** `20:51` | API Gateway `LeaveApprovalAPI` (Tags) | Endpoint `Regional`, trạng thái `Available`, `Tags (2)` đầy đủ. | [api-gateway-tags.png](./evidence/api-gateway-tags.png) |
| **16/12** `21:03` | API Gateway (Resources) | Cây tài nguyên `/decision GET` và `/leaves POST`, tích hợp `Lambda Proxy`, Authorization `NONE`. | [api-gateway-resources.png](./evidence/api-gateway-resources.png) |
| **16/12** `21:05` | API Gateway (Stage `prod`) | Deploy thành công, *Active deployment* lúc `21:05`, lấy Invoke URL `.../prod`. | [api-gateway-stage-prod.png](./evidence/api-gateway-stage-prod.png) |
| **16/12** `21:46` | Lambda `SubmitLeaveFunction` (Env) | Cập nhật `STATE_MACHINE_ARN` thật của `590183819064`, `TABLE_NAME`, `TIMEOUT_SECONDS = 300` (`Last updated 21:46:22`). | [lambda-submit-leave-env.png](./evidence/lambda-submit-leave-env.png) |
| **16/12** `21:48` | Lambda `SubmitLeaveFunction` (Test) | Test đơn hợp lệ: `201`, `REQ-20261216-GDSG`, `PENDING`. | [lambda-submit-leave-test.png](./evidence/lambda-submit-leave-test.png) |
| **16/12** `22:31` | API `GET /decision` | Bấm lại link `APPROVED` của `REQ-20261216-M8ES` sau khi đơn đã duyệt: trả `409`. | [api-decision-409.png](./evidence/api-decision-409.png) |
| **16/12** `22:34` | API `POST /leaves` | `curl` body chỉ có `employeeId`: `400 Bad Request`, liệt kê 7 trường thiếu. | [api-post-leaves-400.png](./evidence/api-post-leaves-400.png) |
| **16/12** `22:35` | API `POST /leaves` | `curl` đơn đầy đủ: `201 Created`, `REQ-20261216-8FQA`. | [api-post-leaves-201.png](./evidence/api-post-leaves-201.png) |
| **16/12** `23:10` | Amazon SNS (Subscriptions) | Subscription email trên `EmployeeNotificationTopic` và `ManagerApprovalTopic` ở trạng thái `Confirmed`. | [sns-subscriptions-tuyetnhu.png](./evidence/sns-subscriptions-tuyetnhu.png) |
| **17/12** `10:30` | Lambda `SubmitLeaveFunction` (Role) | Execution role `LabRole`. | [lambda-submit-leave-role.png](./evidence/lambda-submit-leave-role.png) |
| **17/12** `10:31` | Lambda `ProcessApprovalCallbackFunction` (Role) | Execution role `LabRole`. | [lambda-process-callback-role.png](./evidence/lambda-process-callback-role.png) |
| **17/12** `22:07` | E2E `OVERDUE` (email) | Nhân viên nhận email `REQ-20261217-GV3E: OVERDUE` (`updatedAt 15:07:42Z`). | [email-result-overdue.png](./evidence/email-result-overdue.png) |
| **17/12** `22:12` | E2E `OVERDUE` (Step Functions) | `SendApprovalEmail` bắt `States.Timeout` → `PrepareOverdue` → `FinalizeRequest` → `WorkflowSucceeded`. | [stepfunctions-overdue.png](./evidence/stepfunctions-overdue.png) |
| **17/12** `22:23` | E2E `ERROR` (Step Functions) | `REQ-20261217-RU7N`: `SendApprovalEmail` lỗi → `MarkErrorStatus` → `SystemErrorFail`. | [stepfunctions-error.png](./evidence/stepfunctions-error.png) |
| **17/12** `22:28` | DynamoDB `LeaveRequests` (Items) | Quét lúc `22:27:17`: `RU7N = ERROR`, `GV3E = OVERDUE`, `M8ES = APPROVED`, mọi `taskToken = <empty>`. | [dynamodb-overdue-error.png](./evidence/dynamodb-overdue-error.png) |
| **18/12** `12:03 – 12:04` | Lambda `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction` (Timeout) | Chụp bổ sung tab *General configuration*: Timeout `15 secs` cho cả 2 hàm. | [lambda-submit-leave-timeout.png](./evidence/lambda-submit-leave-timeout.png), [lambda-process-callback-timeout.png](./evidence/lambda-process-callback-timeout.png) |
| **18/12** `12:27 – 12:28` | SNS `EmployeeNotificationTopic`, `ManagerApprovalTopic` (Tags) | Chụp tab *Tags* của 2 Topic bổ sung ở Tuần 2: `Tags (2)` đủ `Owner`, `Project`, Topic owner `590183819064`. | [sns-employee-notification-topic-tags-tuyetnhu.png](./evidence/sns-employee-notification-topic-tags-tuyetnhu.png), [sns-manager-approval-topic-tags-tuyetnhu.png](./evidence/sns-manager-approval-topic-tags-tuyetnhu.png) |

### 2.2. Nguyễn Hoàng Phương Như — Account `170159391325`

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **16/12** `22:17` | DynamoDB `LeaveRequests` | Bảng `Active`, PK `requestId (String)`, `On-demand`, ARN `...:170159391325:table/LeaveRequests`. | [dynamodb-leaverequests-phuongnhu.png](./evidence/dynamodb-leaverequests-phuongnhu.png) |
| **16/12** `22:27` | Lambda `SendApprovalEmailFunction` (Tags) | Xác nhận đủ 2 thẻ. | [lambda-send-approval-email-tags.png](./evidence/lambda-send-approval-email-tags.png) |
| **16/12** `22:29` | Lambda `SendApprovalEmailFunction` (Env) | `API_BASE_URL = TEMP` (tạm theo kế hoạch), `MANAGER_TOPIC_ARN`, `TABLE_NAME` (`Last updated 22:29:34`). | [lambda-send-approval-email-env.png](./evidence/lambda-send-approval-email-env.png) |
| **16/12** `22:40` | Lambda `SendApprovalEmailFunction` (Role) | Execution role `LabRole`. | [lambda-send-approval-email-role.png](./evidence/lambda-send-approval-email-role.png) |
| **16/12** `23:06` | Lambda `UpdateLeaveStatusFunction` (Env, Role) | `TABLE_NAME = LeaveRequests` (`Last updated 23:06:42`), role `LabRole`. | [lambda-update-leave-status-env.png](./evidence/lambda-update-leave-status-env.png), [lambda-update-leave-status-role.png](./evidence/lambda-update-leave-status-role.png) |
| **16/12** `23:07` | Lambda `UpdateLeaveStatusFunction` (Tags) | Xác nhận đủ 2 thẻ. | [lambda-update-leave-status-tags.png](./evidence/lambda-update-leave-status-tags.png) |
| **17/12** `00:07 – 00:08` | Lambda `SendApprovalEmailFunction` (Test) | Test `REQ-20261216-SKBY` với token giả `DUMMY-TOKEN-001`: thành công, trả `messageId`, quản lý nhận email lúc `00:07`. | [lambda-send-approval-email-test.png](./evidence/lambda-send-approval-email-test.png), [email-approval-request-test.png](./evidence/email-approval-request-test.png) |
| **17/12** `00:12` | Lambda `UpdateLeaveStatusFunction` (Test) | Cập nhật `REQ-20261216-SKBY` sang `APPROVED`, xóa rỗng `taskToken`. | [lambda-update-leave-status-test.png](./evidence/lambda-update-leave-status-test.png) |
| **17/12** `00:35 – 00:43` | Step Functions `LeaveApprovalWorkflow` | Tạo State Machine lúc `00:35:23` (`Standard`, `LabRole`, `Active`), chụp Tags lúc `00:41`, Definition lúc `00:43`. | [stepfunctions-tags.png](./evidence/stepfunctions-tags.png), [stepfunctions-definition.png](./evidence/stepfunctions-definition.png) |
| **17/12** `22:31 – 22:42` | E2E `APPROVED` (`REQ-20261217-ZFFL`) | Email duyệt `22:31` → bấm Approve `22:34` (`200`) → execution kết thúc `22:34:22` (`Succeeded`, `00:02:52`) → email kết quả `22:34` → DynamoDB `APPROVED` (quét `22:41:54`). | [email-approval-request-approved.png](./evidence/email-approval-request-approved.png), [e2e-approved-callback.png](./evidence/e2e-approved-callback.png), [stepfunctions-approved.png](./evidence/stepfunctions-approved.png), [email-result-approved.jpg](./evidence/email-result-approved.jpg), [dynamodb-approved.png](./evidence/dynamodb-approved.png) |
| **17/12** `22:45 – 22:49` | E2E `REJECTED` (`REQ-20261217-W3AB`) | Bắt đầu `22:45:40`, email duyệt `22:45` → bấm Reject `22:47` (`200`) → kết thúc `22:47:29` (`Succeeded`, `00:01:48`) → email kết quả `22:47` → DynamoDB `REJECTED` (quét `22:48:40`). | [email-approval-request-rejected.png](./evidence/email-approval-request-rejected.png), [e2e-rejected-callback.png](./evidence/e2e-rejected-callback.png), [stepfunctions-rejected.png](./evidence/stepfunctions-rejected.png), [email-result-rejected.jpg](./evidence/email-result-rejected.jpg), [dynamodb-rejected.png](./evidence/dynamodb-rejected.png) |
| **18/12** `12:02` | Lambda `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction` (Timeout) | Chụp bổ sung tab *General configuration*: Timeout `15 secs` cho cả 2 hàm. | [lambda-send-approval-email-timeout.png](./evidence/lambda-send-approval-email-timeout.png), [lambda-update-leave-status-timeout.png](./evidence/lambda-update-leave-status-timeout.png) |

---

## 3. Các mốc tiến độ tổng thể trong Tuần 2

| Ngày | Hạng mục công việc | Kết quả ghi nhận |
| :--- | :--- | :--- |
| **12 – 15/12/2026** | Chốt kế hoạch & phân công | Rà soát và cập nhật [0-plan.md](./0-plan.md), thống nhất tên tài nguyên và biến môi trường theo [docs/data-schema.md](../docs/data-schema.md), tạo khung [`worklog-week-2.md`](./worklog-week-2.md) (15/12). |
| **16/12/2026** | Đẩy mã nguồn & triển khai trên AWS | Đẩy mã lên [`week_2/src/`](./src/) (từ `15:17`). Tuyết Như triển khai 2 Lambda và API Gateway, deploy `prod` (`20:14 – 21:48`), chạy thử API (`22:31 – 22:35`). Phương Như bổ sung DynamoDB và triển khai 2 Lambda (`22:17 – 23:07`). |
| **17/12/2026 (rạng sáng)** | Chạy thử Lambda & dựng Step Functions | Phương Như test 2 Lambda (`00:07 – 00:12`), tạo `LeaveApprovalWorkflow` (`00:35`), đẩy mã nguồn, ASL và 12 ảnh minh chứng phần Lambda, DynamoDB, Step Functions lên Git (`00:57 – 01:25`). |
| **17/12/2026 (trưa)** | Hoàn thiện xử lý lỗi | Tuyết Như cập nhật xử lý ngoại lệ AWS trong [`process_approval_callback.py`](./src/lambda/process_approval_callback.py) và [`submit_leave.py`](./src/lambda/submit_leave.py) (`12:41 – 12:42`). |
| **17/12/2026 (tối)** | Kiểm thử E2E & tải minh chứng | Chạy `OVERDUE`, `ERROR` (`22:07 – 22:28`) và `APPROVED`, `REJECTED` (`22:31 – 22:49`), tải tiếp 29 ảnh lên [`week_2/evidence/`](./evidence/) (`22:38 – 23:26`). |
| **18/12/2026 (rạng sáng)** | Hoàn thiện báo cáo | Viết [`README.md`](./README.md), [`worklog-week-2.md`](./worklog-week-2.md), [`docs/1-implementation-details.md`](./docs/1-implementation-details.md), [`docs/2-testing-and-verification.md`](./docs/2-testing-and-verification.md) và bổ sung ảnh sơ đồ [`stepfunctions-workflow-graph.png`](./evidence/stepfunctions-workflow-graph.png), lúc này có 42 ảnh, sau khi chụp bổ sung ngày 18/12 thành 48 ảnh (`23:58` ngày 17/12 – `01:00` ngày 18/12). |
| **18/12/2026 (trưa)** | Bổ sung minh chứng timeout & rà soát báo cáo | Chụp timeout `15s` của 4 hàm Lambda (`12:02 – 12:04`) và Tags 2 SNS Topic trên `590183819064` (`12:27 – 12:28`), đủ 48 ảnh, ghi chú bản ghi thử `SKBY`, `GDSG` và bản ghi `TIMED_OUT` trong báo cáo kiểm thử. |

---

## 4. Tổng hợp thời lượng thực hiện

Thời lượng phân bổ theo [kế hoạch Tuần 2](./0-plan.md), mốc thực hiện thực tế đối chiếu ở mục 2 và 3.

| Giai đoạn công việc | Huỳnh Trương Tuyết Như (`24110041`) | Nguyễn Hoàng Phương Như (`24110042`) |
| :--- | :---: | :---: |
| 0. Đồng bộ nền tảng Tuần 1 trên tài khoản riêng | `0.5 giờ` | `0.5 giờ` |
| 1. Lập trình & deploy 2 hàm Lambda | `3.5 giờ` | `3.5 giờ` |
| 2. Dựng API Gateway / Step Functions & nối biến môi trường | `3 giờ` | `3 giờ` |
| 3. Kiểm thử, chụp minh chứng & hoàn thiện báo cáo | `3 giờ` | `3 giờ` |
| **Tổng thời lượng Tuần 2** *(yêu cầu ≥ 8 giờ/người)* | `10 giờ` | `10 giờ` |

---

## 5. Ghi chú phối hợp môi trường & Phần có LLM/AI hỗ trợ

* **Phối hợp 2 tài khoản Learner Lab:** Mỗi thành viên dựng trọn bộ 9 tài nguyên trên tài khoản riêng và dùng chung mã nguồn trên Git. Kiểm thử được chia theo tài khoản: `OVERDUE` và `ERROR` chạy trên `590183819064`, `APPROVED` và `REJECTED` chạy trên `170159391325`. Cách chia này tránh phải cấp quyền chéo tài khoản, vốn bị giới hạn trong Learner Lab.
* **Giới hạn Learner Lab:** Tab Permissions của Lambda báo `iam:GetPolicy ... explicit deny` ở mục *Resource summary* do tài khoản `voclabs` không được đọc policy IAM, quyền thực thi của `LabRole` vẫn hoạt động bình thường (mọi ca kiểm thử đều chạy thành công).
* **Vấn đề còn tồn đọng:** Xem [Kiểm thử & xác minh — mục 7](./docs/2-testing-and-verification.md#7-vấn-đề-phát-hiện-khi-đối-chiếu-minh-chứng): bản ghi `TIMED_OUT` cần đối chiếu, một subscription còn `Pending confirmation`, và tệp ASL chưa dùng placeholder.
* **Phạm vi LLM/AI hỗ trợ:** Nhóm sử dụng Claude Code ([tên model chính xác hiển thị trong công cụ]) trong VS Code [và Gemini, nếu có] cho các công việc sau:
  - **Hỗ trợ mã nguồn:** Gợi ý hướng xử lý, rà soát và tinh chỉnh một số đoạn logic trong Lambda (như diễn giải cơ chế chống duyệt trùng, góp ý cách bắt lỗi/xử lý trường hợp biên) và chỉ ra các điểm khác biệt so với thiết kế Tuần 1.
  - **Soạn thảo tài liệu:** Viết bản nháp và định dạng lại [`README.md`](./README.md), [`worklog-week-2.md`](./worklog-week-2.md), [`docs/1-implementation-details.md`](./docs/1-implementation-details.md), [`docs/2-testing-and-verification.md`](./docs/2-testing-and-verification.md) và kế hoạch Tuần 3.
  - **Đối chiếu minh chứng:** Đọc ảnh chụp màn hình [đã che/không chứa khóa truy cập] để trích xuất mốc giờ, đối chiếu số liệu (mã đơn, mã HTTP, trạng thái, thời gian chạy) với nội dung tài liệu, kiểm tra liên kết và số lượng ảnh.
  - **Rà soát tồn đọng:** Ghi nhận các vấn đề cần xử lý tiếp (như [phiên chạy/bản ghi thử nghiệm] `TIMED_OUT`, subscription SNS ở trạng thái `Pending`, định nghĩa ASL chưa tách placeholder).
  
  
  Toàn bộ thao tác trên AWS Console (tạo Lambda, API Gateway, Step Functions, DynamoDB, SNS), cấu hình biến môi trường, gắn thẻ, chạy kiểm thử và chụp ảnh minh chứng do hai thành viên trực tiếp thực hiện. Nhóm đọc lại và chỉnh sửa nội dung AI soạn trước khi đưa lên Git.

---

## 6. Kế hoạch triển khai Tuần 3

Tuần 3 tập trung vào:
- Bảo mật: *Request Validator* cho 2 tuyến API, *Throttling* stage `prod`, bật *Point-in-time recovery* cho `LeaveRequests`, rà mã để không ghi `taskToken` ra log.
- Giám sát bằng Amazon CloudWatch: access logs API, logging Step Functions, 3 Alarm gửi về `LeaveWorkflowAlertTopic` và Dashboard `LeaveWorkflowDashboard`.
- Bổ sung các ca kiểm thử còn thiếu (`400` của `GET /decision`, `409` khi trùng `requestId`, bấm link sau khi `OVERDUE`, bấm Approve và Reject cùng lúc) và tự động hóa/IaC nếu có.

Kế hoạch chi tiết xem tại [`week_3/0-plan.md`](../week_3/0-plan.md).

---

[Trở về báo cáo Tuần 2](./README.md)
