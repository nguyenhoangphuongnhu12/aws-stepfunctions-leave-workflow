# Tuần 2 - Kiểm thử & Xác minh 

**Ngày chuẩn bị:** 17/12/2026 

**Ngày hoàn thành:** 18/12/2026

Tài liệu tổng hợp các ca kiểm thử đã chạy thực tế trên hai tài khoản AWS Academy Learner Lab, kết quả quan sát được và ảnh minh chứng tương ứng tại [`week_2/evidence/`](../evidence/). Mọi kết quả dưới đây đều đối chiếu trực tiếp từ ảnh chụp (đồng hồ hệ thống `UTC+07:00`, Account ID và Region `us-east-1` hiển thị trên ảnh).

**Tài khoản `590183819064`** (Huỳnh Trương Tuyết Như): kiểm thử `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction`, 2 tuyến API, E2E `OVERDUE` và nhánh lỗi `ERROR`.

**Tài khoản `170159391325`** (Nguyễn Hoàng Phương Như): kiểm thử `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction`, E2E `APPROVED` và `REJECTED`.

**Công cụ:** tab **Test** của Lambda Console, `curl` trên Windows Command Prompt, trình duyệt (bấm link trong email), Step Functions Console (Graph view), DynamoDB *Explore items*, hộp thư Gmail nhận email SNS.

**Gói JSON mẫu:** định dạng đầu vào và đầu ra của từng bước xem tại [`docs/data-schema.md` mục 4](../../docs/data-schema.md). Tài liệu này chỉ ghi giá trị thực tế quan sát được trên ảnh.

**Ảnh minh chứng:** 48 ảnh. 32 ảnh nhúng trong các mục 1 đến 4, 16 ảnh cấu hình biến môi trường, Tags và timeout để riêng ở mục 6. `taskToken` trong các ảnh email và trình duyệt đã được che.

---

## 1. Kiểm tra cấu hình tài nguyên

| Tài nguyên | Role `LabRole` | Tags (2) | Biến môi trường / cấu hình | Ảnh minh chứng |
| :--- | :---: | :---: | :--- | :--- |
| `SubmitLeaveFunction` (`590183819064`) | Đạt | Đạt | `STATE_MACHINE_ARN` (ARN thật), `TABLE_NAME`, `TIMEOUT_SECONDS = 300`, timeout `15s` | [lambda-submit-leave-role.png](../evidence/lambda-submit-leave-role.png), [lambda-submit-leave-env.png](../evidence/lambda-submit-leave-env.png), [lambda-submit-leave-tags.png](../evidence/lambda-submit-leave-tags.png), [lambda-submit-leave-timeout.png](../evidence/lambda-submit-leave-timeout.png) |
| `ProcessApprovalCallbackFunction` (`590183819064`) | Đạt | Đạt | `TABLE_NAME`, timeout `15s` | [lambda-process-callback-role.png](../evidence/lambda-process-callback-role.png), [lambda-process-callback-env.png](../evidence/lambda-process-callback-env.png), [lambda-process-callback-tags.png](../evidence/lambda-process-callback-tags.png), [lambda-process-callback-timeout.png](../evidence/lambda-process-callback-timeout.png) |
| `SendApprovalEmailFunction` (`170159391325`) | Đạt | Đạt | `API_BASE_URL` (lúc chụp còn `TEMP`), `MANAGER_TOPIC_ARN`, `TABLE_NAME`, timeout `15s` | [lambda-send-approval-email-role.png](../evidence/lambda-send-approval-email-role.png), [lambda-send-approval-email-env.png](../evidence/lambda-send-approval-email-env.png), [lambda-send-approval-email-tags.png](../evidence/lambda-send-approval-email-tags.png), [lambda-send-approval-email-timeout.png](../evidence/lambda-send-approval-email-timeout.png) |
| `UpdateLeaveStatusFunction` (`170159391325`) | Đạt | Đạt | `TABLE_NAME`, timeout `15s` | [lambda-update-leave-status-role.png](../evidence/lambda-update-leave-status-role.png), [lambda-update-leave-status-env.png](../evidence/lambda-update-leave-status-env.png), [lambda-update-leave-status-tags.png](../evidence/lambda-update-leave-status-tags.png), [lambda-update-leave-status-timeout.png](../evidence/lambda-update-leave-status-timeout.png) |
| `LeaveApprovalAPI` (`590183819064`) | — | Đạt | Stage `prod`, tuyến `/decision GET`, `/leaves POST`, Lambda Proxy | [api-gateway-resources.png](../evidence/api-gateway-resources.png), [api-gateway-stage-prod.png](../evidence/api-gateway-stage-prod.png), [api-gateway-tags.png](../evidence/api-gateway-tags.png) |
| `LeaveApprovalWorkflow` (`170159391325`) | Đạt | Đạt | `Standard`, trạng thái `Active` | [stepfunctions-definition.png](../evidence/stepfunctions-definition.png), [stepfunctions-workflow-graph.png](../evidence/stepfunctions-workflow-graph.png), [stepfunctions-tags.png](../evidence/stepfunctions-tags.png) |
| `LeaveRequests` (`170159391325`) | — | — | PK `requestId` (`String`), `On-demand`, `Active` | [dynamodb-leaverequests-phuongnhu.png](../evidence/dynamodb-leaverequests-phuongnhu.png) |
| SNS Subscriptions (`590183819064`) | — | — | Email `Confirmed` trên `ManagerApprovalTopic` và `EmployeeNotificationTopic` (riêng 1 subscription thừa `24110042@...` còn `Pending confirmation`, xem mục 7) | [sns-subscriptions-tuyetnhu.png](../evidence/sns-subscriptions-tuyetnhu.png) |
| `ManagerApprovalTopic`, `EmployeeNotificationTopic` (`590183819064`) | — | Đạt | `Standard`, Topic owner `590183819064` | [sns-manager-approval-topic-tags-tuyetnhu.png](../evidence/sns-manager-approval-topic-tags-tuyetnhu.png), [sns-employee-notification-topic-tags-tuyetnhu.png](../evidence/sns-employee-notification-topic-tags-tuyetnhu.png) |

