# Tuần 2 - Triển khai các tính năng cốt lõi trên AWS và kiểm tra từng thành phần


**Ngày chuẩn bị:** 15/12/2026. Tài liệu trình bày chi tiết quá trình triển khai thiết kế Tuần 1 lên AWS. Bao gồm 4 hàm Lambda (Python boto3), State Machine `LeaveApprovalWorkflow` (ASL), REST API `LeaveApprovalAPI` và cách kết nối chúng với bảng DynamoDB `LeaveRequests` cùng 2 SNS Topic từ Tuần 1.

**Ngày hoàn thành:** 18/12/2026

**Nhóm thực hiện:**
- Huỳnh Trương Tuyết Như - 24110041 (dự kiến 10h/tuần)
- Nguyễn Hoàng Phương Như - 24110042 (dự kiến 10h/tuần)

**Môi trường áp dụng:** AWS Academy Learner Lab

**Cấu hình dự án:** Vùng triển khai `us-east-1`, sử dụng `LabRole`, gắn thẻ `Project: LeaveWorkflow` và `Owner: 24110041_24110042`

**Tài liệu đối chiếu:** [Lược đồ dữ liệu dùng chung](../../docs/data-schema.md), [Kiến trúc & dữ liệu Tuần 1](../../week_1/docs/2-architecture-and-data.md), [Kế hoạch Tuần 2](../0-plan.md)

Mọi mốc giờ trong tài liệu lấy từ đồng hồ hệ thống trên ảnh minh chứng (`UTC+07:00`) hoặc từ các trường *Last updated*, *Creation date*, *Active deployment* hiển thị trong ảnh.

---

## 1. Luồng xử lý đã triển khai

Sơ đồ dưới đây do AWS Step Functions dựng từ định nghĩa ASL đã triển khai:

![Sơ đồ State Machine LeaveApprovalWorkflow](../evidence/stepfunctions-workflow-graph.png)

| Ký hiệu trên sơ đồ | Ý nghĩa |
| :--- | :--- |
| `Catch #1` tại `SendApprovalEmail` | Quá hạn duyệt (`States.Timeout`), chuyển sang `PrepareOverdue` |
| `Catch #2` tại `SendApprovalEmail` | Lỗi khác (`States.ALL`), chuyển sang `MarkErrorStatus` |
| `Default` tại `CheckDecision` | Quyết định không hợp lệ, chuyển sang `MarkErrorStatus` |
| `Catch #1` tại `FinalizeRequest` | Vẫn lỗi sau 3 lần thử lại, chuyển sang `MarkErrorStatus` |
| `Catch #1` tại `MarkErrorStatus` | Ghi trạng thái `ERROR` thất bại, kết thúc tại `SystemErrorFail` |

Luồng tổng thể từ lúc nhân viên nộp đơn đến khi quản lý duyệt xem tại [sơ đồ kiến trúc](../../week_1/diagrams/architecture-diagram.png).

---

## 2. Tài nguyên đã khởi tạo trên hai tài khoản

Hai thành viên dựng song song trọn bộ 9 tài nguyên trên tài khoản Learner Lab của mình. Ảnh cấu hình chỉ chụp trên tài khoản của người phụ trách tài nguyên đó. Ở tài khoản còn lại, tài nguyên được chứng minh gián tiếp qua ảnh kiểm thử E2E chạy trên chính tài khoản ấy.

