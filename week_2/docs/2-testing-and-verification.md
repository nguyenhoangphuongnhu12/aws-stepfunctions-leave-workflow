# Kiểm thử & Xác minh — Tuần 2

Tài liệu tổng hợp các ca kiểm thử đã chạy thực tế trên hai tài khoản AWS Academy Learner Lab, kết quả quan sát được và ảnh minh chứng tương ứng tại [`week_2/evidence/`](../evidence/). Mọi kết quả dưới đây đều đối chiếu trực tiếp từ ảnh chụp (đồng hồ hệ thống `UTC+07:00`, Account ID và Region `us-east-1` hiển thị trên ảnh).

- **Tài khoản `590183819064`** (Huỳnh Trương Tuyết Như): kiểm thử `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction`, 2 tuyến API, E2E `OVERDUE` và nhánh lỗi `ERROR`.
- **Tài khoản `170159391325`** (Nguyễn Hoàng Phương Như): kiểm thử `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction`, E2E `APPROVED` và `REJECTED`.
- **Công cụ:** tab **Test** của Lambda Console, `curl` trên Windows Command Prompt, trình duyệt (bấm link trong email), Step Functions Console (Graph view), DynamoDB *Explore items*, hộp thư Gmail nhận email SNS.

---

## 1. Kiểm tra cấu hình tài nguyên

| Tài nguyên | Role `LabRole` | Tags (2) | Biến môi trường | Ảnh minh chứng |
| :--- | :---: | :---: | :--- | :--- |
| `SubmitLeaveFunction` (`590183819064`) | Đạt | Đạt | `STATE_MACHINE_ARN` (ARN thật), `TABLE_NAME`, `TIMEOUT_SECONDS = 300` | [role](../evidence/lambda-submit-leave-role.png), [tags](../evidence/lambda-submit-leave-tags.png), [env](../evidence/lambda-submit-leave-env.png) |
| `ProcessApprovalCallbackFunction` (`590183819064`) | Đạt | Đạt | `TABLE_NAME` | [role](../evidence/lambda-process-callback-role.png), [tags](../evidence/lambda-process-callback-tags.png), [env](../evidence/lambda-process-callback-env.png) |
| `SendApprovalEmailFunction` (`170159391325`) | Đạt | Đạt | `API_BASE_URL` (lúc chụp còn `TEMP`), `MANAGER_TOPIC_ARN`, `TABLE_NAME` | [role](../evidence/lambda-send-approval-email-role.png), [tags](../evidence/lambda-send-approval-email-tags.png), [env](../evidence/lambda-send-approval-email-env.png) |
| `UpdateLeaveStatusFunction` (`170159391325`) | Đạt | Đạt | `TABLE_NAME` | [role](../evidence/lambda-update-leave-status-role.png), [tags](../evidence/lambda-update-leave-status-tags.png), [env](../evidence/lambda-update-leave-status-env.png) |
| `LeaveApprovalAPI` (`590183819064`) | — | Đạt | Stage `prod`, tuyến `/decision GET`, `/leaves POST`, Lambda Proxy | [resources](../evidence/api-gateway-resources.png), [stage](../evidence/api-gateway-stage-prod.png), [tags](../evidence/api-gateway-tags.png) |
| `LeaveApprovalWorkflow` (`170159391325`) | Đạt | Đạt | `Standard`, trạng thái `Active` | [definition](../evidence/stepfunctions-definition.png), [tags](../evidence/stepfunctions-tags.png) |
| `LeaveRequests` (`170159391325`) | — | — | PK `requestId` (`String`), `On-demand`, `Active` | [overview](../evidence/dynamodb-leaverequests-phuongnhu.png) |
| SNS Subscriptions (`590183819064`) | — | — | Email `Confirmed` trên `ManagerApprovalTopic` và `EmployeeNotificationTopic` | [subscriptions](../evidence/sns-subscriptions-tuyetnhu.png) |

*Ghi chú:* Ảnh biến môi trường của `SendApprovalEmailFunction` được chụp lúc `22:29` ngày 16/12, khi `API_BASE_URL` còn là `TEMP` đúng theo bước 1 của kế hoạch. Liên kết trong email E2E ngày 17/12 đã trỏ tới URL thật của stage `prod`, chứng tỏ biến đã được cập nhật sau đó.

