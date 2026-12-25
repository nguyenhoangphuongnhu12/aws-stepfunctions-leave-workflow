# Tuần 3 - Bảo mật và Kiểm thử tích hợp

**Ngày chuẩn bị:** 23/12/2026

**Ngày hoàn thành:** 25/12/2026

Tài liệu ghi lại các cấu hình bảo mật đã bật trong Tuần 3, kết quả 7 ca kiểm thử tích hợp chạy sau khi bật bảo mật và cách xử lý 3 việc còn tồn đọng từ Tuần 2. Mọi kết quả đều lấy từ ảnh tại [`week_3/evidence/`](../evidence/). Giờ ghi trong tài liệu là giờ Việt Nam (`UTC+07:00`) theo đồng hồ trên ảnh.

**Tài khoản `590183819064`** (Huỳnh Trương Tuyết Như): Request Validator, mã hóa, rà soát `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction`, TC3-01 đến TC3-04, tồn đọng đơn `REQ-20261216-8FQA` và subscription.

**Tài khoản `170159391325`** (Nguyễn Hoàng Phương Như): Throttling, quyền `LabRole`, PITR, rà soát `SendApprovalEmailFunction` và `UpdateLeaveStatusFunction`, TC3-05 đến TC3-07, tồn đọng placeholder ARN.

**Ảnh minh chứng:** cả nhóm có 68 ảnh trong Tuần 3 (Tuyết Như 33 ảnh, Phương Như 35 ảnh). Tài liệu này dùng 31 ảnh, các ảnh còn lại thuộc phần giám sát ở [tài liệu 2](./2-monitoring-and-alerting.md).

**Công cụ:** API Gateway Console, AWS CloudShell và Windows CMD (`curl -i`), trình duyệt, Step Functions Console, DynamoDB *Explore items*, CloudWatch Logs, hộp thư Gmail.

---

## 1. Request Validator cho 2 tuyến API (`590183819064`)

| Thành phần | Cấu hình | Ảnh minh chứng |
| :--- | :--- | :--- |
| Model `LeaveRequestModel` | `application/json`, 8 trường bắt buộc: `employeeId`, `employeeName`, `employeeEmail`, `managerEmail`, `leaveType`, `startDate`, `endDate`, `reason` | [apigateway-leaveapprovalapi-model-leaverequestmodel.png](../evidence/apigateway-leaveapprovalapi-model-leaverequestmodel.png) |
| `POST /leaves` | Request validator `Validate body`, Request body `application/json` → `LeaveRequestModel` | [apigateway-leaveapprovalapi-validator-post-leaves.png](../evidence/apigateway-leaveapprovalapi-validator-post-leaves.png) |
| `GET /decision` | Request validator `Validate query string parameters and headers`, 3 query string `requestId`, `decision`, `taskToken` đều `Required` | [apigateway-leaveapprovalapi-validator-get-decision.png](../evidence/apigateway-leaveapprovalapi-validator-get-decision.png) |
| Deploy | Bản deploy `0ztxeo` lên stage `prod` lúc 24/12 `21:30`, mô tả `Week 3 - Request Validator`, đang `Active` | [apigateway-leaveapprovalapi-deploy-prod.png](../evidence/apigateway-leaveapprovalapi-deploy-prod.png) |

Schema của Model lưu tại [`src/api_gateway/leave-request-model.json`](../src/api_gateway/leave-request-model.json). Trường `requestId` không nằm trong danh sách bắt buộc nên vẫn gửi kèm được, nhờ vậy chạy được ca trùng mã TC3-03.

**Model chặt hơn mã nguồn ở 2 điểm:**
- `leaveType`: mã gọi `.upper()` nên trước đây gửi `"annual"` vẫn nhận `201`. Model chỉ nhận `ANNUAL`, `SICK`, `PERSONAL` viết hoa, gửi chữ thường sẽ bị trả `400`.
- `requestId`: mã nhận dạng `^[A-Za-z0-9_-]{3,64}$`, Model chỉ nhận dạng `REQ-YYYYMMDD-XXXX`.