*Ghi chú:* Ảnh [lambda-send-approval-email-env.png](../evidence/lambda-send-approval-email-env.png) (biến môi trường của `SendApprovalEmailFunction`) được chụp lúc `22:29` ngày 16/12, khi `API_BASE_URL` còn là `TEMP` đúng theo bước 1 của kế hoạch. Liên kết trong email E2E ngày 17/12 (ảnh [email-approval-request-approved.png](../evidence/email-approval-request-approved.png)) đã trỏ tới URL thật của stage `prod`, chứng tỏ biến đã được cập nhật sau đó.

### 1.1. Execution role của 4 hàm Lambda

![SubmitLeaveFunction - Execution role](../evidence/lambda-submit-leave-role.png)
*Ảnh [lambda-submit-leave-role.png](../evidence/lambda-submit-leave-role.png): `SubmitLeaveFunction` dùng role `LabRole` (`590183819064`, 17/12 `10:30`). Lỗi `iam:GetPolicy` ở mục Resource summary là giới hạn của Learner Lab.*

![ProcessApprovalCallbackFunction - Execution role](../evidence/lambda-process-callback-role.png)
*Ảnh [lambda-process-callback-role.png](../evidence/lambda-process-callback-role.png): `ProcessApprovalCallbackFunction` dùng role `LabRole` (`590183819064`, 17/12 `10:31`).*

![SendApprovalEmailFunction - Execution role](../evidence/lambda-send-approval-email-role.png)
*Ảnh [lambda-send-approval-email-role.png](../evidence/lambda-send-approval-email-role.png): `SendApprovalEmailFunction` dùng role `LabRole` (`170159391325`, 16/12 `22:40`).*

![UpdateLeaveStatusFunction - Execution role](../evidence/lambda-update-leave-status-role.png)
*Ảnh [lambda-update-leave-status-role.png](../evidence/lambda-update-leave-status-role.png): `UpdateLeaveStatusFunction` dùng role `LabRole` (`170159391325`, 16/12 `23:06`).*

### 1.2. API Gateway `LeaveApprovalAPI`

![API Gateway - Resources](../evidence/api-gateway-resources.png)
*Ảnh [api-gateway-resources.png](../evidence/api-gateway-resources.png): Cây tài nguyên `/decision GET` và `/leaves POST`, tích hợp `Proxy integration`, Authorization `NONE`, API key `False` (`590183819064`, 16/12 `21:03`).*

![API Gateway - Stage prod](../evidence/api-gateway-stage-prod.png)
*Ảnh [api-gateway-stage-prod.png](../evidence/api-gateway-stage-prod.png): Deploy stage `prod` thành công, Active deployment lúc `21:05` ngày 16/12, Invoke URL kết thúc bằng `/prod`.*

### 1.3. Step Functions `LeaveApprovalWorkflow`

![Step Functions - Definition](../evidence/stepfunctions-definition.png)
*Ảnh [stepfunctions-definition.png](../evidence/stepfunctions-definition.png): State Machine `Standard`, role `LabRole`, `Active`, Creation date `00:35:23` ngày 17/12, tab Definition hiển thị ASL và sơ đồ (`170159391325`, chụp 17/12 `00:43`).*

![Step Functions - Workflow graph](../evidence/stepfunctions-workflow-graph.png)
*Ảnh [stepfunctions-workflow-graph.png](../evidence/stepfunctions-workflow-graph.png): Sơ đồ Graph đầy đủ của `LeaveApprovalWorkflow` do Step Functions dựng từ ASL đã triển khai.*

### 1.4. DynamoDB và SNS

![DynamoDB - LeaveRequests](../evidence/dynamodb-leaverequests-phuongnhu.png)
*Ảnh [dynamodb-leaverequests-phuongnhu.png](../evidence/dynamodb-leaverequests-phuongnhu.png): Bảng `LeaveRequests` trên `170159391325`: PK `requestId (String)`, `On-demand`, `Active` (16/12 `22:17`).*