| Dịch vụ | Tên tài nguyên | Cấu hình chính | `590183819064` (Tuyết Như) | `170159391325` (Phương Như) |
| :--- | :--- | :--- | :--- | :--- |
| DynamoDB | `LeaveRequests` | PK `requestId` (`String`), `On-demand` | Có (tạo ở Tuần 1), xem [minh chứng Tuần 1](../../week_1/evidence/dynamodb-leaverequests-overview.png) | Có (bổ sung Tuần 2), [dynamodb-leaverequests-phuongnhu.png](../evidence/dynamodb-leaverequests-phuongnhu.png) |
| SNS | `ManagerApprovalTopic` | `Standard`, subscription email `Confirmed` | Có (bổ sung Tuần 2), [subscriptions](../evidence/sns-subscriptions-tuyetnhu.png), [tags](../evidence/sns-manager-approval-topic-tags-tuyetnhu.png) | Có (tạo ở Tuần 1), xem [minh chứng Tuần 1](../../week_1/evidence/manager-approval-topics-tags.png) |
| SNS | `EmployeeNotificationTopic` | `Standard`, subscription email `Confirmed` | Có (bổ sung Tuần 2), [subscriptions](../evidence/sns-subscriptions-tuyetnhu.png), [tags](../evidence/sns-employee-notification-topic-tags-tuyetnhu.png) | Có (tạo ở Tuần 1), xem [minh chứng Tuần 1](../../week_1/evidence/employee-notification-topic-tags.png) |
| Lambda | `SubmitLeaveFunction` | Python, `LabRole`, timeout `15s`, Tags | Có, [role](../evidence/lambda-submit-leave-role.png), [tags](../evidence/lambda-submit-leave-tags.png), [env](../evidence/lambda-submit-leave-env.png), [timeout](../evidence/lambda-submit-leave-timeout.png) | Có, thấy qua [stepfunctions-approved.png](../evidence/stepfunctions-approved.png) |
| Lambda | `ProcessApprovalCallbackFunction` | Python, `LabRole`, timeout `15s`, Tags | Có, [role](../evidence/lambda-process-callback-role.png), [tags](../evidence/lambda-process-callback-tags.png), [env](../evidence/lambda-process-callback-env.png), [timeout](../evidence/lambda-process-callback-timeout.png) | Có, thấy qua [e2e-approved-callback.png](../evidence/e2e-approved-callback.png) |
| Lambda | `SendApprovalEmailFunction` | Python, `LabRole`, timeout `15s`, Tags | Có, thấy qua [stepfunctions-overdue.png](../evidence/stepfunctions-overdue.png) | Có, [role](../evidence/lambda-send-approval-email-role.png), [tags](../evidence/lambda-send-approval-email-tags.png), [env](../evidence/lambda-send-approval-email-env.png), [timeout](../evidence/lambda-send-approval-email-timeout.png) |
| Lambda | `UpdateLeaveStatusFunction` | Python, `LabRole`, timeout `15s`, Tags | Có, thấy qua [dynamodb-overdue-error.png](../evidence/dynamodb-overdue-error.png) | Có, [role](../evidence/lambda-update-leave-status-role.png), [tags](../evidence/lambda-update-leave-status-tags.png), [env](../evidence/lambda-update-leave-status-env.png), [timeout](../evidence/lambda-update-leave-status-timeout.png) |
| Step Functions | `LeaveApprovalWorkflow` | `Standard`, `LabRole`, Tags | Có, thấy qua [stepfunctions-overdue.png](../evidence/stepfunctions-overdue.png) | Có, [definition](../evidence/stepfunctions-definition.png), [tags](../evidence/stepfunctions-tags.png) |
| API Gateway | `LeaveApprovalAPI` | `REST API` (Regional), `Lambda Proxy Integration`, stage `prod`, Tags | Có, [resources](../evidence/api-gateway-resources.png), [stage](../evidence/api-gateway-stage-prod.png), [tags](../evidence/api-gateway-tags.png) | Có, thấy qua [e2e-approved-callback.png](../evidence/e2e-approved-callback.png) |

Tài nguyên tạo từ Tuần 1 (bảng `LeaveRequests` trên `590183819064`, 2 SNS Topic trên `170159391325`) liên kết dẫn về [`week_1/evidence/`](../../week_1/evidence/).

### 2.1. Mốc thời gian theo ảnh minh chứng