---

## 2. Kiểm thử đơn vị (Unit Test) từng hàm Lambda

| Mã ca | Hàm | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| UT-01 | `SubmitLeaveFunction` | Đơn hợp lệ (test event trên Console) | `201`, trả `requestId`, `status = PENDING` | `201`, `REQ-20261216-GDSG`, `PENDING`, `createdAt = 2026-12-16T14:48:43Z`; thời gian chạy `575 ms` | Đạt | [lambda-submit-leave-test.png](../evidence/lambda-submit-leave-test.png) |
| UT-02 | `ProcessApprovalCallbackFunction` | `requestId = REQ-20261216-DEMO`, token không khớp | `409`, không gọi `SendTaskSuccess` | `409`, `Don nghi phep da duoc xu ly, sai taskToken hoac da qua han` | Đạt | [lambda-process-callback-test.png](../evidence/lambda-process-callback-test.png) |
| UT-03 | `SendApprovalEmailFunction` | `requestId = REQ-20261216-SKBY`, `taskToken = DUMMY-TOKEN-001` | Lưu token, gửi email qua SNS, trả `messageId` | Thành công, trả `messageId`, `Da luu taskToken va gui email yeu cau phe duyet`; thời gian chạy `530 ms` | Đạt | [lambda-send-approval-email-test.png](../evidence/lambda-send-approval-email-test.png) |
| UT-04 | `SendApprovalEmailFunction` (kiểm tra email) | Như UT-03 | Quản lý nhận email đủ thông tin đơn và 2 liên kết Approve/Reject | Email `[Leave Approval] Yeu cau duyet don nghi phep - REQ-20261216-SKBY` nhận lúc `00:07` ngày 17/12, có đủ mã đơn, nhân viên, loại phép, thời gian, lý do, 2 liên kết (`TEMP/decision?...`, vì `API_BASE_URL` lúc đó còn tạm) | Đạt | [email-approval-request-test.png](../evidence/email-approval-request-test.png) |
| UT-05 | `UpdateLeaveStatusFunction` | `requestId = REQ-20261216-SKBY`, `status = APPROVED`, `updatedAt = 2026-12-16T17:10:00Z` | Cập nhật `APPROVED`, xóa rỗng `taskToken` | `Da cap nhat trang thai APPROVED va xoa rong taskToken`; DynamoDB ghi `APPROVED`, `taskToken = <empty>` | Đạt | [lambda-update-leave-status-test.png](../evidence/lambda-update-leave-status-test.png), [dynamodb-approved.png](../evidence/dynamodb-approved.png) |

---

## 3. Kiểm thử API Gateway (`590183819064`)

| Mã ca | Tuyến | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| API-01 | `POST /leaves` | Body chỉ có `employeeId` | `400`, liệt kê đủ trường thiếu | `HTTP/1.1 400 Bad Request` lúc `15:34:21 GMT`; `details` liệt kê 7 trường thiếu (`employeeName`, `employeeEmail`, `managerEmail`, `leaveType`, `startDate`, `endDate`, `reason`) | Đạt | [api-post-leaves-400.png](../evidence/api-post-leaves-400.png) |
| API-02 | `POST /leaves` | Đơn đầy đủ `ANNUAL` 20–21/12 | `201`, `PENDING` | `HTTP/1.1 201 Created` lúc `15:35:37 GMT`; `REQ-20261216-8FQA`, `PENDING`; header `Access-Control-Allow-Origin: *` | Đạt | [api-post-leaves-201.png](../evidence/api-post-leaves-201.png) |
| API-03 | `GET /decision` | Bấm lại link `APPROVED` của `REQ-20261216-M8ES` sau khi đơn đã được duyệt | `409`, không đổi trạng thái đơn | `409`, `Don nghi phep da duoc xu ly, sai taskToken hoac da qua han`; DynamoDB vẫn giữ `APPROVED` | Đạt | [api-decision-409.png](../evidence/api-decision-409.png), [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) |

---

## 4. Kiểm thử đầu-cuối (End-to-End)

