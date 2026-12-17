# Chi tiết triển khai — Tuần 2

Tài liệu mô tả cách nhóm hiện thực hóa thiết kế Tuần 1 thành hệ thống chạy được trên AWS: 4 hàm Lambda (Python `boto3`), State Machine `LeaveApprovalWorkflow` (ASL), REST API `LeaveApprovalAPI`, cùng cách các thành phần ghép nối với DynamoDB `LeaveRequests` và 2 SNS Topic đã tạo ở Tuần 1.

- **Thời gian thực hiện:** 12/12/2026 – 17/12/2026
- **Môi trường:** AWS Academy Learner Lab, Region `us-east-1`, vai trò thực thi `LabRole`
- **Tags bắt buộc:** `Project = LeaveWorkflow` | `Owner = 24110041_24110042`
- **Tài liệu đối chiếu:** [Lược đồ dữ liệu dùng chung](../../docs/data-schema.md), [Kiến trúc & dữ liệu Tuần 1](../../week_1/docs/2-architecture-and-data.md), [Kế hoạch Tuần 2](../0-plan.md)

---

## 1. Luồng xử lý đã triển khai

```text
Nhân viên ──POST /leaves──► API Gateway ──► SubmitLeaveFunction
                                              │ 1. Kiểm tra dữ liệu, sinh requestId
                                              │ 2. PutItem (PENDING, chống trùng mã)
                                              │ 3. StartExecution (name = requestId)
                                              ▼
                                  Step Functions: LeaveApprovalWorkflow
   WaitBeforeNotify (5s) ─► SendApprovalEmail (.waitForTaskToken, TimeoutSecondsPath)
                               │  └─► SendApprovalEmailFunction: lưu taskToken ─► SNS ManagerApprovalTopic ─► email Quản lý
                               │
   Quản lý bấm link ──GET /decision──► API Gateway ──► ProcessApprovalCallbackFunction
                               │        khóa đơn (UpdateItem có điều kiện) ─► SendTaskSuccess
                               ▼
                         CheckDecision (Choice)
          APPROVED ─► PrepareApproved ┐
          REJECTED ─► PrepareRejected ├─► FinalizeRequest (Parallel) ─► WorkflowSucceeded
  States.Timeout ─► PrepareOverdue    ┘      ├─ UpdateDatabaseTask (UpdateLeaveStatusFunction)
                                             └─ NotifyEmployeeTask (sns:publish EmployeeNotificationTopic)
  Lỗi khác (States.ALL) ─► MarkErrorStatus (ghi ERROR) ─► SystemErrorFail
```

---

## 2. Tài nguyên đã khởi tạo trên hai tài khoản

Hai thành viên dựng song song trọn bộ 9 tài nguyên trên tài khoản Learner Lab của mình. Bảng dưới liệt kê cấu hình chung; ARN và URL mỗi tài khoản tự điền theo Account ID riêng. Role, Tags và biến môi trường được đối chiếu qua ảnh minh chứng; timeout `15s` của Lambda làm theo kế hoạch và chưa có ảnh chụp riêng.

| Dịch vụ | Tên tài nguyên | Cấu hình chính | `590183819064` (Tuyết Như) | `170159391325` (Phương Như) |
| :--- | :--- | :--- | :---: | :---: |
| DynamoDB | `LeaveRequests` | PK `requestId` (`String`), `On-demand` | Có (Tuần 1) | Có (bổ sung Tuần 2) |
| SNS | `ManagerApprovalTopic` | `Standard`, subscription email `Confirmed` | Có (bổ sung Tuần 2) | Có (Tuần 1) |
| SNS | `EmployeeNotificationTopic` | `Standard`, subscription email `Confirmed` | Có (bổ sung Tuần 2) | Có (Tuần 1) |
| Lambda | `SubmitLeaveFunction` | Python, `LabRole`, timeout `15s`, Tags | Có | Có |
| Lambda | `ProcessApprovalCallbackFunction` | Python, `LabRole`, timeout `15s`, Tags | Có | Có |
| Lambda | `SendApprovalEmailFunction` | Python, `LabRole`, timeout `15s`, Tags | Có | Có |
| Lambda | `UpdateLeaveStatusFunction` | Python, `LabRole`, timeout `15s`, Tags | Có | Có |
| Step Functions | `LeaveApprovalWorkflow` | `Standard`, `LabRole`, Tags | Có | Có (tạo lúc `00:35:23` ngày 17/12) |
| API Gateway | `LeaveApprovalAPI` | `REST API` (Regional), `Lambda Proxy Integration`, stage `prod`, Tags | Có (deploy `21:05` ngày 16/12) | Có |

### 2.1. Biến môi trường thực tế của 4 hàm Lambda