| Thời điểm trên ảnh (`UTC+07:00`) | Tài khoản | Tài nguyên | Nội dung ảnh | Minh chứng |
| :--- | :---: | :--- | :--- | :--- |
| 16/12 `20:14` | `590183819064` | `SubmitLeaveFunction` | `Tags (2)` đủ `Owner`, `Project` | [lambda-submit-leave-tags.png](../evidence/lambda-submit-leave-tags.png) |
| 16/12 `20:32` | `590183819064` | `ProcessApprovalCallbackFunction` | `TABLE_NAME = LeaveRequests`, *Last updated* `20:32:21` | [lambda-process-callback-env.png](../evidence/lambda-process-callback-env.png) |
| 16/12 `20:34` | `590183819064` | `ProcessApprovalCallbackFunction` | `Tags (2)` | [lambda-process-callback-tags.png](../evidence/lambda-process-callback-tags.png) |
| 16/12 `20:51` | `590183819064` | `LeaveApprovalAPI` | Endpoint `Regional`, `Tags (2)` | [api-gateway-tags.png](../evidence/api-gateway-tags.png) |
| 16/12 `21:03` | `590183819064` | `LeaveApprovalAPI` | Cây tài nguyên `/decision GET`, `/leaves POST`, `Proxy integration`, Authorization `NONE`, API key `False` | [api-gateway-resources.png](../evidence/api-gateway-resources.png) |
| 16/12 `21:05` | `590183819064` | `LeaveApprovalAPI` | Deploy stage `prod`, *Active deployment* `21:05`, Invoke URL `.../prod` | [api-gateway-stage-prod.png](../evidence/api-gateway-stage-prod.png) |
| 16/12 `21:46` | `590183819064` | `SubmitLeaveFunction` | `STATE_MACHINE_ARN` thật, `TABLE_NAME`, `TIMEOUT_SECONDS = 300`, *Last updated* `21:46:22` | [lambda-submit-leave-env.png](../evidence/lambda-submit-leave-env.png) |
| 16/12 `22:17` | `170159391325` | `LeaveRequests` | Bảng `Active`, PK `requestId (String)`, `On-demand` | [dynamodb-leaverequests-phuongnhu.png](../evidence/dynamodb-leaverequests-phuongnhu.png) |
| 16/12 `22:27` | `170159391325` | `SendApprovalEmailFunction` | `Tags (2)` | [lambda-send-approval-email-tags.png](../evidence/lambda-send-approval-email-tags.png) |
| 16/12 `22:29` | `170159391325` | `SendApprovalEmailFunction` | `API_BASE_URL = TEMP`, `MANAGER_TOPIC_ARN`, `TABLE_NAME`, *Last updated* `22:29:34` | [lambda-send-approval-email-env.png](../evidence/lambda-send-approval-email-env.png) |
| 16/12 `22:40` | `170159391325` | `SendApprovalEmailFunction` | Execution role `LabRole` | [lambda-send-approval-email-role.png](../evidence/lambda-send-approval-email-role.png) |
| 16/12 `23:06` | `170159391325` | `UpdateLeaveStatusFunction` | `TABLE_NAME = LeaveRequests` (*Last updated* `23:06:42`), Execution role `LabRole` | [env](../evidence/lambda-update-leave-status-env.png), [role](../evidence/lambda-update-leave-status-role.png) |
| 16/12 `23:07` | `170159391325` | `UpdateLeaveStatusFunction` | `Tags (2)` | [lambda-update-leave-status-tags.png](../evidence/lambda-update-leave-status-tags.png) |
| 16/12 `23:10` | `590183819064` | SNS Subscriptions | Email trên `ManagerApprovalTopic` và `EmployeeNotificationTopic` ở trạng thái `Confirmed` (riêng 1 subscription `24110042@...` trên `ManagerApprovalTopic` còn `Pending confirmation`) | [sns-subscriptions-tuyetnhu.png](../evidence/sns-subscriptions-tuyetnhu.png) |
| 17/12 `00:35:23` | `170159391325` | `LeaveApprovalWorkflow` | *Creation date* của State Machine (`Standard`, `LabRole`, `Active`) | [stepfunctions-tags.png](../evidence/stepfunctions-tags.png) |
| 17/12 `00:41` | `170159391325` | `LeaveApprovalWorkflow` | `Tags (2)` | [stepfunctions-tags.png](../evidence/stepfunctions-tags.png) |
| 17/12 `00:43` | `170159391325` | `LeaveApprovalWorkflow` | Tab *Definition* và sơ đồ Graph | [stepfunctions-definition.png](../evidence/stepfunctions-definition.png) |
| 17/12 `10:30` | `590183819064` | `SubmitLeaveFunction` | Execution role `LabRole` | [lambda-submit-leave-role.png](../evidence/lambda-submit-leave-role.png) |
| 17/12 `10:31` | `590183819064` | `ProcessApprovalCallbackFunction` | Execution role `LabRole` | [lambda-process-callback-role.png](../evidence/lambda-process-callback-role.png) |
| 18/12 `12:02` | `170159391325` | `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction` | Tab *General configuration*: Timeout `15 secs` | [send-approval-email](../evidence/lambda-send-approval-email-timeout.png), [update-leave-status](../evidence/lambda-update-leave-status-timeout.png) |
| 18/12 `12:03` | `590183819064` | `SubmitLeaveFunction` | Tab *General configuration*: Timeout `15 secs` | [lambda-submit-leave-timeout.png](../evidence/lambda-submit-leave-timeout.png) |
| 18/12 `12:04` | `590183819064` | `ProcessApprovalCallbackFunction` | Tab *General configuration*: Timeout `15 secs` | [lambda-process-callback-timeout.png](../evidence/lambda-process-callback-timeout.png) |
| 18/12 `12:27 – 12:28` | `590183819064` | `EmployeeNotificationTopic`, `ManagerApprovalTopic` | Tab *Tags*: `Tags (2)` đủ `Owner`, `Project`, Topic owner `590183819064`, `Standard` | [employee](../evidence/sns-employee-notification-topic-tags-tuyetnhu.png), [manager](../evidence/sns-manager-approval-topic-tags-tuyetnhu.png) |