![SNS - Subscriptions](../evidence/sns-subscriptions-tuyetnhu.png)
*Ảnh [sns-subscriptions-tuyetnhu.png](../evidence/sns-subscriptions-tuyetnhu.png): Subscription email trên `ManagerApprovalTopic` và `EmployeeNotificationTopic` ở trạng thái `Confirmed` (`590183819064`, 16/12 `23:10`). Riêng 1 subscription thừa `24110042@...` trên `ManagerApprovalTopic` còn `Pending confirmation` (xem mục 7).*

---

## 2. Kiểm thử đơn vị (Unit Test) 4 hàm Lambda

Chạy bằng tab **Test** trên Lambda Console, mỗi hàm một test event.

### UT-01. `SubmitLeaveFunction` nhận đơn hợp lệ (`590183819064`, 16/12 `21:48`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Đơn hợp lệ đủ 8 trường (test event trên Console) | `201`, trả `requestId`, `status = PENDING` | `201`, `REQ-20261216-GDSG`, `PENDING`, `createdAt = 2026-12-16T14:48:43Z`, header `Access-Control-Allow-Origin: *`, thời gian chạy `575 ms` | Đạt |

![UT-01 SubmitLeaveFunction test](../evidence/lambda-submit-leave-test.png)
*Ảnh [lambda-submit-leave-test.png](../evidence/lambda-submit-leave-test.png): Kết quả test `SubmitLeaveFunction`: `statusCode 201`, `requestId = REQ-20261216-GDSG`, `status = PENDING`.*

### UT-02. `ProcessApprovalCallbackFunction` từ chối token không khớp (`590183819064`, 16/12 `20:41`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| `requestId = REQ-20261216-DEMO`, `decision`, `taskToken` không khớp bản ghi | `409`, không gọi `SendTaskSuccess` | `409`, `Don nghi phep da duoc xu ly, sai taskToken hoac da qua han`, thời gian chạy `374 ms` | Đạt |

![UT-02 ProcessApprovalCallbackFunction test](../evidence/lambda-process-callback-test.png)
*Ảnh [lambda-process-callback-test.png](../evidence/lambda-process-callback-test.png): Kết quả test `ProcessApprovalCallbackFunction`: `statusCode 409` khi token không khớp.*

### UT-03. `SendApprovalEmailFunction` lưu token và gửi email (`170159391325`, 17/12 `00:08`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| `requestId = REQ-20261216-SKBY`, `taskToken = DUMMY-TOKEN-001` cùng thông tin đơn | Lưu token, gửi email qua SNS, trả `messageId` | Thành công, trả `messageId`, `Da luu taskToken va gui email yeu cau phe duyet`, thời gian chạy `530 ms` | Đạt |

*Ghi chú:* `REQ-20261216-SKBY` là bản ghi dữ liệu thử, tạo để test trước từng hàm Lambda trên tài khoản `170159391325` khi chưa dựng API Gateway và State Machine (dùng chung cho UT-03, UT-04 và UT-05). Vì vậy `API_BASE_URL` và `STATE_MACHINE_ARN` lúc đó còn là `TEMP`, liên kết trong email có dạng `TEMP/decision?...` (ảnh [email-approval-request-test.png](../evidence/email-approval-request-test.png)) và `executionArn` có dạng `TEMP:execution:...` (ảnh [dynamodb-approved.png](../evidence/dynamodb-approved.png)). Bản ghi không chạy qua Step Functions. Liên kết thật của stage `prod` được kiểm chứng ở email E2E (ảnh [email-approval-request-approved.png](../evidence/email-approval-request-approved.png), [email-approval-request-rejected.png](../evidence/email-approval-request-rejected.png)).

![UT-03 SendApprovalEmailFunction test](../evidence/lambda-send-approval-email-test.png)
*Ảnh [lambda-send-approval-email-test.png](../evidence/lambda-send-approval-email-test.png): Kết quả test `SendApprovalEmailFunction`: trả `requestId`, `messageId` và thông báo đã lưu token.*

### UT-04. Kiểm tra email quản lý nhận được từ UT-03 (`170159391325`, 17/12 `00:07`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Như UT-03 | Quản lý nhận email đủ thông tin đơn và 2 liên kết Approve/Reject | Email `[Leave Approval] Yeu cau duyet don nghi phep - REQ-20261216-SKBY` nhận lúc `00:07`, có đủ mã đơn, nhân viên, loại phép, thời gian, lý do, 2 liên kết (`TEMP/decision?...`, vì `API_BASE_URL` lúc đó còn tạm) | Đạt |

![UT-04 Email yêu cầu duyệt](../evidence/email-approval-request-test.png)
*Ảnh [email-approval-request-test.png](../evidence/email-approval-request-test.png): Email yêu cầu duyệt cho `REQ-20261216-SKBY`, liên kết còn dạng `TEMP/decision?...` với token giả `DUMMY-TOKEN-001`.*