Model chưa kiểm tra được `startDate <= endDate`. Điều kiện này vẫn do mã kiểm tra (trả lỗi `startDate khong duoc lon hon endDate`).

---

## 2. Throttling stage `prod` (`170159391325`)

Stage `prod` của `LeaveApprovalAPI` đặt `Rate 10` yêu cầu/giây và `Burst 20`. Console báo *Successfully updated stage 'prod'* lúc 23/12 `21:44`. Cấu hình này không cần deploy lại API.

Ảnh: [apigateway-leaveapprovalapi-prod-throttling.png](../evidence/apigateway-leaveapprovalapi-prod-throttling.png)

---

## 3. Mã hóa dữ liệu lưu trữ (`590183819064`)

| Tài nguyên | Trạng thái thực tế | Ảnh minh chứng |
| :--- | :--- | :--- |
| Bảng `LeaveRequests` | Key management `AWS-owned key`, tức là bảng đã được mã hóa mặc định bằng khóa do AWS quản lý | [dynamodb-leaverequests-encryption.png](../evidence/dynamodb-leaverequests-encryption.png) |
| `ManagerApprovalTopic` | Encryption `Disabled` | [sns-managerapprovaltopic-encryption.png](../evidence/sns-managerapprovaltopic-encryption.png) |
| `EmployeeNotificationTopic` | Encryption `Disabled` | [sns-employeenotificationtopic-encryption.png](../evidence/sns-employeenotificationtopic-encryption.png) |

Theo kế hoạch, nhóm chỉ ghi nhận trạng thái và chưa bật mã hóa SNS trong Tuần 3. Hướng xử lý khi cần là bật server-side encryption cho 2 Topic với khóa `aws/sns`.

---

## 4. Point-in-time recovery cho bảng `LeaveRequests` (`170159391325`)

PITR ở trạng thái `On`, thời gian lưu `35` ngày, *Earliest restore date* là 23/12/2026 `22:13:37`. Khi ghi nhầm hoặc xóa nhầm bản ghi, bảng có thể khôi phục về một thời điểm bất kỳ trong khoảng này.

Ảnh: [dynamodb-leaverequests-pitr-enabled.png](../evidence/dynamodb-leaverequests-pitr-enabled.png)

---

## 5. Quyền `LabRole` và giới hạn của Learner Lab (`170159391325`)

**Kết quả quan sát:**
- `LabRole` đang gắn 7 policy, gồm 4 policy *AWS managed* và 3 policy *Customer managed* ([iam-labrole-permissions.png](../evidence/iam-labrole-permissions.png)).
- Thử tạo Role `TestLeastPrivilegeRole` thì bị từ chối vì không có quyền `iam:CreateRole` (23/12 `22:10`, [iam-createrole-access-denied.png](../evidence/iam-createrole-access-denied.png)).

Vì không tạo được Role riêng, cả 4 hàm Lambda và State Machine vẫn dùng chung `LabRole`. `LabRole` cấp rộng hơn nhiều so với quyền các hàm thật sự cần, nên hệ thống chưa đạt nguyên tắc quyền tối thiểu (least privilege).

**Quyền thật sự cần của 2 hàm** (đối chiếu với mã nguồn trong [`week_2/src/lambda/`](../../week_2/src/lambda/)):

| Hàm | Hành động | Tài nguyên |
| :--- | :--- | :--- |
| `SendApprovalEmailFunction` | `dynamodb:UpdateItem` | Bảng `LeaveRequests` (lưu tạm `taskToken`) |
| | `sns:Publish` | `ManagerApprovalTopic` (gửi email duyệt) |
| | `logs:CreateLogStream`, `logs:PutLogEvents` | Log group của hàm |
| `UpdateLeaveStatusFunction` | `dynamodb:UpdateItem` | Bảng `LeaveRequests` (ghi trạng thái cuối) |
| | `logs:CreateLogStream`, `logs:PutLogEvents` | Log group của hàm |