### 2.2. Cấu hình 4 hàm Lambda trên Console

Mỗi hàm được tạo theo cùng một trình tự trên Lambda Console:

1. **Create function** → *Author from scratch*, đặt đúng tên hàm, runtime Python, *Execution role* chọn *Use an existing role* → `LabRole`.
2. Dán mã nguồn từ [`week_2/src/lambda/`](../src/lambda/) vào tab **Code**, bấm **Deploy**.
3. **Configuration → General configuration:** tăng timeout từ `3s` mặc định lên `15s`.
4. **Configuration → Environment variables:** khai báo biến theo [bảng 2.2 của `data-schema.md`](../../docs/data-schema.md).
5. **Configuration → Tags:** thêm `Project = LeaveWorkflow`, `Owner = 24110041_24110042`.

Giá trị thực tế của biến môi trường chỉ khác quy ước ở thứ tự nhập:

| Hàm Lambda | Biến môi trường | Thực tế khi triển khai | Minh chứng |
| :--- | :--- | :--- | :--- |
| `SubmitLeaveFunction` | `TABLE_NAME`, `STATE_MACHINE_ARN`, `TIMEOUT_SECONDS` | Tạo với `STATE_MACHINE_ARN = TEMP`, có State Machine thì đổi sang ARN thật (ảnh lúc `21:46` ngày 16/12). `TIMEOUT_SECONDS = 300`, tạm đổi `60` khi test `OVERDUE` rồi trả lại | [lambda-submit-leave-env.png](../evidence/lambda-submit-leave-env.png) |
| `ProcessApprovalCallbackFunction` | `TABLE_NAME` | `LeaveRequests` | [lambda-process-callback-env.png](../evidence/lambda-process-callback-env.png) |
| `SendApprovalEmailFunction` | `TABLE_NAME`, `MANAGER_TOPIC_ARN`, `API_BASE_URL` | Ảnh lúc `22:29` ngày 16/12 còn `API_BASE_URL = TEMP`. Liên kết trong email E2E ngày 17/12 đã trỏ tới `.../prod/decision`, tức biến đã được cập nhật sau đó | [lambda-send-approval-email-env.png](../evidence/lambda-send-approval-email-env.png), [email-approval-request-approved.png](../evidence/email-approval-request-approved.png) |
| `UpdateLeaveStatusFunction` | `TABLE_NAME` | `LeaveRequests` | [lambda-update-leave-status-env.png](../evidence/lambda-update-leave-status-env.png) |

---

## 3. Cách từng hàm Lambda xử lý

Toàn bộ mã nguồn nằm tại [`week_2/src/lambda/`](../src/lambda/). Mã không gán cứng ARN, URL hay khóa truy cập, mọi cấu hình đọc từ biến môi trường.

### 3.1. `SubmitLeaveFunction` — [`submit_leave.py`](../src/lambda/submit_leave.py)

**Phụ trách:** Huỳnh Trương Tuyết Như · **Kích hoạt bởi:** `POST /leaves`

1. **Đọc body:** nhận `body` dạng chuỗi JSON từ API Gateway (Lambda Proxy), hoặc nhận trực tiếp object khi chạy thử trên Console.
2. **Kiểm tra dữ liệu:** 8 trường bắt buộc phải là chuỗi khác rỗng, email đúng định dạng, `leaveType` thuộc `ANNUAL` / `SICK` / `PERSONAL` (tự chuyển chữ hoa), ngày theo `YYYY-MM-DD` và `startDate ≤ endDate`. Hàm gom **toàn bộ** lỗi vào mảng `details` rồi trả `400` một lần.
3. **Sinh mã đơn:** `REQ-YYYYMMDD-XXXX`, 4 ký tự cuối lấy ngẫu nhiên bằng `secrets.choice` từ bảng chữ đã bỏ các ký tự dễ nhầm (`0`, `O`, `1`, `I`). Nếu client tự gửi `requestId` thì phải khớp `^[A-Za-z0-9_-]{3,64}$`.
4. **Ghi DynamoDB:** `PutItem` kèm `ConditionExpression = attribute_not_exists(requestId)`. Trùng mã tự sinh thì sinh lại, tối đa 5 lần, trùng mã do client gửi thì trả `409`. Bản ghi tạo theo [lược đồ `LeaveRequests`](../../docs/data-schema.md) với `status = PENDING`, `taskToken = ""` và `executionArn` ghép trước từ `requestId`.
5. **Khởi chạy State Machine:** `StartExecution` với `name = requestId`, input kèm `timeoutSeconds` (số nguyên đọc từ `TIMEOUT_SECONDS`, mặc định `300`). Nếu ARN thật trả về khác ARN đã ghép thì cập nhật lại `executionArn`.
6. **Xử lý lỗi:** `StartExecution` lỗi (cả `ClientError` lẫn `BotoCoreError` như lỗi mạng hoặc ARN rỗng) thì chuyển đơn sang `ERROR` (chỉ khi còn `PENDING`) và trả `500`.