### UT-05. `UpdateLeaveStatusFunction` cập nhật trạng thái cuối (`170159391325`, 17/12 `00:12`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| `requestId = REQ-20261216-SKBY`, `status = APPROVED`, `updatedAt = 2026-12-16T17:10:00Z` | Cập nhật `APPROVED`, xóa rỗng `taskToken` | `Da cap nhat trang thai APPROVED va xoa rong taskToken`, thời gian chạy `562 ms`. DynamoDB ghi `APPROVED`, `taskToken = <empty>`, `updatedAt = 2026-12-16T17:10:00Z` (ảnh [dynamodb-approved.png](../evidence/dynamodb-approved.png)) | Đạt |

![UT-05 UpdateLeaveStatusFunction test](../evidence/lambda-update-leave-status-test.png)
*Ảnh [lambda-update-leave-status-test.png](../evidence/lambda-update-leave-status-test.png): Kết quả test `UpdateLeaveStatusFunction`: `status = APPROVED`, thông báo đã xóa rỗng `taskToken`.*

---

## 3. Kiểm thử tích hợp API Gateway (`590183819064`)

Gọi bằng `curl -i` trên Windows Command Prompt và trình duyệt, qua Invoke URL của stage `prod`.

### API-01. `POST /leaves` thiếu dữ liệu → `400` (16/12 `22:34`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Body chỉ có `employeeId` | `400`, liệt kê đủ trường thiếu | `HTTP/1.1 400 Bad Request` lúc `15:34:21 GMT` (`22:34:21` giờ Việt Nam), `details` liệt kê 7 trường thiếu (`employeeName`, `employeeEmail`, `managerEmail`, `leaveType`, `startDate`, `endDate`, `reason`) | Đạt |

![API-01 POST /leaves 400](../evidence/api-post-leaves-400.png)
*Ảnh [api-post-leaves-400.png](../evidence/api-post-leaves-400.png): `curl` gửi body thiếu trường, API trả `400 Bad Request` kèm mảng `details`.*

### API-02. `POST /leaves` đơn hợp lệ → `201` (16/12 `22:35`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Đơn đầy đủ `ANNUAL` 20–21/12, lý do `Test curl 201` | `201`, `PENDING` | `HTTP/1.1 201 Created` lúc `15:35:37 GMT` (`22:35:37` giờ Việt Nam), `REQ-20261216-8FQA`, `PENDING`, header `Access-Control-Allow-Origin: *` | Đạt |

![API-02 POST /leaves 201](../evidence/api-post-leaves-201.png)
*Ảnh [api-post-leaves-201.png](../evidence/api-post-leaves-201.png): `curl` gửi đơn đầy đủ, API trả `201 Created` với `requestId = REQ-20261216-8FQA`.*

### API-03. `GET /decision` bấm lại link đã dùng → `409` (16/12 `22:31`)

| Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Bấm lại link `APPROVED` của `REQ-20261216-M8ES` sau khi đơn đã được duyệt | `409`, không đổi trạng thái đơn | `{"error": "Don nghi phep da duoc xu ly, sai taskToken hoac da qua han", "requestId": "REQ-20261216-M8ES"}`. DynamoDB vẫn giữ `APPROVED` (ảnh [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png)) | Đạt |

![API-03 GET /decision 409](../evidence/api-decision-409.png)
*Ảnh [api-decision-409.png](../evidence/api-decision-409.png): Trình duyệt mở lại link duyệt của `REQ-20261216-M8ES`, API trả lỗi `409` (token trên URL đã được che).*

---

## 4. Kiểm thử đầu-cuối (End-to-End)

### 4.1. Kịch bản `APPROVED` — `REQ-20261217-ZFFL` (`170159391325`)

| Đầu vào | Kết quả mong đợi |
| :--- | :--- |
| Đơn `ANNUAL` 19–21/12 của Huỳnh Trương Tuyết Như, quản lý bấm **Approve** trong thời hạn | Luồng đi nhánh `PrepareApproved` → `FinalizeRequest` → `WorkflowSucceeded`, DynamoDB `APPROVED`, nhân viên nhận email kết quả |

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Kết quả thực tế | Minh chứng |
| :--- | :--- | :--- | :--- |
| Gửi đơn | `22:31` | Quản lý nhận email yêu cầu duyệt, liên kết trỏ tới `.../prod/decision?requestId=REQ-20261217-ZFFL&decision=APPROVED&taskToken=...` | [email-approval-request-approved.png](../evidence/email-approval-request-approved.png) |
| Quản lý bấm **Approve** | `22:34` | `200`: `Da ghi nhan quyet dinh phe duyet`, `decision = APPROVED`, `updatedAt = 2026-12-17T15:34:20Z` | [e2e-approved-callback.png](../evidence/e2e-approved-callback.png) |
| Step Functions | kết thúc `22:34:22` | `Succeeded`, thời lượng `00:02:52.331`, 10 state transitions, đi qua `SendApprovalEmail` → `CheckDecision` → `PrepareApproved` → `FinalizeRequest` → `WorkflowSucceeded` | [stepfunctions-approved.png](../evidence/stepfunctions-approved.png) |
| Nhân viên nhận email kết quả | `22:34` | `[Leave Result] Ket qua don nghi phep REQ-20261217-ZFFL: APPROVED`, ghi chú `Quan ly ... da phe duyet qua email` | [email-result-approved.jpg](../evidence/email-result-approved.jpg) |
| DynamoDB | quét lúc `22:41:54` | `status = APPROVED`, `taskToken = <empty>`, `updatedAt = 2026-12-17T15:34:20Z` | [dynamodb-approved.png](../evidence/dynamodb-approved.png) |