Mã của 2 hàm chỉ gọi `update_item` và `publish`, không gọi thêm dịch vụ nào khác ngoài bảng trên.

**Cách nhóm bù lại khi không tạo được Role riêng:**

| STT | Biện pháp | Rủi ro được giảm |
| :--- | :--- | :--- |
| 1 | Request Validator cho 2 tuyến (mục 1) | Yêu cầu sai bị chặn ở API, không vào Lambda |
| 2 | Throttling `Rate 10`, `Burst 20` (mục 2) | Hạn chế gọi API dồn dập |
| 3 | `UpdateItem` có điều kiện (`PENDING` và đúng `taskToken`) | Chống duyệt trùng, chống dùng lại token cũ |
| 4 | Không ghi `taskToken` và email ra log (mục 6) | Lộ log cũng không lộ token |
| 5 | Tên và ARN đọc từ biến môi trường, chỉ dùng `us-east-1` | Mã chỉ tác động đúng tài nguyên đã khai báo |
| 6 | Bật PITR (mục 4) | Ghi nhầm hoặc xóa nhầm vẫn khôi phục được |
| 7 | Alarm `LeaveWorkflow-LambdaErrors` và Dashboard | Phát hiện sớm khi hàm chạy bất thường |

**Policy đề xuất cho môi trường thật** (nhóm không triển khai được vì Learner Lab chặn tạo Role). Policy của `SendApprovalEmailFunction`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": "dynamodb:UpdateItem",
      "Resource": "arn:aws:dynamodb:us-east-1:<AccountID>:table/LeaveRequests" },
    { "Effect": "Allow", "Action": "sns:Publish",
      "Resource": "arn:aws:sns:us-east-1:<AccountID>:ManagerApprovalTopic" },
    { "Effect": "Allow", "Action": ["logs:CreateLogStream", "logs:PutLogEvents"],
      "Resource": "arn:aws:logs:us-east-1:<AccountID>:log-group:/aws/lambda/SendApprovalEmailFunction:*" }
  ]
}
```

Policy của `UpdateLeaveStatusFunction` giống vậy nhưng bỏ khối `sns:Publish` và đổi tên log group.

---

## 6. Rà soát log của 4 hàm Lambda

Tiêu chí: mã không được in `taskToken`, `employeeEmail`, `managerEmail` hoặc in cả `event`. Câu lỗi trong `raise` và phản hồi trả cho người dùng cũng không được chứa các dữ liệu này.

| Hàm | Lệnh ghi log | Có lộ token hoặc email | Kết luận |
| :--- | :--- | :--- | :--- |
| `SubmitLeaveFunction` | Bản Tuần 2 không có `print`. Bản Tuần 3 thêm `print(f"status=<mã> requestId=<mã đơn>")` trước mỗi lệnh `return` | Không. Phản hồi `500` chỉ trả mã lỗi AWS (`"detail": code`), không trả nguyên văn exception | Đạt |
| `ProcessApprovalCallbackFunction` | Như trên | Không | Đạt |
| `SendApprovalEmailFunction` | Không có `print`. Có 1 câu `raise ValueError("Thieu requestId hoac taskToken trong du lieu dau vao")` | Không. Câu lỗi chỉ có chữ `taskToken`, không có giá trị token | Đạt |
| `UpdateLeaveStatusFunction` | Không có `print`. Câu `raise` chỉ chứa `requestId` và `status` | Không | Đạt |

**Bản Tuần 3 của 2 hàm `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction`** lưu tại [`src/lambda/`](../src/lambda/). So với bản Tuần 2, mã chỉ thêm dòng `request_id = "-"` ở đầu `lambda_handler` và các lệnh `print`. Dòng `request_id = "-"` giúp các nhánh lỗi chạy trước khi đọc được mã đơn vẫn in log được mà không gặp `NameError`. Cả 2 hàm đã được deploy lại trên `590183819064` bằng bản này.

**Kết quả trên log:**
- Log của `ProcessApprovalCallbackFunction` sau khi duyệt đơn `REQ-20261224-EW2R` chỉ có `INIT_START`, `START`, dòng `status=200 requestId=REQ-20261224-EW2R`, `END`, `REPORT` (24/12 `22:08`, [cloudwatch-processapprovalcallback-log-no-tasktoken.png](../evidence/cloudwatch-processapprovalcallback-log-no-tasktoken.png)).
- Log stream `2026/12/17/[$LATEST]...` của `SendApprovalEmailFunction` chỉ có `INIT_START`, `START`, `END`, `REPORT`. Nhóm tận dụng log của lần chạy ngày 17/12 (Tuần 2) vì mã của hàm này không thay đổi trong Tuần 3, ảnh chụp lúc 23/12 `22:26` ([cloudwatch-sendapprovalemail-log-no-tasktoken.png](../evidence/cloudwatch-sendapprovalemail-log-no-tasktoken.png)).

`taskToken` có trong email gửi quản lý là đúng thiết kế, vì link Approve và Reject cần token. Phần cần kiểm tra là log, không phải email.

---

## 7. Kiểm thử tích hợp sau khi bật bảo mật

### 7.1. Tổng hợp

| Mã ca | Tài khoản | Cách làm | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
| :--- | :--- | :--- | :--- | :--- | :---: |
| TC3-01 | `590183819064` | Gọi `GET /decision` thiếu `taskToken` | `400` | `400` `Missing required request parameters: [taskToken]` | Đạt |
| TC3-02 | `590183819064` | `POST /leaves` với body đã xóa `reason` | `400 Invalid request body` | `400`, `BadRequestException`, `Invalid request body` | Đạt |
| TC3-03 | `590183819064` | `POST /leaves` có `requestId` của đơn `REQ-20261224-EW2R` | `409` | `409` `Ma don requestId da ton tai` | Đạt |
| TC3-04 | `590183819064` | Gửi đơn mới, bấm Approve | Execution `Succeeded`, bảng `APPROVED`, `taskToken` rỗng, nhân viên nhận email | Đúng như mong đợi (`REQ-20261224-EW2R`) | Đạt |
| TC3-05 | `170159391325` | `TIMEOUT_SECONDS = 60`, chờ đơn quá hạn rồi bấm Approve | `409` | Execution đi nhánh `PrepareOverdue`, bấm link nhận `409` (`REQ-20261224-L834`) | Đạt |
| TC3-06 | `170159391325` | Gửi Approve và Reject song song bằng `curl` | 1 lượt `200`, 1 lượt `409`, bảng chỉ có 1 trạng thái cuối | 1 lượt `200` (`APPROVED`), 1 lượt `409`, bảng ghi `APPROVED` (`REQ-20261224-8859`) | Đạt |
| TC3-07 | `170159391325` | Gửi đơn mới, bấm Reject | Execution `Succeeded`, bảng `REJECTED`, `taskToken` rỗng, nhân viên nhận email | Đúng như mong đợi (`REQ-20261224-CEHR`) | Đạt |

**Kết quả: 7/7 ca đạt.**

### 7.2. TC3-01. `GET /decision` thiếu `taskToken` → `400`

Mở link `.../prod/decision?requestId=REQ-20261224-EW2R&decision=APPROVED` trên trình duyệt. API trả `{"message": "Missing required request parameters: [taskToken]"}`. Link không có token nên ảnh không cần che.

Validator chặn yêu cầu ngay tại API Gateway nên Lambda không được gọi.

Ảnh: [apigateway-decision-400-missing-param.png](../evidence/apigateway-decision-400-missing-param.png)

### 7.3. TC3-02. `POST /leaves` thiếu `reason` → `400` (24/12 `22:19`)

Chạy trên CloudShell với file `body-missing-reason.json` (body mẫu đã xóa dòng `reason`). Phản hồi `HTTP/2 400`, header `x-amzn-errortype: BadRequestException`, nội dung `{"message": "Invalid request body"}`.

Sau khi bật access logs (tài liệu 2), nhóm gửi lại body này lúc 24/12 `22:29:24`. Dòng access log của lượt `400` có `integrationLatency` là `"-"`, tức là API Gateway không chuyển yêu cầu xuống Lambda. Lượt `201` và `409` gửi cùng lúc đều có `integrationLatency` là số mili giây ([cloudwatch-apigateway-access-logs-events.png](../evidence/cloudwatch-apigateway-access-logs-events.png)).

Ảnh: [apigateway-leaves-400-invalid-body.png](../evidence/apigateway-leaves-400-invalid-body.png)

### 7.4. TC3-03. `POST /leaves` trùng `requestId` → `409` (24/12 `22:20`)

File `body-duplicate.json` có thêm `"requestId": "REQ-20261224-EW2R"`, là mã của đơn TC3-04 đã có trong bảng. Phản hồi `HTTP/2 409` với `{"error": "Ma don requestId da ton tai", "requestId": "REQ-20261224-EW2R"}`.

Trong `submit_leave.py`, lệnh `put_item` có `ConditionExpression="attribute_not_exists(requestId)"` và chạy trước `start_execution`. Vì vậy ca trùng mã không ghi đè đơn cũ và không khởi chạy thêm execution.

Ảnh: [apigateway-leaves-409-duplicate-requestid.png](../evidence/apigateway-leaves-409-duplicate-requestid.png)

### 7.5. TC3-04. E2E `APPROVED` - `REQ-20261224-EW2R`

| Thời điểm | Bước | Kết quả |
| :--- | :--- | :--- |
| 24/12 `22:01:34` | `POST /leaves` trên CloudShell | `HTTP/2 201`, `status: PENDING` |
| 24/12 `22:01` | Quản lý nhận email | Tiêu đề `[Leave Approval] Yeu cau duyet don nghi phep - REQ-20261224-EW2R` |
| 24/12 `22:02:35` | Bấm Approve | Trình duyệt hiện `"decision": "APPROVED"` |
| 24/12 `22:02` | Nhân viên nhận email | Tiêu đề `[Leave Result] Ket qua don nghi phep REQ-20261224-EW2R: APPROVED` |

- **Step Functions:** execution `Succeeded`, đi qua `WaitBeforeNotify` → `SendApprovalEmail` → `CheckDecision` → `PrepareApproved` → `FinalizeRequest` (`UpdateDatabaseTask` và `NotifyEmployeeTask`) → `WorkflowSucceeded`. Các nhánh `PrepareRejected`, `PrepareOverdue`, `MarkErrorStatus` không chạy ([stepfunctions-leaveapprovalworkflow-e2e-approved.png](../evidence/stepfunctions-leaveapprovalworkflow-e2e-approved.png)).
- **DynamoDB:** bản ghi `status = APPROVED`, `taskToken = <empty>` ([dynamodb-leaverequests-e2e-approved.png](../evidence/dynamodb-leaverequests-e2e-approved.png)).
- **Email nhân viên:** nội dung có `Trang thai cuoi cung: APPROVED` và thời gian `2026-12-24T15:02:35Z`, khớp với log callback ([email-employee-e2e-approved.png](../evidence/email-employee-e2e-approved.png)).

Tiêu đề email `[Leave Approval] ...` cho thấy tài khoản `590183819064` đang chạy đúng bản mã mới nhất. Trước đó, đơn `REQ-20261224-ZHLD` gửi lúc 24/12 `21:50:45` không được duyệt trong 5 phút và kết thúc `OVERDUE` (không phải `TIMED_OUT` như đơn `8FQA` ở mục 8). Điều này xác nhận State Machine trên tài khoản đã là bản ASL mới.

### 7.6. TC3-05. Bấm link sau khi đơn `OVERDUE` → `409` - `REQ-20261224-L834`

`TIMEOUT_SECONDS` của `SubmitLeaveFunction` được đặt tạm thành `60`. Execution chạy từ 24/12 `21:17:44` đến `21:18:50`, qua 9 transition và đi nhánh `PrepareOverdue`, trạng thái `Succeeded` ([stepfunctions-leaveapprovalworkflow-overdue.png](../evidence/stepfunctions-leaveapprovalworkflow-overdue.png)).

Lúc 24/12 `21:22`, bấm link Approve trong email thì API trả `409` với thông báo `Don nghi phep da duoc xu ly, sai taskToken hoac da qua han` ([apigateway-decision-409-after-overdue.png](../evidence/apigateway-decision-409-after-overdue.png)).

### 7.7. TC3-06. Approve và Reject gần như cùng lúc - `REQ-20261224-8859`

Chạy 2 lệnh `curl` song song trên Windows CMD bằng `start /b`. Kết quả lúc `14:35:22 GMT` (24/12 `21:35:22`): một lượt `409`, một lượt `200` với `decision: APPROVED` ([apigateway-decision-concurrent-200-409.png](../evidence/apigateway-decision-concurrent-200-409.png)).

Bảng `LeaveRequests` quét lúc 24/12 `21:39` chỉ có một trạng thái cuối cho đơn `8859` là `APPROVED` ([dynamodb-leaverequests-concurrent-result.png](../evidence/dynamodb-leaverequests-concurrent-result.png)). Lượt đến sau bị chặn nhờ `UpdateItem` có điều kiện `#status = :pending AND taskToken = :token` trong `ProcessApprovalCallbackFunction`.