| Mã HTTP | Trường hợp |
| :---: | :--- |
| `201` | Đã lưu đơn `PENDING` và khởi chạy quy trình |
| `400` | Body rỗng, sai JSON, thiếu hoặc sai trường, `requestId` tự gửi không hợp lệ |
| `409` | `requestId` do client gửi đã tồn tại |
| `500` | Thiếu `TABLE_NAME`, lỗi ghi DynamoDB, hoặc không khởi chạy được Step Functions |

### 3.2. `ProcessApprovalCallbackFunction` — [`process_approval_callback.py`](../src/lambda/process_approval_callback.py)

**Phụ trách:** Huỳnh Trương Tuyết Như · **Kích hoạt bởi:** `GET /decision?requestId=...&decision=...&taskToken=...`

1. **Đọc tham số** từ `queryStringParameters` (hoặc từ event trực tiếp khi test Console). `decision` chuẩn hóa chữ hoa, chỉ nhận `APPROVED` / `REJECTED`, `taskToken` không được rỗng, nếu không thì trả `400`.
2. **Khóa đơn chống duyệt trùng** bằng một lệnh `UpdateItem` có điều kiện:

   ```python
   update_resp = table.update_item(
       Key={"requestId": request_id},
       UpdateExpression="SET taskToken = :empty_token, updatedAt = :upd",
       ConditionExpression="#status = :pending AND taskToken = :token",
       ExpressionAttributeNames={"#status": "status"},
       ExpressionAttributeValues={
           ":empty_token": "",
           ":upd": now_iso,
           ":pending": "PENDING",
           ":token": task_token,
       },
       ReturnValues="ALL_NEW",
   )
   ```

   Lệnh chỉ thành công khi đơn còn `PENDING` **và** `taskToken` gửi lên khớp token đang lưu. Khi thành công, token bị xóa rỗng ngay trong cùng lệnh ghi, `status` vẫn giữ `PENDING` (trạng thái cuối do `UpdateLeaveStatusFunction` ghi sau). Vì kiểm tra và ghi diễn ra nguyên tử trên DynamoDB, lượt bấm thứ hai (kể cả bấm gần như cùng lúc, hoặc bấm Reject sau khi đã bấm Approve) sẽ gặp `ConditionalCheckFailedException` và nhận `409`. `ReturnValues = ALL_NEW` trả lại bản ghi để lấy `managerEmail`.
3. **Sinh `reviewerNote`:** `Quan ly <managerEmail> da phe duyet qua email` hoặc `Quan ly <managerEmail> da tu choi qua email`.
4. **Đánh thức luồng:** `SendTaskSuccess` với output gồm `requestId`, `decision`, `reviewerNote`, `updatedAt` (cấu trúc xem [`data-schema.md` mục 4.4](../../docs/data-schema.md)).
5. **Xử lý lỗi `SendTaskSuccess`:**
   - `InvalidToken`, `TaskDoesNotExist`, `TaskTimedOut` → trả `409` (liên kết hết hiệu lực hoặc đơn đã quá hạn).
   - Lỗi tạm thời khác → ghi trả `taskToken` cũ (chỉ khi đơn còn `PENDING`) rồi trả `500`, để quản lý bấm lại được.

| Mã HTTP | Trường hợp |
| :---: | :--- |
| `200` | Ghi nhận quyết định, luồng Step Functions chạy tiếp |
| `400` | Thiếu `requestId`, `taskToken` rỗng, hoặc `decision` không hợp lệ |
| `409` | Bấm lại link, sai `taskToken`, đơn đã xử lý hoặc đã quá hạn |
| `500` | Thiếu `TABLE_NAME`, lỗi DynamoDB, lỗi tạm thời khi gọi Step Functions |

### 3.3. `SendApprovalEmailFunction` — [`send_approval_email_function.py`](../src/lambda/send_approval_email_function.py)