**Kết luận:** Đạt.

![E2E APPROVED - email yêu cầu duyệt](../evidence/email-approval-request-approved.png)
*Ảnh [email-approval-request-approved.png](../evidence/email-approval-request-approved.png): Email yêu cầu duyệt `REQ-20261217-ZFFL` gửi tới quản lý lúc `22:31`, 2 liên kết trỏ tới stage `prod` thật.*

![E2E APPROVED - callback](../evidence/e2e-approved-callback.png)
*Ảnh [e2e-approved-callback.png](../evidence/e2e-approved-callback.png): Quản lý bấm Approve, `GET /decision` trả `Da ghi nhan quyet dinh phe duyet` với `decision = APPROVED` (`22:34`).*

![E2E APPROVED - Step Functions](../evidence/stepfunctions-approved.png)
*Ảnh [stepfunctions-approved.png](../evidence/stepfunctions-approved.png): Execution `REQ-20261217-ZFFL` `Succeeded`, End time `22:34:22`, nhánh `PrepareApproved` được tô xanh.*

![E2E APPROVED - email kết quả](../evidence/email-result-approved.jpg)
*Ảnh [email-result-approved.jpg](../evidence/email-result-approved.jpg): Nhân viên nhận email `[Leave Result] ... REQ-20261217-ZFFL: APPROVED` lúc `22:34`.*

![E2E APPROVED - DynamoDB](../evidence/dynamodb-approved.png)
*Ảnh [dynamodb-approved.png](../evidence/dynamodb-approved.png): Bảng `LeaveRequests` quét lúc `22:41:54`: `REQ-20261217-ZFFL` và `REQ-20261216-SKBY` (UT-05) đều `APPROVED`, `taskToken = <empty>`. `SKBY` là bản ghi dữ liệu thử của UT-03 đến UT-05 (xem ghi chú UT-03), không thuộc kịch bản E2E.*

### 4.2. Kịch bản `REJECTED` — `REQ-20261217-W3AB` (`170159391325`)

| Đầu vào | Kết quả mong đợi |
| :--- | :--- |
| Đơn `PERSONAL` 21–22/12, lý do `Di tham benh`, quản lý bấm **Reject** trong thời hạn | Luồng đi nhánh `PrepareRejected` → `FinalizeRequest` → `WorkflowSucceeded`, DynamoDB `REJECTED`, nhân viên nhận email kết quả |

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Kết quả thực tế | Minh chứng |
| :--- | :--- | :--- | :--- |
| Gửi đơn | bắt đầu `22:45:40` | Quản lý nhận email yêu cầu duyệt lúc `22:45` | [email-approval-request-rejected.png](../evidence/email-approval-request-rejected.png) |
| Quản lý bấm **Reject** | `22:47` | `200`, `decision = REJECTED`, `reviewerNote = Quan ly ... da tu choi qua email`, `updatedAt = 2026-12-17T15:47:27Z` | [e2e-rejected-callback.png](../evidence/e2e-rejected-callback.png) |
| Step Functions | kết thúc `22:47:29` | `Succeeded`, thời lượng `00:01:48.846`, 10 state transitions, nhánh `PrepareRejected` → `FinalizeRequest` | [stepfunctions-rejected.png](../evidence/stepfunctions-rejected.png) |
| Nhân viên nhận email kết quả | `22:47` | `[Leave Result] ... REQ-20261217-W3AB: REJECTED` | [email-result-rejected.jpg](../evidence/email-result-rejected.jpg) |
| DynamoDB | quét lúc `22:48:40` | `status = REJECTED`, `taskToken = <empty>`, `updatedAt = 2026-12-17T15:47:27Z` | [dynamodb-rejected.png](../evidence/dynamodb-rejected.png) |

**Kết luận:** Đạt.

![E2E REJECTED - email yêu cầu duyệt](../evidence/email-approval-request-rejected.png)
*Ảnh [email-approval-request-rejected.png](../evidence/email-approval-request-rejected.png): Email yêu cầu duyệt `REQ-20261217-W3AB` (loại `PERSONAL`) gửi tới quản lý lúc `22:45`.*

![E2E REJECTED - callback](../evidence/e2e-rejected-callback.png)
*Ảnh [e2e-rejected-callback.png](../evidence/e2e-rejected-callback.png): Quản lý bấm Reject, `GET /decision` trả `decision = REJECTED` (`22:47`).*

![E2E REJECTED - Step Functions](../evidence/stepfunctions-rejected.png)
*Ảnh [stepfunctions-rejected.png](../evidence/stepfunctions-rejected.png): Execution `REQ-20261217-W3AB` `Succeeded`, Start `22:45:40`, End `22:47:29`, nhánh `PrepareRejected` được tô xanh.*

![E2E REJECTED - email kết quả](../evidence/email-result-rejected.jpg)
*Ảnh [email-result-rejected.jpg](../evidence/email-result-rejected.jpg): Nhân viên nhận email `[Leave Result] ... REQ-20261217-W3AB: REJECTED` lúc `22:47`.*