### 7.8. TC3-07. E2E `REJECTED` - `REQ-20261224-CEHR`

- **Step Functions:** execution `Succeeded`, chạy từ 24/12 `21:25:19` đến `21:27:11`, qua 10 transition, đi nhánh `PrepareRejected` → `FinalizeRequest` → `WorkflowSucceeded` ([stepfunctions-leaveapprovalworkflow-e2e-rejected.png](../evidence/stepfunctions-leaveapprovalworkflow-e2e-rejected.png)).
- **DynamoDB:** bản ghi `status = REJECTED`, `taskToken = <empty>` ([dynamodb-leaverequests-e2e-rejected.png](../evidence/dynamodb-leaverequests-e2e-rejected.png)).
- **Email nhân viên:** nhận lúc 24/12 `21:27`, tiêu đề `[Leave Result] Ket qua don nghi phep REQ-20261224-CEHR: REJECTED` ([email-employee-e2e-rejected.png](../evidence/email-employee-e2e-rejected.png)).

---

## 8. Xử lý tồn đọng Tuần 2

### 8.1. Đơn `REQ-20261216-8FQA` kết thúc `TIMED_OUT` (`590183819064`)

**Hiện trạng:** execution `REQ-20261216-8FQA` có output `"status": "TIMED_OUT"` và input của bước cuối có `"Error": "States.Timeout"` (ảnh chụp 24/12 `21:07`, [stepfunctions-req-20261216-8fqa-timed-out.png](../evidence/stepfunctions-req-20261216-8fqa-timed-out.png)).