| Hàm Lambda | Biến môi trường | Giá trị |
| :--- | :--- | :--- |
| `SubmitLeaveFunction` | `TABLE_NAME`, `STATE_MACHINE_ARN`, `TIMEOUT_SECONDS` | `LeaveRequests`, `arn:aws:states:us-east-1:<AccountID>:stateMachine:LeaveApprovalWorkflow`, `300` (tạm đổi `60` khi test `OVERDUE`) |
| `ProcessApprovalCallbackFunction` | `TABLE_NAME` | `LeaveRequests` |
| `SendApprovalEmailFunction` | `TABLE_NAME`, `MANAGER_TOPIC_ARN`, `API_BASE_URL` | `LeaveRequests`, `arn:aws:sns:us-east-1:<AccountID>:ManagerApprovalTopic`, `https://{api-id}.execute-api.us-east-1.amazonaws.com/prod` |
| `UpdateLeaveStatusFunction` | `TABLE_NAME` | `LeaveRequests` |

Thứ tự nối biến môi trường đúng như kế hoạch: Lambda được tạo trước với giá trị tạm `TEMP` (`STATE_MACHINE_ARN` của `SubmitLeaveFunction`, `API_BASE_URL` của `SendApprovalEmailFunction`), sau khi có State Machine và stage `prod` mới cập nhật giá trị thật.

---

## 3. Mã nguồn các hàm Lambda

Toàn bộ mã nguồn nằm tại [`week_2/src/lambda/`](../src/lambda/). Mã không gán cứng ARN, URL hay khóa truy cập; mọi cấu hình đọc từ biến môi trường.

### 3.1. `SubmitLeaveFunction` — [`submit_leave.py`](../src/lambda/submit_leave.py)

**Phụ trách:** Huỳnh Trương Tuyết Như · **Kích hoạt bởi:** `POST /leaves`

1. **Đọc body:** nhận `body` dạng chuỗi JSON từ API Gateway (Lambda Proxy), hoặc nhận trực tiếp object khi chạy thử trên Console.
2. **Kiểm tra dữ liệu:** 8 trường bắt buộc (`employeeId`, `employeeName`, `employeeEmail`, `managerEmail`, `leaveType`, `startDate`, `endDate`, `reason`) phải là chuỗi khác rỗng; email đúng định dạng; `leaveType` thuộc `ANNUAL` / `SICK` / `PERSONAL` (tự chuyển chữ hoa); ngày theo `YYYY-MM-DD` và `startDate ≤ endDate`. Hàm gom **toàn bộ** lỗi vào mảng `details` rồi trả `400` một lần.
3. **Sinh mã đơn:** `REQ-YYYYMMDD-XXXX`, 4 ký tự cuối lấy ngẫu nhiên bằng `secrets.choice` từ bảng chữ đã bỏ các ký tự dễ nhầm (`0`, `O`, `1`, `I`). Nếu client tự gửi `requestId` thì phải khớp `^[A-Za-z0-9_-]{3,64}$`.
4. **Ghi DynamoDB:** `PutItem` kèm `ConditionExpression = attribute_not_exists(requestId)`. Trùng mã tự sinh thì sinh lại, tối đa 5 lần; trùng mã do client gửi thì trả `409`. Bản ghi gồm đủ 15 thuộc tính theo lược đồ, `status = PENDING`, `taskToken = ""`, `executionArn` ghép trước theo dạng `...:execution:LeaveApprovalWorkflow:<requestId>`.
5. **Khởi chạy State Machine:** `StartExecution` với `name = requestId`, input gồm thông tin đơn và `timeoutSeconds` (số nguyên đọc từ `TIMEOUT_SECONDS`, mặc định `300`). Nếu ARN thật trả về khác ARN đã ghép thì cập nhật lại `executionArn`.
6. **Xử lý lỗi:** `StartExecution` lỗi (cả `ClientError` lẫn `BotoCoreError` như lỗi mạng hoặc ARN rỗng) thì chuyển đơn sang `ERROR` (chỉ khi còn `PENDING`) và trả `500`.

| Mã HTTP | Trường hợp |
| :---: | :--- |
| `201` | Đã lưu đơn `PENDING` và khởi chạy quy trình |
| `400` | Body rỗng, sai JSON, thiếu hoặc sai trường, `requestId` tự gửi không hợp lệ |
| `409` | `requestId` do client gửi đã tồn tại |
| `500` | Thiếu `TABLE_NAME`, lỗi ghi DynamoDB, hoặc không khởi chạy được Step Functions |

### 3.2. `ProcessApprovalCallbackFunction` — [`process_approval_callback.py`](../src/lambda/process_approval_callback.py)

**Phụ trách:** Huỳnh Trương Tuyết Như · **Kích hoạt bởi:** `GET /decision?requestId=...&decision=...&taskToken=...`