**Phụ trách:** Nguyễn Hoàng Phương Như · **Kích hoạt bởi:** bước `SendApprovalEmail` (`lambda:invoke.waitForTaskToken`)

1. Nhận `requestId`, `taskToken` (`$$.Task.Token`) và thông tin đơn từ `Payload`. Thiếu `requestId` hoặc `taskToken` thì ném `ValueError` để Step Functions bắt lỗi.
2. **Lưu `taskToken` trước khi gửi email:** `UpdateItem` có điều kiện `#status = :pending`, nên email chỉ được gửi khi đơn còn chờ duyệt.
3. **Ghép liên kết duyệt:** mã hóa token bằng `urllib.parse.quote(task_token, safe="")` (token chứa ký tự `+`, `/`, `=`), tạo 2 URL `{API_BASE_URL}/decision?requestId=...&decision=APPROVED|REJECTED&taskToken=...`.
4. **Gửi email:** `sns.publish` tới `MANAGER_TOPIC_ARN`, tiêu đề `[Leave Approval] Yeu cau duyet don nghi phep - <requestId>`, nội dung theo mẫu email ở [Tuần 1 mục 3.2](../../week_1/docs/2-architecture-and-data.md).
5. Trả về `requestId`, `messageId`, `message`. Kết quả này không được Step Functions dùng: với `.waitForTaskToken`, bước chỉ kết thúc khi nhận `SendTaskSuccess` hoặc hết `timeoutSeconds`.

### 3.4. `UpdateLeaveStatusFunction` — [`update_leave_status_function.py`](../src/lambda/update_leave_status_function.py)

**Phụ trách:** Nguyễn Hoàng Phương Như · **Kích hoạt bởi:** `UpdateDatabaseTask` (trong `FinalizeRequest`) và `MarkErrorStatus`

1. Nhận `requestId`, `status`, `reviewerNote`, `updatedAt` (không có thì tự lấy giờ UTC hiện tại). `status` phải thuộc `APPROVED` / `REJECTED` / `OVERDUE` / `ERROR`, nếu không thì ném `ValueError`.
2. `UpdateItem` đặt `status`, `reviewerNote`, `updatedAt` và xóa rỗng `taskToken = ""`.
3. **Điều kiện ghi:**
   - `APPROVED`, `REJECTED`, `OVERDUE`: chỉ cần `attribute_exists(requestId)`, không đòi `PENDING`, nên khi `FinalizeRequest` chạy lại theo `Retry` thì lần ghi sau vẫn thành công (ghi lặp an toàn).
   - `ERROR`: thêm điều kiện `#st = :pending`. Nếu đơn đã có trạng thái cuối thì bỏ qua và trả `skipped: true`, không ném lỗi, để không ghi đè kết quả đã chốt.

---

## 4. Dựng State Machine `LeaveApprovalWorkflow`

**Phụ trách:** Nguyễn Hoàng Phương Như 

**Định nghĩa đã triển khai:** [`leave-approval-workflow.asl.json`](../src/step_functions/leave-approval-workflow.asl.json)

Các bước thực hiện trên Step Functions Console (tài khoản `170159391325`):

1. **Create state machine** → chọn *Blank*, loại `Standard`, đặt tên `LeaveApprovalWorkflow`.
2. Chuyển sang tab **Code**, dán nội dung tệp `.asl.json` sau khi đã thay 3 ARN Lambda (`SendApprovalEmailFunction` 1 chỗ, `UpdateLeaveStatusFunction` 2 chỗ) và `EmployeeNotificationTopic` bằng ARN thật của tài khoản. Kiểm tra sơ đồ Graph hiện đủ 10 state chính và 2 state con trong `FinalizeRequest` như mục 1.
3. **Config:** *Execution role* chọn `LabRole` có sẵn, thêm 2 Tags.
4. **Create** → State Machine `Active`, *Creation date* `00:35:23` ngày 17/12 ([stepfunctions-tags.png](../evidence/stepfunctions-tags.png), [stepfunctions-definition.png](../evidence/stepfunctions-definition.png)).
5. Sao chép ARN State Machine, cập nhật vào `STATE_MACHINE_ARN` của `SubmitLeaveFunction`.

Cấu trúc state, cách truyền dữ liệu (`ResultPath = $.approvalResult`, `$.errorInfo`) và chính sách `Retry`/`Catch` giữ đúng thiết kế ở [Tuần 1 mục 2.1 – 2.3](../../week_1/docs/2-architecture-and-data.md), không thay đổi khi triển khai. Bốn nhánh kết thúc đã chạy thật và được đối chiếu tại [Kiểm thử Tuần 2](./2-testing-and-verification.md).