**Nguyên nhân:** đơn chờ hết `300` giây mà không ai duyệt. Lúc đó tài khoản `590183819064` còn chạy bản ASL cũ, nhánh quá hạn ghi trạng thái `TIMED_OUT`. Bản ASL hiện tại ghi `OVERDUE` (đơn `REQ-20261224-ZHLD` ở mục 7.5 đã chạy đúng).

**Xử lý:** bản ghi được giữ lại và sửa `reviewerNote` thành ghi chú dữ liệu thử (24/12 `21:12`, [dynamodb-leaverequests-8fqa-resolved.png](../evidence/dynamodb-leaverequests-8fqa-resolved.png)).

### 8.2. Subscription `Pending confirmation` (`590183819064`)

Danh sách subscription hiện có 4 dòng, cả 4 đều `Confirmed`: 2 email của `EmployeeNotificationTopic`, 1 email của `ManagerApprovalTopic` và 1 subscription Lambda của Topic `RedshiftSNS` do Learner Lab tạo sẵn. Không còn subscription `Pending confirmation`. Việc này thuộc phần xử lý tồn đọng Tuần 2 nên được làm và chụp ngày 22/12 `21:22`, trước các nhiệm vụ Tuần 3 ([sns-subscriptions-all-confirmed.png](../evidence/sns-subscriptions-all-confirmed.png)).