1. **Đọc tham số** từ `queryStringParameters` (hoặc từ event trực tiếp khi test Console). `decision` chuẩn hóa chữ hoa, chỉ nhận `APPROVED` / `REJECTED`; `taskToken` không được rỗng, nếu không thì trả `400`.
2. **Khóa đơn chống duyệt trùng:** `UpdateItem` với điều kiện `#status = :pending AND taskToken = :token`, đặt `taskToken = ""` và giữ nguyên `PENDING`, trả về bản ghi mới (`ALL_NEW`) để lấy `managerEmail`. Không thỏa điều kiện (đã bấm rồi, sai token, đơn đã kết thúc) thì trả `409`.
3. **Sinh `reviewerNote`:** `Quan ly <managerEmail> da phe duyet qua email` hoặc `Quan ly <managerEmail> da tu choi qua email`.
4. **Đánh thức luồng:** `SendTaskSuccess` với output `{requestId, decision, reviewerNote, updatedAt}`.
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
4. **Gửi email:** `sns.publish` tới `MANAGER_TOPIC_ARN`, tiêu đề `[Leave Approval] Yeu cau duyet don nghi phep - <requestId>`, nội dung không dấu gồm mã đơn, nhân viên, loại phép, thời gian, lý do và 2 liên kết.
5. Trả về `{requestId, messageId, message}`. Kết quả này không được Step Functions dùng: với `.waitForTaskToken`, bước chỉ kết thúc khi nhận `SendTaskSuccess` hoặc hết `timeoutSeconds`.

### 3.4. `UpdateLeaveStatusFunction` — [`update_leave_status_function.py`](../src/lambda/update_leave_status_function.py)

**Phụ trách:** Nguyễn Hoàng Phương Như · **Kích hoạt bởi:** `UpdateDatabaseTask` (trong `FinalizeRequest`) và `MarkErrorStatus`

1. Nhận `requestId`, `status`, `reviewerNote`, `updatedAt` (không có thì tự lấy giờ UTC hiện tại). `status` phải thuộc `APPROVED` / `REJECTED` / `OVERDUE` / `ERROR`, nếu không thì ném `ValueError`.
2. `UpdateItem` đặt `status`, `reviewerNote`, `updatedAt` và xóa rỗng `taskToken = ""`.
3. **Điều kiện ghi:**
   - `APPROVED`, `REJECTED`, `OVERDUE`: chỉ cần `attribute_exists(requestId)`, không đòi `PENDING`, nên khi `FinalizeRequest` chạy lại theo `Retry` thì lần ghi sau vẫn thành công (ghi lặp an toàn).
   - `ERROR`: thêm điều kiện `#st = :pending`. Nếu đơn đã có trạng thái cuối thì bỏ qua và trả `skipped: true`, không ném lỗi, để không ghi đè kết quả đã chốt.

---

## 4. State Machine `LeaveApprovalWorkflow`

Định nghĩa ASL: [`week_2/src/step_functions/leave-approval-workflow.asl.json`](../src/step_functions/leave-approval-workflow.asl.json) (phụ trách: Nguyễn Hoàng Phương Như). Loại `Standard Workflow`, vai trò `LabRole`.

| State | Loại | Vai trò trong luồng |
| :--- | :--- | :--- |
| `WaitBeforeNotify` | `Wait` (5s) | Khoảng đệm ngắn trước khi gửi email, minh họa trạng thái `Wait` |
| `SendApprovalEmail` | `Task` `.waitForTaskToken` | Gọi `SendApprovalEmailFunction` kèm `$$.Task.Token`, dừng chờ tối đa `$.timeoutSeconds` giây (`TimeoutSecondsPath`); kết quả lưu vào `$.approvalResult` để giữ nguyên dữ liệu đơn gốc |
| `CheckDecision` | `Choice` | Đọc `$.approvalResult.decision`: `APPROVED` → `PrepareApproved`, `REJECTED` → `PrepareRejected`, giá trị khác → `MarkErrorStatus` |
| `PrepareApproved` / `PrepareRejected` | `Pass` | Chuẩn hóa gói dữ liệu cuối (`requestId`, `employee*`, `status`, `reviewerNote`, `updatedAt` lấy từ `approvalResult`) |
| `PrepareOverdue` | `Pass` | Gán `status = OVERDUE`, `reviewerNote = Don nghi phep qua han phe duyet theo quy dinh`, `updatedAt = $$.State.EnteredTime` |
| `FinalizeRequest` | `Parallel` | Chạy đồng thời `UpdateDatabaseTask` (gọi `UpdateLeaveStatusFunction`) và `NotifyEmployeeTask` (`sns:publish` trực tiếp tới `EmployeeNotificationTopic`, nội dung ghép bằng `States.Format`) |
| `MarkErrorStatus` | `Task` | Gọi `UpdateLeaveStatusFunction` với `status = ERROR`, `reviewerNote = He thong gap su co ky thuat khi xu ly don`; không gửi email cho nhân viên |
| `WorkflowSucceeded` | `Succeed` | Kết thúc thành công cho cả 3 nhánh `APPROVED` / `REJECTED` / `OVERDUE` |
| `SystemErrorFail` | `Fail` | Kết thúc với lỗi `SystemExecutionError` |