### 4.1. Kịch bản `APPROVED` — `REQ-20261217-ZFFL` (`170159391325`)

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Quan sát | Minh chứng |
| :--- | :--- | :--- | :--- |
| Gửi đơn `ANNUAL` 19–21/12 | `22:31` | Quản lý nhận email yêu cầu duyệt, liên kết trỏ tới `.../prod/decision?requestId=REQ-20261217-ZFFL&decision=APPROVED&taskToken=...` | [email-approval-request-approved.png](../evidence/email-approval-request-approved.png) |
| Quản lý bấm **Approve** | `22:34` | `200`: `Da ghi nhan quyet dinh phe duyet`, `decision = APPROVED`, `updatedAt = 2026-12-17T15:34:20Z` | [e2e-approved-callback.png](../evidence/e2e-approved-callback.png) |
| Step Functions | kết thúc `22:34:22` | `Succeeded`, thời lượng `00:02:52.331`, 10 state transitions; đi qua `SendApprovalEmail` → `CheckDecision` → `PrepareApproved` → `FinalizeRequest` → `WorkflowSucceeded` | [stepfunctions-approved.png](../evidence/stepfunctions-approved.png) |
| Nhân viên nhận email kết quả | `22:34` | `[Leave Result] Ket qua don nghi phep REQ-20261217-ZFFL: APPROVED`, ghi chú `Quan ly ... da phe duyet qua email` | [email-result-approved.jpg](../evidence/email-result-approved.jpg) |
| DynamoDB | quét lúc `22:41:54` | `status = APPROVED`, `taskToken = <empty>`, `updatedAt = 2026-12-17T15:34:20Z` | [dynamodb-approved.png](../evidence/dynamodb-approved.png) |

**Kết luận:** Đạt.

### 4.2. Kịch bản `REJECTED` — `REQ-20261217-W3AB` (`170159391325`)

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Quan sát | Minh chứng |
| :--- | :--- | :--- | :--- |
| Gửi đơn `PERSONAL` 21–22/12 | bắt đầu `22:45:40` | Quản lý nhận email yêu cầu duyệt lúc `22:45` | [email-approval-request-rejected.png](../evidence/email-approval-request-rejected.png) |
| Quản lý bấm **Reject** | `22:47` | `200`, `decision = REJECTED`, `reviewerNote = Quan ly ... da tu choi qua email`, `updatedAt = 2026-12-17T15:47:27Z` | [e2e-rejected-callback.png](../evidence/e2e-rejected-callback.png) |
| Step Functions | kết thúc `22:47:29` | `Succeeded`, thời lượng `00:01:48.846`, 10 state transitions; nhánh `PrepareRejected` → `FinalizeRequest` | [stepfunctions-rejected.png](../evidence/stepfunctions-rejected.png) |
| Nhân viên nhận email kết quả | `22:47` | `[Leave Result] ... REQ-20261217-W3AB: REJECTED` | [email-result-rejected.jpg](../evidence/email-result-rejected.jpg) |
| DynamoDB | quét lúc `22:48:40` | `status = REJECTED`, `taskToken = <empty>`, `updatedAt = 2026-12-17T15:47:27Z` | [dynamodb-rejected.png](../evidence/dynamodb-rejected.png) |

**Kết luận:** Đạt.

### 4.3. Kịch bản `OVERDUE` — `REQ-20261217-GV3E` (`590183819064`)

Cách giả lập theo kế hoạch: tạm đổi `TIMEOUT_SECONDS = 60` trên `SubmitLeaveFunction`, gửi đơn và không bấm link nào, chạy xong đổi lại `300`.

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Quan sát | Minh chứng |
| :--- | :--- | :--- | :--- |
| Step Functions | chụp `22:12` | `SendApprovalEmail` ở trạng thái *Caught error* (`States.Timeout`, `Catch #1`) → `PrepareOverdue` → `FinalizeRequest` (2 nhánh thành công) → `WorkflowSucceeded` | [stepfunctions-overdue.png](../evidence/stepfunctions-overdue.png) |
| Nhân viên nhận email kết quả | `22:07` | `[Leave Result] ... REQ-20261217-GV3E: OVERDUE`, ghi chú `Don nghi phep qua han phe duyet theo quy dinh`, `updatedAt = 2026-12-17T15:07:42.363Z` | [email-result-overdue.png](../evidence/email-result-overdue.png) |
| DynamoDB | quét lúc `22:27:17` | `status = OVERDUE`, `taskToken = <empty>` | [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) |