**Lưu ý khi triển khai lại:** tệp `.asl.json` trên Git dùng 4 placeholder `<SEND_APPROVAL_EMAIL_FUNCTION_ARN>`, `<UPDATE_LEAVE_STATUS_FUNCTION_ARN>` (2 chỗ) và `<EMPLOYEE_NOTIFICATION_TOPIC_ARN>`. Trước khi dán vào Step Functions, thay các placeholder này bằng ARN thật của tài khoản mình.

---

## 5. Dựng API Gateway `LeaveApprovalAPI` và 2 tuyến

**Phụ trách:** Huỳnh Trương Tuyết Như

Các bước thực hiện trên API Gateway Console (tài khoản `590183819064`):

1. **Create API** → `REST API` → *New API*, tên `LeaveApprovalAPI`, endpoint `Regional`, thêm 2 Tags (ảnh lúc `20:51` ngày 16/12, [api-gateway-tags.png](../evidence/api-gateway-tags.png)).
2. **Create resource** `/leaves` → **Create method** `POST`, *Integration type* `Lambda function`, bật **Lambda proxy integration**, chọn `SubmitLeaveFunction`.
3. **Create resource** `/decision` → **Create method** `GET`, bật **Lambda proxy integration**, chọn `ProcessApprovalCallbackFunction`.
4. Giữ *Authorization* `NONE`, *API key required* `False` cho cả 2 phương thức (ảnh lúc `21:03` ngày 16/12, [api-gateway-resources.png](../evidence/api-gateway-resources.png)).
5. **Deploy API** → *New stage* `prod`. *Active deployment* lúc `21:05` ngày 16/12 ([api-gateway-stage-prod.png](../evidence/api-gateway-stage-prod.png)).
6. Sao chép *Invoke URL* (dạng `https://{api-id}.execute-api.us-east-1.amazonaws.com/prod`, không có `/` ở cuối) vào `API_BASE_URL` của `SendApprovalEmailFunction`.

Khi chọn hàm Lambda ở bước 2 và 3, Console tự thêm quyền cho API Gateway gọi hàm, nên không cần tạo IAM Role riêng.

`GET /decision` để mở công khai vì quản lý bấm link trực tiếp từ email. Lớp bảo vệ hiện tại là `taskToken` (chuỗi dài, khó đoán) kết hợp khóa có điều kiện trong DynamoDB (mục 3.2). Phần xác thực và giám sát API dự kiến bổ sung ở Tuần 3. Hai hàm Lambda tự trả header `Access-Control-Allow-Origin: *` trong phản hồi.

---

## 6. Điểm khác so với thiết kế Tuần 1 và lý do

| # | Thiết kế Tuần 1 | Thực tế Tuần 2 | Lý do |
| :---: | :--- | :--- | :--- |
| 1 | `ProcessApprovalCallbackFunction` **đọc** bản ghi để xác minh `PENDING` và `taskToken` rồi mới gọi `SendTaskSuccess` ([Tuần 1 mục 1.1, bước 4](../../week_1/docs/2-architecture-and-data.md)) | Gộp xác minh và khóa vào **một** `UpdateItem` có điều kiện, xóa rỗng token trước khi gọi `SendTaskSuccess` (mục 3.2) | Nếu tách làm 2 bước (đọc trước, ghi sau) thì khi quản lý bấm link 2 lần liên tiếp, cả 2 lượt đều kịp đọc thấy đơn còn `PENDING` và cùng gửi quyết định cho Step Functions. Gộp kiểm tra và khóa vào 1 lệnh thì DynamoDB chỉ cho lượt bấm đầu tiên ghi được, lượt sau thấy đơn đã bị khóa nên nhận `409` |
| 2 | Tuần 1 chỉ nêu các mã `200`, `201`, `400`, `409` ([mục 1.2](../../week_1/docs/2-architecture-and-data.md)) | Thêm `500` cho lỗi DynamoDB/Step Functions, và khôi phục `taskToken` khi `SendTaskSuccess` lỗi tạm thời | Token đã bị xóa ở bước khóa. Nếu gọi Step Functions thất bại mà không trả token lại thì đơn kẹt `PENDING`, quản lý bấm lại cũng chỉ nhận `409` |
| 3 | `SendApprovalEmailFunction` ghi tạm `taskToken` rồi gửi email | Ghi token có điều kiện `status = PENDING`, không thỏa thì không gửi email | Tránh gửi email duyệt cho đơn đã kết thúc (ví dụ đơn đã bị chuyển `ERROR`) |
| 4 | `requestId` luôn do hệ thống sinh | Vẫn tự sinh, nhưng chấp nhận `requestId` client gửi kèm nếu đúng định dạng, trùng thì trả `409`. Mã tự sinh bị trùng thì sinh lại tối đa 5 lần | Thuận tiện chạy lại ca kiểm thử với mã đơn biết trước. Thử lại khi trùng giúp `PutItem` có điều kiện không làm hỏng lượt gửi hợp lệ |
| 5 | Nêu 3 mức `timeoutSeconds` (`300`, `60–120`, `86400`) nhưng chưa nói lấy từ đâu | Đọc từ biến môi trường `TIMEOUT_SECONDS` của `SubmitLeaveFunction` | Đổi thời hạn để test `OVERDUE` (`60`) rồi trả lại `300` mà không phải sửa mã hay ASL |
| 6 | Kế hoạch Tuần 2 yêu cầu tệp `.asl.json` trên Git giữ placeholder `<..._ARN>` | Bản đẩy lên đầu tiên chứa ARN thật của `170159391325` | Tệp lấy nguyên định nghĩa đã chạy thật trên Console. Tuần 3 đã thay ARN thật bằng placeholder `<..._ARN>` (mục 4) |
| 7 | Không nhắc tới CORS (cơ chế trình duyệt dùng để cho phép hoặc chặn một trang web ở tên miền khác gọi API) | Hai hàm `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction` trả thêm header `Access-Control-Allow-Origin: *`, tức cho phép trang web ở bất kỳ đâu gọi API | Header này chưa dùng tới vì Tuần 2 chỉ gọi API bằng `curl` và bấm link trong email, hai cách này không bị trình duyệt kiểm tra CORS. Giữ lại để nếu sau này làm trang web nộp đơn thì gọi API được ngay |