![E2E REJECTED - DynamoDB](../evidence/dynamodb-rejected.png)
*Ảnh [dynamodb-rejected.png](../evidence/dynamodb-rejected.png): Bảng `LeaveRequests` quét lúc `22:48:40`: `REQ-20261217-W3AB` có `status = REJECTED`, `taskToken = <empty>`.*

### 4.3. Kịch bản `OVERDUE` — `REQ-20261217-GV3E` (`590183819064`)

| Đầu vào | Kết quả mong đợi |
| :--- | :--- |
| Tạm đổi `TIMEOUT_SECONDS = 60` trên `SubmitLeaveFunction`, gửi đơn lý do `Test OVERDUE` và không bấm link nào, chạy xong đổi lại `300` | `SendApprovalEmail` hết hạn chờ, `Catch` `States.Timeout` chuyển sang `PrepareOverdue` → `FinalizeRequest`, DynamoDB `OVERDUE`, nhân viên nhận email |

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Kết quả thực tế | Minh chứng |
| :--- | :--- | :--- | :--- |
| Nhân viên nhận email kết quả | `22:07` | `[Leave Result] ... REQ-20261217-GV3E: OVERDUE`, ghi chú `Don nghi phep qua han phe duyet theo quy dinh`, `updatedAt = 2026-12-17T15:07:42.363Z` | [email-result-overdue.png](../evidence/email-result-overdue.png) |
| Step Functions | chụp `22:12` | `SendApprovalEmail` ở trạng thái *Caught error*, đi theo `Catch #1` sang `PrepareOverdue` → `FinalizeRequest` (2 nhánh thành công) → `WorkflowSucceeded` | [stepfunctions-overdue.png](../evidence/stepfunctions-overdue.png) |
| DynamoDB | quét lúc `22:27:17` | `status = OVERDUE`, `taskToken = <empty>` | [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) |

**Kết luận:** Đạt.

![E2E OVERDUE - email kết quả](../evidence/email-result-overdue.png)
*Ảnh [email-result-overdue.png](../evidence/email-result-overdue.png): Nhân viên nhận email `[Leave Result] ... REQ-20261217-GV3E: OVERDUE` lúc `22:07`.*

![E2E OVERDUE và ERROR - DynamoDB](../evidence/dynamodb-overdue-error.png)
*Ảnh [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png): Bảng `LeaveRequests` trên `590183819064` quét lúc `22:27:17`: `GV3E = OVERDUE`, `RU7N = ERROR`, `M8ES = APPROVED` (API-03), `8FQA = TIMED_OUT` (xem mục 7), mọi `taskToken = <empty>`. Bản ghi thử `REQ-20261216-GDSG` (UT-01) đã được dọn khỏi bảng trước lần quét này nên không xuất hiện.*

![E2E OVERDUE - Step Functions](../evidence/stepfunctions-overdue.png)
*Ảnh [stepfunctions-overdue.png](../evidence/stepfunctions-overdue.png): Execution `REQ-20261217-GV3E`: `SendApprovalEmail` *Caught error* → `PrepareOverdue` → `FinalizeRequest` → `WorkflowSucceeded` (`22:12`).*

### 4.4. Nhánh lỗi `ERROR` — `REQ-20261217-RU7N` (`590183819064`)

| Đầu vào | Kết quả mong đợi |
| :--- | :--- |
| Tạm đổi `MANAGER_TOPIC_ARN` của `SendApprovalEmailFunction` thành ARN không tồn tại, gửi đơn lý do `Test ERROR`, chạy xong khôi phục lại | `SendApprovalEmail` lỗi, `Catch` `States.ALL` chuyển sang `MarkErrorStatus` → `SystemErrorFail`, DynamoDB `ERROR`, không gửi email cho nhân viên |

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Kết quả thực tế | Minh chứng |
| :--- | :--- | :--- | :--- |
| Step Functions | chụp `22:23` | `SendApprovalEmail` *Caught error*, đi theo `Catch #2` sang `MarkErrorStatus` (thành công) → `SystemErrorFail` (*Failed*). Không đi vào `FinalizeRequest`, nên không gửi email cho nhân viên | [stepfunctions-error.png](../evidence/stepfunctions-error.png) |
| DynamoDB | quét lúc `22:27:17` | `status = ERROR`, `reviewerNote = He thong gap su co ...`, `taskToken = <empty>` | [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) |

**Kết luận:** Đạt.

![E2E ERROR - Step Functions](../evidence/stepfunctions-error.png)
*Ảnh [stepfunctions-error.png](../evidence/stepfunctions-error.png): Execution `REQ-20261217-RU7N`: `SendApprovalEmail` *Caught error* → `MarkErrorStatus` → `SystemErrorFail` (`22:23`).*

---

## 5. Tổng hợp kết quả