### 8.3. Placeholder ARN trong tệp ASL (`170159391325`)

Commit `33b5183` đã đổi các ARN thật trong [`leave-approval-workflow.asl.json`](../../week_2/src/step_functions/leave-approval-workflow.asl.json) thành placeholder, nhưng dòng 139 còn sai là `"EMPLOYEE_NOTIFICATION_TOPIC_ARN>"` (thiếu dấu `<`). Commit `c646fb1` sửa dòng này thành `"<EMPLOYEE_NOTIFICATION_TOPIC_ARN>"` và sửa các chỗ tài liệu Tuần 2 còn ghi "chứa ARN thật".

Ảnh chụp thư mục `week_2/src` trên GitHub lúc 25/12 `00:11`, có commit `33b5183` đổi ARN thật thành placeholder: [github-asl-placeholder-commit.png](../evidence/github-asl-placeholder-commit.png). Commit `c646fb1` được đẩy lên sau thời điểm chụp.

---

## 9. Vấn đề ghi nhận

| # | Vấn đề | Mục / Ảnh liên quan | Hướng xử lý |
| :---: | :--- | :--- | :--- |
| 1 | Nhánh `500` khi `SendTaskSuccess` gặp lỗi tạm thời chưa được kiểm thử. Ca này khó giả lập trên Console nếu không sửa mã nguồn. | Mục 6, mục 7 | Ghi nhận trong báo cáo cuối theo [kế hoạch Tuần 4](../../week_4/0-plan.md). |
| 2 | 2 Topic `ManagerApprovalTopic` và `EmployeeNotificationTopic` có Encryption `Disabled`. | Mục 3, [sns-managerapprovaltopic-encryption.png](../evidence/sns-managerapprovaltopic-encryption.png), [sns-employeenotificationtopic-encryption.png](../evidence/sns-employeenotificationtopic-encryption.png) | Bật server-side encryption cho 2 Topic với khóa `aws/sns` khi cần. |
| 3 | Learner Lab chặn tạo Role nên mọi tài nguyên vẫn dùng chung `LabRole`, chưa đạt quyền tối thiểu. | Mục 5, [iam-createrole-access-denied.png](../evidence/iam-createrole-access-denied.png) | Bù bằng 7 biện pháp ở mục 5, đề xuất policy riêng cho môi trường thật. |
| 4 | Ảnh log của `SendApprovalEmailFunction` dùng log stream ngày 17/12 của Tuần 2 thay cho log stream ngày 21-24/12 như kế hoạch. | Mục 6, [cloudwatch-sendapprovalemail-log-no-tasktoken.png](../evidence/cloudwatch-sendapprovalemail-log-no-tasktoken.png) | Mã hàm không đổi trong Tuần 3 nên kết quả rà soát vẫn giữ nguyên. |
| 5 | Ảnh subscription chụp ngày 22/12 `21:22`, trước thời gian của Tuần 3. | Mục 8.2, [sns-subscriptions-all-confirmed.png](../evidence/sns-subscriptions-all-confirmed.png) | Đây là việc xử lý tồn đọng Tuần 2 nên làm trước các nhiệm vụ Tuần 3. |

---

[Giám sát và cảnh báo Tuần 3](./2-monitoring-and-alerting.md) · [Trở về báo cáo Tuần 3](../README.md)