**Retry và Catch:**

| Vị trí | Retry | Catch |
| :--- | :--- | :--- |
| `SendApprovalEmail` | Các lỗi tạm thời của Lambda (`Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException`, `Lambda.TooManyRequestsException`): 3 lần, cách 2s, hệ số 2 | `States.Timeout` → `PrepareOverdue` (xếp trước); `States.ALL` → `MarkErrorStatus`; cả hai lưu lỗi vào `$.errorInfo` |
| `FinalizeRequest` | Như trên, thêm `States.TaskFailed`: 3 lần, cách 2s, hệ số 2 | `States.ALL` → `MarkErrorStatus` |
| `MarkErrorStatus` | Không | `States.ALL` → `SystemErrorFail`, để nhánh lỗi luôn kết thúc rõ ràng |

**Lưu ý khi triển khai lại:** tệp `.asl.json` hiện chứa ARN thật của tài khoản `170159391325` (3 hàm Lambda và `EmployeeNotificationTopic`). Khi dựng trên tài khoản khác, thay `170159391325` bằng Account ID của mình trước khi dán vào Step Functions.

---

## 5. API Gateway `LeaveApprovalAPI`

| Thuộc tính | Giá trị |
| :--- | :--- |
| Loại API | `REST API`, endpoint `Regional` |
| Tài nguyên & phương thức | `POST /leaves` → `SubmitLeaveFunction`; `GET /decision` → `ProcessApprovalCallbackFunction` |
| Tích hợp | `Lambda Proxy Integration`, Authorization `NONE`, không yêu cầu API key |
| Stage | `prod`; Invoke URL dạng `https://{api-id}.execute-api.us-east-1.amazonaws.com/prod` |
| CORS | Hai hàm Lambda tự trả header `Access-Control-Allow-Origin: *` |

`GET /decision` để mở công khai vì quản lý bấm link trực tiếp từ email. Lớp bảo vệ hiện tại là `taskToken` (chuỗi dài, khó đoán) kết hợp khóa có điều kiện trong DynamoDB. Phần xác thực và giám sát API dự kiến bổ sung ở Tuần 3.

---

## 6. Cơ chế đảm bảo tính đúng đắn

| Rủi ro | Cách xử lý trong mã |
| :--- | :--- |
| Trùng mã đơn | `PutItem` + `attribute_not_exists(requestId)`; `StartExecution` dùng `name = requestId`, nên một mã đơn chỉ có một phiên thực thi |
| Quản lý bấm link nhiều lần, hoặc bấm cả Approve lẫn Reject | `UpdateItem` có điều kiện `PENDING` + đúng `taskToken`, xóa rỗng token ngay lần bấm đầu; lần sau nhận `409` |
| Gửi email khi đơn đã kết thúc | `SendApprovalEmailFunction` chỉ lưu token và gửi email khi đơn còn `PENDING` |
| Quản lý bấm link sau khi quá hạn | Token đã bị xóa rỗng ở bước cập nhật `OVERDUE`, nên `UpdateItem` thất bại và trả `409`; nếu lọt qua, `SendTaskSuccess` báo `TaskTimedOut` và hàm cũng trả `409` |
| Lỗi mạng khi gọi `SendTaskSuccess` | Khôi phục `taskToken` rồi trả `500` để quản lý bấm lại |
| `FinalizeRequest` chạy lại theo `Retry` | Trạng thái cuối được ghi lặp an toàn (không đòi `PENDING`) |
| Lỗi hệ thống ghi đè kết quả đã chốt | `ERROR` chỉ ghi khi đơn còn `PENDING`, nếu không thì bỏ qua |
| Lộ thông tin nhạy cảm | Không gán cứng khóa hoặc ARN trong mã Lambda; không in `taskToken` ra log |

---

## 7. Ghi chú môi trường Learner Lab

- Tab **Permissions** của các hàm Lambda hiện lỗi `iam:GetPolicy ... explicit deny` ở mục *Resource summary*. Đây là giới hạn của tài khoản Learner Lab (người dùng `voclabs` không được đọc policy IAM), không ảnh hưởng quyền thực thi của `LabRole`. Ảnh minh chứng vẫn hiển thị đúng Role `LabRole`.
- Không tự tạo IAM Role mới. Lambda và Step Functions đều dùng `LabRole` có sẵn.

---

[Kiểm thử & xác minh Tuần 2](./2-testing-and-verification.md) · [Trở về báo cáo Tuần 2](../README.md)