Các phần còn lại (tên tài nguyên, lược đồ bảng, các state, `Retry`/`Catch`, mẫu email, quyền `LabRole`) giữ đúng thiết kế Tuần 1 và [`data-schema.md`](../../docs/data-schema.md).

---

## 7. Cơ chế đảm bảo tính đúng đắn

| Rủi ro | Cách xử lý trong mã |
| :--- | :--- |
| Trùng mã đơn | `PutItem` + `attribute_not_exists(requestId)`, `StartExecution` dùng `name = requestId`, nên một mã đơn chỉ có một phiên thực thi |
| Quản lý bấm link nhiều lần, hoặc bấm cả Approve lẫn Reject | `UpdateItem` có điều kiện `PENDING` + đúng `taskToken`, xóa rỗng token ngay lần bấm đầu, lần sau nhận `409` ([api-decision-409.png](../evidence/api-decision-409.png)) |
| Gửi email khi đơn đã kết thúc | `SendApprovalEmailFunction` chỉ lưu token và gửi email khi đơn còn `PENDING` |
| Quản lý bấm link sau khi quá hạn | Token đã bị xóa rỗng ở bước cập nhật `OVERDUE`, nên `UpdateItem` thất bại và trả `409`. Nếu lọt qua, `SendTaskSuccess` báo `TaskTimedOut` và hàm cũng trả `409` |
| Lỗi mạng khi gọi `SendTaskSuccess` | Khôi phục `taskToken` rồi trả `500` để quản lý bấm lại |
| `FinalizeRequest` chạy lại theo `Retry` | Trạng thái cuối được ghi lặp an toàn (không đòi `PENDING`) |
| Lỗi hệ thống ghi đè kết quả đã chốt | `ERROR` chỉ ghi khi đơn còn `PENDING`, nếu không thì bỏ qua |
| Lộ thông tin nhạy cảm | Không gán cứng khóa hoặc ARN trong mã Lambda, không in `taskToken` ra log |

---

## 8. Ghi chú môi trường Learner Lab

- Tab **Permissions** của các hàm Lambda hiện lỗi `iam:GetPolicy ... explicit deny` ở mục *Resource summary* ([lambda-submit-leave-role.png](../evidence/lambda-submit-leave-role.png), [lambda-update-leave-status-role.png](../evidence/lambda-update-leave-status-role.png)). Đây là giới hạn của tài khoản Learner Lab (người dùng `voclabs` không được đọc policy IAM), không ảnh hưởng quyền thực thi của `LabRole`. Ảnh vẫn hiển thị đúng Role `LabRole`.
- Không tự tạo IAM Role mới. Lambda và Step Functions đều dùng `LabRole` có sẵn.

---

[Kiểm thử & xác minh Tuần 2](./2-testing-and-verification.md) · [Trở về báo cáo Tuần 2](../README.md)