**Kết luận:** Đạt.

### 4.4. Nhánh lỗi `ERROR` — `REQ-20261217-RU7N` (`590183819064`)

Cách giả lập theo kế hoạch: tạm đổi `MANAGER_TOPIC_ARN` của `SendApprovalEmailFunction` thành ARN không tồn tại, gửi đơn, chạy xong khôi phục lại.

| Bước | Thời điểm (`UTC+07:00`, 17/12) | Quan sát | Minh chứng |
| :--- | :--- | :--- | :--- |
| Step Functions | chụp `22:23` | `SendApprovalEmail` *Caught error* (`Catch #2`, `States.ALL`) → `MarkErrorStatus` (thành công) → `SystemErrorFail` (*Failed*); không đi vào `FinalizeRequest`, nên không gửi email cho nhân viên | [stepfunctions-error.png](../evidence/stepfunctions-error.png) |
| DynamoDB | quét lúc `22:27:17` | `status = ERROR`, `reviewerNote = He thong gap su co ...`, `taskToken = <empty>` | [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) |

**Kết luận:** Đạt.

---

## 5. Tổng hợp kết quả

| Nhóm kiểm thử | Số ca | Đạt | Không đạt |
| :--- | :---: | :---: | :---: |
| Cấu hình tài nguyên (Role, Tags, biến môi trường) | 8 | 8 | 0 |
| Kiểm thử đơn vị Lambda | 5 | 5 | 0 |
| Kiểm thử API Gateway (`201`, `400`, `409`) | 3 | 3 | 0 |
| Kiểm thử E2E (`APPROVED`, `REJECTED`, `OVERDUE`, `ERROR`) | 4 | 4 | 0 |
| **Tổng** | **20** | **20** | **0** |

Các ca chưa được kiểm thử trực tiếp ở Tuần 2: `400` của `GET /decision` (thiếu tham số), `409` của `POST /leaves` khi client tự gửi `requestId` trùng, và nhánh `500` khi `SendTaskSuccess` gặp lỗi tạm thời. Logic các nhánh này đã có trong mã nguồn ([chi tiết triển khai — mục 3](./1-implementation-details.md#3-mã-nguồn-các-hàm-lambda)) và sẽ được bổ sung kiểm thử ở Tuần 3.

---

## 6. Vấn đề phát hiện khi đối chiếu minh chứng

| # | Vấn đề | Ảnh liên quan | Hướng xử lý |
| :---: | :--- | :--- | :--- |
| 1 | Bản ghi `REQ-20261216-8FQA` (đơn tạo ở ca API-02, không ai bấm duyệt) trên tài khoản `590183819064` có `status = TIMED_OUT`, không thuộc tập trạng thái hợp lệ (`PENDING` / `APPROVED` / `REJECTED` / `OVERDUE` / `ERROR`). Lần chạy `OVERDUE` ngày 17/12 (`REQ-20261217-GV3E`) đã ghi đúng `OVERDUE`, nên nhiều khả năng bản ghi này sinh ra từ một phiên bản ASL cũ trước khi đồng bộ. | [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) | Đối chiếu lịch sử execution của `REQ-20261216-8FQA` và định nghĩa ASL đang chạy trên `590183819064`; xóa hoặc ghi chú bản ghi dữ liệu thử này. |
| 2 | Trên `590183819064`, một subscription email vào `ManagerApprovalTopic` còn ở trạng thái `Pending confirmation` (các subscription dùng cho kiểm thử đều đã `Confirmed`). | [sns-subscriptions-tuyetnhu.png](../evidence/sns-subscriptions-tuyetnhu.png) | Xác nhận email hoặc xóa subscription thừa. |
| 3 | Tệp [`leave-approval-workflow.asl.json`](../src/step_functions/leave-approval-workflow.asl.json) chứa ARN thật của tài khoản `170159391325` thay vì placeholder `<..._ARN>` như kế hoạch đề ra. | — | Thay bằng placeholder, hoặc ghi rõ hướng dẫn thay Account ID khi triển khai. |

---

[Chi tiết triển khai Tuần 2](./1-implementation-details.md) · [Trở về báo cáo Tuần 2](../README.md)