| Nhóm kiểm thử | Số ca | Đạt | Không đạt |
| :--- | :---: | :---: | :---: |
| Cấu hình tài nguyên (Role, Tags, biến môi trường) | 8 | 8 | 0 |
| Kiểm thử đơn vị 4 hàm Lambda | 5 | 5 | 0 |
| Kiểm thử tích hợp API Gateway (`201`, `400`, `409`) | 3 | 3 | 0 |
| Kiểm thử E2E (`APPROVED`, `REJECTED`, `OVERDUE`, `ERROR`) | 4 | 4 | 0 |
| **Tổng** | **20** | **20** | **0** |

Các ca chưa được kiểm thử trực tiếp ở Tuần 2: `400` của `GET /decision` (thiếu tham số), `409` của `POST /leaves` khi client tự gửi `requestId` trùng, và nhánh `500` khi `SendTaskSuccess` gặp lỗi tạm thời. Logic các nhánh này đã có trong mã nguồn ([chi tiết triển khai — mục 3](./1-implementation-details.md#3-cách-từng-hàm-lambda-xử-lý)) và sẽ được bổ sung kiểm thử ở Tuần 3.

---

## 6. Ảnh cấu hình biến môi trường, Tags và timeout

### 6.1. `SubmitLeaveFunction` (`590183819064`)

![SubmitLeaveFunction - Environment variables](../evidence/lambda-submit-leave-env.png)
*Ảnh [lambda-submit-leave-env.png](../evidence/lambda-submit-leave-env.png): Biến môi trường `STATE_MACHINE_ARN` (ARN thật), `TABLE_NAME`, `TIMEOUT_SECONDS = 300`, Last updated `21:46:22` ngày 16/12.*

![SubmitLeaveFunction - Tags](../evidence/lambda-submit-leave-tags.png)
*Ảnh [lambda-submit-leave-tags.png](../evidence/lambda-submit-leave-tags.png): `Tags (2)`: `Owner = 24110041_24110042`, `Project = LeaveWorkflow` (16/12 `20:14`).*

### 6.2. `ProcessApprovalCallbackFunction` (`590183819064`)

![ProcessApprovalCallbackFunction - Environment variables](../evidence/lambda-process-callback-env.png)
*Ảnh [lambda-process-callback-env.png](../evidence/lambda-process-callback-env.png): Biến môi trường `TABLE_NAME = LeaveRequests`, Last updated `20:32:21` ngày 16/12.*

![ProcessApprovalCallbackFunction - Tags](../evidence/lambda-process-callback-tags.png)
*Ảnh [lambda-process-callback-tags.png](../evidence/lambda-process-callback-tags.png): `Tags (2)` đủ `Owner`, `Project` (16/12 `20:34`).*

### 6.3. `SendApprovalEmailFunction` (`170159391325`)

![SendApprovalEmailFunction - Environment variables](../evidence/lambda-send-approval-email-env.png)
*Ảnh [lambda-send-approval-email-env.png](../evidence/lambda-send-approval-email-env.png): Biến môi trường `API_BASE_URL = TEMP` (tạm theo kế hoạch), `MANAGER_TOPIC_ARN`, `TABLE_NAME`, Last updated `22:29:34` ngày 16/12.*

![SendApprovalEmailFunction - Tags](../evidence/lambda-send-approval-email-tags.png)
*Ảnh [lambda-send-approval-email-tags.png](../evidence/lambda-send-approval-email-tags.png): `Tags (2)` đủ `Owner`, `Project` (16/12 `22:27`).*

### 6.4. `UpdateLeaveStatusFunction` (`170159391325`)

![UpdateLeaveStatusFunction - Environment variables](../evidence/lambda-update-leave-status-env.png)
*Ảnh [lambda-update-leave-status-env.png](../evidence/lambda-update-leave-status-env.png): Biến môi trường `TABLE_NAME = LeaveRequests`, Last updated `23:06:42` ngày 16/12.*

![UpdateLeaveStatusFunction - Tags](../evidence/lambda-update-leave-status-tags.png)
*Ảnh [lambda-update-leave-status-tags.png](../evidence/lambda-update-leave-status-tags.png): `Tags (2)` đủ `Owner`, `Project` (16/12 `23:07`).*

### 6.5. API Gateway và Step Functions

![API Gateway - Tags](../evidence/api-gateway-tags.png)
*Ảnh [api-gateway-tags.png](../evidence/api-gateway-tags.png): `LeaveApprovalAPI` endpoint `Regional`, `Tags (2)` (`590183819064`, 16/12 `20:51`).*

![Step Functions - Tags](../evidence/stepfunctions-tags.png)
*Ảnh [stepfunctions-tags.png](../evidence/stepfunctions-tags.png): `LeaveApprovalWorkflow` `Tags (2)`, Creation date `00:35:23` ngày 17/12 (`170159391325`, chụp `00:41`).*

### 6.6. Timeout `15s` của 4 hàm Lambda

Bốn ảnh tab *Configuration → General configuration* chụp bổ sung ngày 18/12 để đối chiếu việc tăng timeout từ `3s` lên `15s` theo kế hoạch.

![SubmitLeaveFunction - Timeout](../evidence/lambda-submit-leave-timeout.png)
*Ảnh [lambda-submit-leave-timeout.png](../evidence/lambda-submit-leave-timeout.png): `SubmitLeaveFunction` Timeout `15 secs`, Memory `128 MB` (`590183819064`, 18/12 `12:03`).*

![ProcessApprovalCallbackFunction - Timeout](../evidence/lambda-process-callback-timeout.png)
*Ảnh [lambda-process-callback-timeout.png](../evidence/lambda-process-callback-timeout.png): `ProcessApprovalCallbackFunction` Timeout `15 secs` (`590183819064`, 18/12 `12:04`).*

![SendApprovalEmailFunction - Timeout](../evidence/lambda-send-approval-email-timeout.png)
*Ảnh [lambda-send-approval-email-timeout.png](../evidence/lambda-send-approval-email-timeout.png): `SendApprovalEmailFunction` Timeout `15 secs`, Memory `128 MB` (`170159391325`, 18/12 `12:02`).*

![UpdateLeaveStatusFunction - Timeout](../evidence/lambda-update-leave-status-timeout.png)
*Ảnh [lambda-update-leave-status-timeout.png](../evidence/lambda-update-leave-status-timeout.png): `UpdateLeaveStatusFunction` Timeout `15 secs`, Memory `128 MB` (`170159391325`, 18/12 `12:02`).*

### 6.7. Tags của 2 SNS Topic (`590183819064`)

Hai Topic Tuyết Như bổ sung trên tài khoản `590183819064` ở Tuần 2, chụp tab *Tags* ngày 18/12. Hai Topic trên `170159391325` tạo từ Tuần 1, ảnh Tags xem tại [`week_1/evidence/`](../../week_1/evidence/).

![ManagerApprovalTopic - Tags](../evidence/sns-manager-approval-topic-tags-tuyetnhu.png)
*Ảnh [sns-manager-approval-topic-tags-tuyetnhu.png](../evidence/sns-manager-approval-topic-tags-tuyetnhu.png): `ManagerApprovalTopic` `Standard`, Topic owner `590183819064`, `Tags (2)`: `Owner = 24110041_24110042`, `Project = LeaveWorkflow` (18/12 `12:28`).*

![EmployeeNotificationTopic - Tags](../evidence/sns-employee-notification-topic-tags-tuyetnhu.png)
*Ảnh [sns-employee-notification-topic-tags-tuyetnhu.png](../evidence/sns-employee-notification-topic-tags-tuyetnhu.png): `EmployeeNotificationTopic` `Standard`, Topic owner `590183819064`, `Tags (2)` đủ `Owner`, `Project` (18/12 `12:27`).*

---

## 7. Vấn đề phát hiện khi đối chiếu minh chứng

| # | Vấn đề | Ảnh liên quan | Hướng xử lý |
| :---: | :--- | :--- | :--- |
| 1 | Bản ghi `REQ-20261216-8FQA` (đơn tạo ở ca API-02, không ai bấm duyệt) trên tài khoản `590183819064` có `status = TIMED_OUT`, không thuộc tập trạng thái hợp lệ (`PENDING` / `APPROVED` / `REJECTED` / `OVERDUE` / `ERROR`). Lần chạy `OVERDUE` ngày 17/12 (`REQ-20261217-GV3E`) đã ghi đúng `OVERDUE`, nên nhiều khả năng bản ghi này sinh ra từ một phiên bản ASL cũ trước khi đồng bộ. Trong ảnh [api-decision-409.png](../evidence/api-decision-409.png) (16/12), tab Gmail bên cạnh cho thấy email yêu cầu duyệt trên tài khoản này khi đó có tiêu đề bắt đầu bằng `[LeaveWorkflow] Yeu cau phe d...`, khác tiêu đề `[Leave Approval] Yeu cau duyet don nghi phep - ...` của mã nguồn hiện tại, tức tài khoản đang chạy phiên bản Lambda cũ. | [api-decision-409.png](../evidence/api-decision-409.png), [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) | Đối chiếu lịch sử execution của `REQ-20261216-8FQA` và định nghĩa ASL đang chạy trên `590183819064`, xóa hoặc ghi chú bản ghi dữ liệu thử này. |
| 2 | Trên `590183819064`, một subscription email vào `ManagerApprovalTopic` còn ở trạng thái `Pending confirmation` (các subscription dùng cho kiểm thử đều đã `Confirmed`). | [sns-subscriptions-tuyetnhu.png](../evidence/sns-subscriptions-tuyetnhu.png) | Xác nhận email hoặc xóa subscription thừa. |
| 3 | Tệp [`leave-approval-workflow.asl.json`](../src/step_functions/leave-approval-workflow.asl.json) chứa ARN thật của tài khoản `170159391325` thay vì placeholder `<..._ARN>` như kế hoạch đề ra. | — | Đã xử lý ở Tuần 3: tệp dùng placeholder `<SEND_APPROVAL_EMAIL_FUNCTION_ARN>`, `<UPDATE_LEAVE_STATUS_FUNCTION_ARN>`, `<EMPLOYEE_NOTIFICATION_TOPIC_ARN>`. |

---

[Chi tiết triển khai Tuần 2](./1-implementation-details.md) · [Trở về báo cáo Tuần 2](../README.md)
