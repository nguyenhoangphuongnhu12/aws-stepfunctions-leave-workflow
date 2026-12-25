# Tuần 3 - Giám sát và cảnh báo bằng Amazon CloudWatch

**Ngày chuẩn bị:** 24/12/2026

**Ngày hoàn thành:** 25/12/2026

Tài liệu ghi lại phần giám sát của Tuần 3 theo [kế hoạch tuần 3](../0-plan.md): ghi log cho API Gateway và Step Functions, giữ log 7 ngày, truy vấn Logs Insights, 3 CloudWatch Alarm gửi cảnh báo qua email, Dashboard tổng hợp và kết quả kích hoạt thử từng Alarm.

**Tài khoản `590183819064`** (Huỳnh Trương Tuyết Như, viết tắt TN): access logs của API, retention 3 log group, 2 truy vấn Logs Insights, Alarm `LeaveWorkflow-Api5XX`, Dashboard `LeaveWorkflowDashboard`, kích hoạt thử `Api5XX`.

**Tài khoản `170159391325`** (Nguyễn Hoàng Phương Như, viết tắt PN): `LeaveWorkflowAlertTopic`, Logging của State Machine, retention 3 log group, 2 Alarm `LeaveWorkflow-SfnExecutionsFailed` và `LeaveWorkflow-LambdaErrors`, kích hoạt thử 2 Alarm này.

**Môi trường áp dụng:** AWS Academy Learner Lab, vùng `us-east-1`, dùng `LabRole`.

**Công cụ:** CloudWatch Console (Logs, Logs Insights, Alarms, Dashboards), API Gateway Console, Step Functions Console, Lambda Console, AWS CloudShell và Windows CMD (`curl -i`), DynamoDB *Explore items*, hộp thư Gmail.

**Ảnh minh chứng:** cả nhóm có 68 ảnh trong Tuần 3. Tài liệu này dùng 38 ảnh, trong đó ảnh access log dùng chung với [tài liệu 1](./1-security-and-integration.md).

Thời gian trong tài liệu đọc từ đồng hồ taskbar của từng ảnh, theo giờ Việt Nam (`UTC+07:00`). Thời gian Console hiển thị theo UTC được quy đổi và ghi kèm trong ngoặc. Ở các ảnh biến môi trường của Lambda, mục `Last updated` là lúc tải lại bảng biến chứ không phải lúc lưu thay đổi, nên thời điểm thay đổi được tính từ mục `Last modified` (ví dụ `3 minutes ago`) trừ ngược từ giờ chụp.

---

## 1. Tổng quan

| Thành phần | Tên tài nguyên | Người làm | Minh chứng |
| :--- | :--- | :--- | :--- |
| Kênh cảnh báo | `LeaveWorkflowAlertTopic` | PN | [sns-leaveworkflowalerttopic-details.png](../evidence/sns-leaveworkflowalerttopic-details.png), [sns-leaveworkflowalerttopic-tags.png](../evidence/sns-leaveworkflowalerttopic-tags.png), [sns-leaveworkflowalerttopic-subscription-confirmed.png](../evidence/sns-leaveworkflowalerttopic-subscription-confirmed.png) |
| Access logs của API | `/aws/apigateway/LeaveApprovalAPI-prod` | TN | [apigateway-settings-cloudwatch-log-role.png](../evidence/apigateway-settings-cloudwatch-log-role.png), [apigateway-prod-access-logs-config.png](../evidence/apigateway-prod-access-logs-config.png), [cloudwatch-apigateway-access-logs-events.png](../evidence/cloudwatch-apigateway-access-logs-events.png) |
| Log của State Machine | `/aws/vendedlogs/states/LeaveApprovalWorkflow` | PN | [cloudwatch-loggroup-vendedlogs-states.png](../evidence/cloudwatch-loggroup-vendedlogs-states.png), [stepfunctions-leaveapprovalworkflow-logging-config.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-config.png), [stepfunctions-leaveapprovalworkflow-logging-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png), [stepfunctions-leaveapprovalworkflow-tags-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-tags-after-recreate.png) |
| Giữ log 7 ngày | 3 log group trên mỗi tài khoản | TN, PN | [cloudwatch-loggroups-tn-retention-7d.png](../evidence/cloudwatch-loggroups-tn-retention-7d.png), [cloudwatch-loggroups-pn-retention-7d.png](../evidence/cloudwatch-loggroups-pn-retention-7d.png) |
| Truy vấn Logs Insights | 2 truy vấn | TN | [cloudwatch-logsinsights-query-4xx-5xx.png](../evidence/cloudwatch-logsinsights-query-4xx-5xx.png), [cloudwatch-logsinsights-query-409-requestid.png](../evidence/cloudwatch-logsinsights-query-409-requestid.png) |
| Alarm lỗi 5XX của API | `LeaveWorkflow-Api5XX` | TN | [cloudwatch-alarm-api5xx-config.png](../evidence/cloudwatch-alarm-api5xx-config.png), [cloudwatch-alarm-api5xx-tags.png](../evidence/cloudwatch-alarm-api5xx-tags.png) |
| Alarm execution thất bại | `LeaveWorkflow-SfnExecutionsFailed` | PN | [cloudwatch-alarm-sfnexecutionsfailed-config.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-config.png), [cloudwatch-alarm-sfnexecutionsfailed-tags.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-tags.png) |
| Alarm lỗi 4 hàm Lambda | `LeaveWorkflow-LambdaErrors` | PN | [cloudwatch-alarm-lambdaerrors-config.png](../evidence/cloudwatch-alarm-lambdaerrors-config.png), [cloudwatch-alarm-lambdaerrors-tags.png](../evidence/cloudwatch-alarm-lambdaerrors-tags.png) |
| Dashboard | `LeaveWorkflowDashboard` | TN | [cloudwatch-dashboard-leaveworkflowdashboard.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard.png) |
| Kích hoạt thử Alarm `Api5XX` | | TN | [lambda-submitleavefunction-env-table-name-removed.png](../evidence/lambda-submitleavefunction-env-table-name-removed.png), [apigateway-leaves-5xx-trigger.png](../evidence/apigateway-leaves-5xx-trigger.png), [cloudwatch-alarm-api5xx-in-alarm.png](../evidence/cloudwatch-alarm-api5xx-in-alarm.png), [email-alert-api5xx.png](../evidence/email-alert-api5xx.png), [lambda-submitleavefunction-env-restored.png](../evidence/lambda-submitleavefunction-env-restored.png), [apigateway-leaves-201-after-restore.png](../evidence/apigateway-leaves-201-after-restore.png), [cloudwatch-alarms-tn-all-ok.png](../evidence/cloudwatch-alarms-tn-all-ok.png) |
| Kích hoạt thử 2 Alarm còn lại | | PN | [lambda-sendapprovalemail-env-wrong-topic-arn.png](../evidence/lambda-sendapprovalemail-env-wrong-topic-arn.png), [stepfunctions-leaveapprovalworkflow-error-branch.png](../evidence/stepfunctions-leaveapprovalworkflow-error-branch.png), [dynamodb-leaverequests-status-error.png](../evidence/dynamodb-leaverequests-status-error.png), [cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png), [cloudwatch-alarm-lambdaerrors-in-alarm.png](../evidence/cloudwatch-alarm-lambdaerrors-in-alarm.png), [email-alert-sfn.png](../evidence/email-alert-sfn.png), [email-alert-lambda.png](../evidence/email-alert-lambda.png), [lambda-sendapprovalemail-env-restored.png](../evidence/lambda-sendapprovalemail-env-restored.png), [stepfunctions-leaveapprovalworkflow-after-restore.png](../evidence/stepfunctions-leaveapprovalworkflow-after-restore.png), [cloudwatch-alarms-all-ok.png](../evidence/cloudwatch-alarms-all-ok.png) |

Các file cấu hình đi kèm nằm trong [`week_3/src/`](../src/):

- [`api_gateway/access-log-format.json`](../src/api_gateway/access-log-format.json): chuỗi format của access log.
- [`cloudwatch/logs-insights-queries.md`](../src/cloudwatch/logs-insights-queries.md): 2 truy vấn Logs Insights.
- [`cloudwatch/leave-workflow-dashboard.json`](../src/cloudwatch/leave-workflow-dashboard.json): JSON nguồn của Dashboard, xuất từ tài khoản TN.
- [`cloudwatch/alarms.md`](../src/cloudwatch/alarms.md): thông số của 3 Alarm.

---

## 2. Kênh cảnh báo `LeaveWorkflowAlertTopic`

PN tạo Topic loại `Standard` trên tài khoản `170159391325` lúc 22:21 ngày 24/12/2026, gắn đủ 2 Tags `Owner = 24110041_24110042` và `Project = LeaveWorkflow`. [sns-leaveworkflowalerttopic-details.png](../evidence/sns-leaveworkflowalerttopic-details.png) chụp ngay sau khi tạo nên mục Subscriptions còn trống. Đến 22:24, subscription email đã ở trạng thái `Confirmed` ([sns-leaveworkflowalerttopic-subscription-confirmed.png](../evidence/sns-leaveworkflowalerttopic-subscription-confirmed.png)).

![Chi tiết Topic LeaveWorkflowAlertTopic](../evidence/sns-leaveworkflowalerttopic-details.png)
*Ảnh [sns-leaveworkflowalerttopic-details.png](../evidence/sns-leaveworkflowalerttopic-details.png): Topic `LeaveWorkflowAlertTopic` vừa tạo trên tài khoản PN, loại Standard (`170159391325`, 24/12 `22:21`).*

![Tags của Topic](../evidence/sns-leaveworkflowalerttopic-tags.png)
*Ảnh [sns-leaveworkflowalerttopic-tags.png](../evidence/sns-leaveworkflowalerttopic-tags.png): Tab Tags của Topic có đủ 2 thẻ (`170159391325`, 24/12 `22:21`).*

![Subscription email Confirmed](../evidence/sns-leaveworkflowalerttopic-subscription-confirmed.png)
*Ảnh [sns-leaveworkflowalerttopic-subscription-confirmed.png](../evidence/sns-leaveworkflowalerttopic-subscription-confirmed.png): Subscription email của Topic ở trạng thái `Confirmed` (`170159391325`, 24/12 `22:24`).*

---

## 3. Ghi log

### 3.1. Access logs của stage `prod` (TN)

TN tạo log group `/aws/apigateway/LeaveApprovalAPI-prod` với retention 1 tuần, sau đó khai báo `LabRole` làm CloudWatch log role của API Gateway. Console báo cập nhật thành công lúc 22:24, nghĩa là Learner Lab cho phép dùng `LabRole` cho việc này, nhóm không cần dùng cách thay thế dự phòng trong kế hoạch ([apigateway-settings-cloudwatch-log-role.png](../evidence/apigateway-settings-cloudwatch-log-role.png)).

Lúc 22:28, stage `prod` có `Access logging` ở trạng thái `Active`, đích ghi là log group trên. `Logging level` (execution logging) và `Data tracing` đều `Inactive` ([apigateway-prod-access-logs-config.png](../evidence/apigateway-prod-access-logs-config.png)). Hai tùy chọn này ghi cả query string của yêu cầu, trong đó có `taskToken`, nên nhóm cố ý không bật.

Format access log ([`access-log-format.json`](../src/api_gateway/access-log-format.json)) chỉ lấy 7 trường: `requestId`, `requestTime`, `httpMethod`, `resourcePath`, `status`, `responseLatency`, `integrationLatency`. Trường `resourcePath` chỉ có đường dẫn như `/decision`, không có query string, nên `taskToken` không đi vào log. Nhóm cũng không dùng `$context.error.validationErrorString`, vì chuỗi lỗi có thể chứa dấu ngoặc kép làm dòng log không còn là JSON hợp lệ.

[cloudwatch-apigateway-access-logs-events.png](../evidence/cloudwatch-apigateway-access-logs-events.png) chụp lúc 22:32 cho thấy 3 dòng log của 3 yêu cầu `POST /leaves` gửi lúc 22:29 (15:29 UTC), lần lượt trả `201`, `400` và `409`. Mỗi dòng là một JSON đủ 7 trường như trên.

![CloudWatch log role ARN](../evidence/apigateway-settings-cloudwatch-log-role.png)
*Ảnh [apigateway-settings-cloudwatch-log-role.png](../evidence/apigateway-settings-cloudwatch-log-role.png): API Gateway nhận `LabRole` làm CloudWatch log role trên tài khoản TN (`590183819064`, 24/12 `22:24`).*

![Cấu hình access logging](../evidence/apigateway-prod-access-logs-config.png)
*Ảnh [apigateway-prod-access-logs-config.png](../evidence/apigateway-prod-access-logs-config.png): Stage `prod`: access logging `Active`, execution logging và data tracing `Inactive` (`590183819064`, 24/12 `22:28`).*

![Log events của access log](../evidence/cloudwatch-apigateway-access-logs-events.png)
*Ảnh [cloudwatch-apigateway-access-logs-events.png](../evidence/cloudwatch-apigateway-access-logs-events.png): Access log ghi 3 yêu cầu `POST /leaves` trả `201`, `400`, `409`, không có query string (`590183819064`, 24/12 `22:32`).*

### 3.2. Logging của State Machine (PN)

PN tạo log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` lúc 22:30, retention 1 tuần ([cloudwatch-loggroup-vendedlogs-states.png](../evidence/cloudwatch-loggroup-vendedlogs-states.png)). Lúc 22:33, phần Logging của `LeaveApprovalWorkflow` được đặt `Log level = ERROR`, bỏ tích *Include execution data* và trỏ tới log group trên ([stepfunctions-leaveapprovalworkflow-logging-config.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-config.png)). Execution chạy lúc 23:06 ở [stepfunctions-leaveapprovalworkflow-error-branch.png](../evidence/stepfunctions-leaveapprovalworkflow-error-branch.png) có mục *Execution Logs* trỏ tới CloudWatch Logs, cho thấy cấu hình đã được lưu và `LabRole` không bị chặn quyền `logs:CreateLogDelivery`.

Lúc 23:43:30, `LeaveApprovalWorkflow` bị xóa nhầm và được tạo lại cùng tên, dùng `LabRole` (Creation date và IAM role ARN ở [stepfunctions-leaveapprovalworkflow-after-restore.png](../evidence/stepfunctions-leaveapprovalworkflow-after-restore.png)). PN bật lại Logging trên State Machine mới với cùng cấu hình: `Log level = ERROR`, `Include execution data = No`, log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` ([stepfunctions-leaveapprovalworkflow-logging-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png)). Phần CloudWatch Logs Insights ngay dưới cấu hình cho thấy log group vẫn nhận các sự kiện lỗi, gồm sự kiện `TaskFailed` lỗi `NotFound` lúc 23:06:30 (16:06:30 UTC) của lượt giả lập ở mục 7.2. State Machine mới cũng đã được gắn lại 2 thẻ `Owner = 24110041_24110042` và `Project = LeaveWorkflow` ([stepfunctions-leaveapprovalworkflow-tags-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-tags-after-recreate.png)).

Nhóm bỏ tích *Include execution data* vì dữ liệu vào của bước `SendApprovalEmail` có `taskToken`. Nếu bật, token sẽ bị ghi vào log. Mức `ERROR` chỉ ghi các sự kiện lỗi, đủ để điều tra execution thất bại mà không tốn dung lượng log cho các lượt chạy bình thường.

![Log group của Step Functions](../evidence/cloudwatch-loggroup-vendedlogs-states.png)
*Ảnh [cloudwatch-loggroup-vendedlogs-states.png](../evidence/cloudwatch-loggroup-vendedlogs-states.png): Log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` vừa tạo, retention 1 week (`170159391325`, 24/12 `22:30`).*

![Cấu hình Logging của State Machine](../evidence/stepfunctions-leaveapprovalworkflow-logging-config.png)
*Ảnh [stepfunctions-leaveapprovalworkflow-logging-config.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-config.png): Logging của State Machine: mức `ERROR`, không ghi execution data (`170159391325`, 24/12 `22:33`).*

![Logging sau khi tạo lại State Machine](../evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png)
*Ảnh [stepfunctions-leaveapprovalworkflow-logging-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png): Logging của State Machine tạo lại lúc 23:43:30 vẫn ở mức `ERROR`, không ghi execution data, kèm các sự kiện lỗi trong log group (`170159391325`, 25/12 `01:30`).*

![Tags sau khi tạo lại State Machine](../evidence/stepfunctions-leaveapprovalworkflow-tags-after-recreate.png)
*Ảnh [stepfunctions-leaveapprovalworkflow-tags-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-tags-after-recreate.png): State Machine tạo lại có đủ 2 thẻ `Owner` và `Project` (`170159391325`, 25/12 `01:33`).*

### 3.3. Giữ log 7 ngày

Log group của Lambda được tạo tự động với chế độ `Never expire`. Mỗi người đặt retention `1 week` cho log group của 2 hàm mình phụ trách và log group mới tạo của mình:

| Tài khoản | Log group đã đặt `1 week` | Minh chứng |
| :--- | :--- | :--- |
| TN (`590183819064`) | `/aws/lambda/SubmitLeaveFunction`, `/aws/lambda/ProcessApprovalCallbackFunction`, `/aws/apigateway/LeaveApprovalAPI-prod` | [cloudwatch-loggroups-tn-retention-7d.png](../evidence/cloudwatch-loggroups-tn-retention-7d.png) (22:34) |
| PN (`170159391325`) | `/aws/lambda/SendApprovalEmailFunction`, `/aws/lambda/UpdateLeaveStatusFunction`, `/aws/vendedlogs/states/LeaveApprovalWorkflow` | [cloudwatch-loggroups-pn-retention-7d.png](../evidence/cloudwatch-loggroups-pn-retention-7d.png) (22:36) |

![Retention trên tài khoản TN](../evidence/cloudwatch-loggroups-tn-retention-7d.png)
*Ảnh [cloudwatch-loggroups-tn-retention-7d.png](../evidence/cloudwatch-loggroups-tn-retention-7d.png): Tài khoản TN: 3 log group có retention 1 week (`590183819064`, 24/12 `22:34`).*

![Retention trên tài khoản PN](../evidence/cloudwatch-loggroups-pn-retention-7d.png)
*Ảnh [cloudwatch-loggroups-pn-retention-7d.png](../evidence/cloudwatch-loggroups-pn-retention-7d.png): Tài khoản PN: 3 log group có retention 1 week (`170159391325`, 24/12 `22:36`).*

---

## 4. Truy vấn CloudWatch Logs Insights (TN)

Nội dung đầy đủ của 2 truy vấn nằm trong [`logs-insights-queries.md`](../src/cloudwatch/logs-insights-queries.md).

**Truy vấn 1** chạy trên access log, lọc các yêu cầu có mã `4XX` hoặc `5XX` và đếm theo mã, phương thức, đường dẫn. Lúc 22:39, truy vấn quét 3 bản ghi trong 1 ngày và trả 2 dòng: `400 POST /leaves` 1 lượt, `409 POST /leaves` 1 lượt ([cloudwatch-logsinsights-query-4xx-5xx.png](../evidence/cloudwatch-logsinsights-query-4xx-5xx.png)). Kết quả khớp với 3 yêu cầu ở [cloudwatch-apigateway-access-logs-events.png](../evidence/cloudwatch-apigateway-access-logs-events.png), trong đó lượt `201` bị loại đúng như bộ lọc.

**Truy vấn 2** chạy trên log của `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction`, tìm các dòng `status=409` do lệnh `print` thêm ở Tuần 3 ghi ra, rồi đếm theo mã đơn. Truy vấn chạy trên log Lambda vì `requestId` trong access log là mã yêu cầu của API Gateway, không phải mã đơn. Lúc 22:47, truy vấn quét 29 bản ghi và trả 1 dòng: đơn `REQ-20261224-EW2R` có 2 lượt `409` ([cloudwatch-logsinsights-query-409-requestid.png](../evidence/cloudwatch-logsinsights-query-409-requestid.png)). Bộ lọc `status=409` khớp đúng định dạng `print`, nên không bắt nhầm dòng `REPORT` có `Duration: 409.xx ms`.

![Truy vấn 1](../evidence/cloudwatch-logsinsights-query-4xx-5xx.png)
*Ảnh [cloudwatch-logsinsights-query-4xx-5xx.png](../evidence/cloudwatch-logsinsights-query-4xx-5xx.png): Truy vấn 1 đếm yêu cầu lỗi theo mã trạng thái (`590183819064`, 24/12 `22:39`).*

![Truy vấn 2](../evidence/cloudwatch-logsinsights-query-409-requestid.png)
*Ảnh [cloudwatch-logsinsights-query-409-requestid.png](../evidence/cloudwatch-logsinsights-query-409-requestid.png): Truy vấn 2 tìm các lượt `409` theo mã đơn trên log của 2 hàm Lambda (`590183819064`, 24/12 `22:47`).*

---

## 5. Ba CloudWatch Alarm

Thông số đầy đủ của 3 Alarm ghi ở [`alarms.md`](../src/cloudwatch/alarms.md). Cả 3 Alarm dùng chung các thông số: `Period = 1 minute`, `Datapoints to alarm = 1 out of 1`, `Treat missing data as good (not breaching threshold)`, gửi về `LeaveWorkflowAlertTopic` khi chuyển sang `In alarm`, gắn 2 Tags của dự án.

| Alarm | Namespace / Metric | Dimension | Statistic | Điều kiện | Minh chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `LeaveWorkflow-Api5XX` | `AWS/ApiGateway` / `5XXError` | `ApiName = LeaveApprovalAPI`, `Stage = prod` | Sum | ≥ 1 | [cloudwatch-alarm-api5xx-config.png](../evidence/cloudwatch-alarm-api5xx-config.png), [cloudwatch-alarm-api5xx-tags.png](../evidence/cloudwatch-alarm-api5xx-tags.png) |
| `LeaveWorkflow-SfnExecutionsFailed` | `AWS/States` / `ExecutionsFailed` | `StateMachineArn` của `LeaveApprovalWorkflow` | Sum | ≥ 1 | [cloudwatch-alarm-sfnexecutionsfailed-config.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-config.png), [cloudwatch-alarm-sfnexecutionsfailed-tags.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-tags.png) |
| `LeaveWorkflow-LambdaErrors` | `AWS/Lambda` / `Errors` của 4 hàm | Gộp bằng biểu thức `SUM([m1,m2,m3,m4])` | Sum | ≥ 1 | [cloudwatch-alarm-lambdaerrors-config.png](../evidence/cloudwatch-alarm-lambdaerrors-config.png), [cloudwatch-alarm-lambdaerrors-tags.png](../evidence/cloudwatch-alarm-lambdaerrors-tags.png) |

`LeaveWorkflow-LambdaErrors` dùng biểu thức toán học để gộp metric `Errors` của 4 hàm thành 1 Alarm, thay vì tạo 4 Alarm riêng. [cloudwatch-alarm-lambdaerrors-config.png](../evidence/cloudwatch-alarm-lambdaerrors-config.png) cho thấy `m1` đến `m4` lần lượt là `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction`, `SendApprovalEmailFunction` và `UpdateLeaveStatusFunction`.

Ở các ảnh cấu hình, Alarm đang ở trạng thái `Insufficient data` vì vừa tạo và chưa có dữ liệu metric. Trạng thái này bình thường với Alarm mới.

![Cấu hình Alarm Api5XX](../evidence/cloudwatch-alarm-api5xx-config.png)
*Ảnh [cloudwatch-alarm-api5xx-config.png](../evidence/cloudwatch-alarm-api5xx-config.png): `LeaveWorkflow-Api5XX` trên tài khoản TN: metric `5XXError` của `LeaveApprovalAPI` stage `prod` (`590183819064`, 24/12 `23:11`).*

![Tags của Alarm Api5XX](../evidence/cloudwatch-alarm-api5xx-tags.png)
*Ảnh [cloudwatch-alarm-api5xx-tags.png](../evidence/cloudwatch-alarm-api5xx-tags.png): Tab Tags của `LeaveWorkflow-Api5XX` có đủ 2 thẻ (`590183819064`, 24/12 `23:12`).*

![Cấu hình Alarm SfnExecutionsFailed](../evidence/cloudwatch-alarm-sfnexecutionsfailed-config.png)
*Ảnh [cloudwatch-alarm-sfnexecutionsfailed-config.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-config.png): `LeaveWorkflow-SfnExecutionsFailed` trên tài khoản PN: metric `ExecutionsFailed` của `LeaveApprovalWorkflow` (`170159391325`, 24/12 `22:47`).*

![Tags của Alarm SfnExecutionsFailed](../evidence/cloudwatch-alarm-sfnexecutionsfailed-tags.png)
*Ảnh [cloudwatch-alarm-sfnexecutionsfailed-tags.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-tags.png): Tab Tags của `LeaveWorkflow-SfnExecutionsFailed` có đủ 2 thẻ (`170159391325`, 24/12 `22:47`).*

![Cấu hình Alarm LambdaErrors](../evidence/cloudwatch-alarm-lambdaerrors-config.png)
*Ảnh [cloudwatch-alarm-lambdaerrors-config.png](../evidence/cloudwatch-alarm-lambdaerrors-config.png): `LeaveWorkflow-LambdaErrors` trên tài khoản PN: biểu thức `SUM([m1,m2,m3,m4])` gộp lỗi của 4 hàm (`170159391325`, 24/12 `22:53`).*

![Tags của Alarm LambdaErrors](../evidence/cloudwatch-alarm-lambdaerrors-tags.png)
*Ảnh [cloudwatch-alarm-lambdaerrors-tags.png](../evidence/cloudwatch-alarm-lambdaerrors-tags.png): Tab Tags của `LeaveWorkflow-LambdaErrors` có đủ 2 thẻ (`170159391325`, 24/12 `22:54`).*

---

## 6. Dashboard `LeaveWorkflowDashboard` (TN)

Dashboard có 5 widget, gồm 4 biểu đồ ở hàng trên và 1 widget trạng thái 3 Alarm ở hàng dưới. JSON nguồn đã xuất vào [`leave-workflow-dashboard.json`](../src/cloudwatch/leave-workflow-dashboard.json).

| Widget | Loại | Nội dung |
| :--- | :--- | :--- |
| Step Functions | Line | `ExecutionsStarted`, `ExecutionsSucceeded`, `ExecutionsFailed`, `ExecutionsTimedOut` |
| Lambda Errors | Line | `Errors` của 4 hàm |
| Lambda Duration | Line | `Duration` của 4 hàm |
| API Gateway | Line | `5XXError`, `4XXError` (trục trái), `Latency` trung bình (trục phải, đơn vị ms) |
| Trạng thái Alarm | Alarm status | 3 Alarm ở mục 5 |

[cloudwatch-dashboard-leaveworkflowdashboard.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard.png) chụp lúc 00:05 ngày 25/12/2026, khi cả 3 Alarm trên tài khoản TN đều `OK`. CloudWatch Dashboard không hỗ trợ Tags, nên đây là tài nguyên mới duy nhất của Tuần 3 không gắn 2 thẻ của dự án.

![Dashboard LeaveWorkflowDashboard](../evidence/cloudwatch-dashboard-leaveworkflowdashboard.png)
*Ảnh [cloudwatch-dashboard-leaveworkflowdashboard.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard.png): `LeaveWorkflowDashboard` trên tài khoản TN với 4 biểu đồ và widget trạng thái 3 Alarm (`590183819064`, 25/12 `00:05`).*

---

## 7. Kích hoạt thử các Alarm

### 7.1. Alarm `Api5XX` trên tài khoản TN

TN giả lập lỗi bằng cách xóa tạm biến môi trường `TABLE_NAME` của `SubmitLeaveFunction`. Khi thiếu biến này, hàm trả `_json_response(500, ...)`, nên API Gateway ghi nhận `5XXError` mà hàm vẫn kết thúc bình thường.

| Thời điểm | Sự kiện | Minh chứng |
| :--- | :--- | :--- |
| Khoảng 00:13 | Xóa tạm `TABLE_NAME`, hàm còn 2 biến (`Last modified 11 seconds ago` lúc 00:13:36) | [lambda-submitleavefunction-env-table-name-removed.png](../evidence/lambda-submitleavefunction-env-table-name-removed.png) |
| 00:15:11 (17:15:11 UTC) | `POST /leaves` với đơn hợp lệ trả `HTTP/2 500`, nội dung `{"error": "Thieu bien moi truong TABLE_NAME"}` | [apigateway-leaves-5xx-trigger.png](../evidence/apigateway-leaves-5xx-trigger.png) |
| 00:16:04 (17:16:04 UTC) | `LeaveWorkflow-Api5XX` chuyển `In alarm` | [cloudwatch-alarm-api5xx-in-alarm.png](../evidence/cloudwatch-alarm-api5xx-in-alarm.png) |
| 00:16 | Email `ALARM: "LeaveWorkflow-Api5XX"` từ `LeaveWorkflowAlertTopic`, trạng thái `OK -> ALARM` | [email-alert-api5xx.png](../evidence/email-alert-api5xx.png) |
| Khoảng 00:18 | Khôi phục `TABLE_NAME = LeaveRequests`, hàm có lại đủ 3 biến (`Last modified 3 minutes ago` lúc chụp 00:21) | [lambda-submitleavefunction-env-restored.png](../evidence/lambda-submitleavefunction-env-restored.png) |
| 00:19:36 (17:19:36 UTC) | Gửi lại cùng đơn, API trả `HTTP/2 201`, đơn `REQ-20261224-SQWE` ở trạng thái `PENDING` | [apigateway-leaves-201-after-restore.png](../evidence/apigateway-leaves-201-after-restore.png) |
| 00:20:04 (17:20:04 UTC) | `LeaveWorkflow-Api5XX` về `OK`, cả 3 Alarm trên tài khoản TN đều `OK` | [cloudwatch-alarms-tn-all-ok.png](../evidence/cloudwatch-alarms-tn-all-ok.png) |

Alarm chuyển trạng thái chưa tới 1 phút sau yêu cầu lỗi. Ở [cloudwatch-alarm-api5xx-in-alarm.png](../evidence/cloudwatch-alarm-api5xx-in-alarm.png), `LeaveWorkflow-LambdaErrors` vẫn `OK`. Kết quả này đúng như dự kiến: metric `Errors` của Lambda chỉ tăng khi hàm ném exception, còn ở đây hàm trả phản hồi `500` một cách bình thường. Hai Alarm đo hai loại lỗi khác nhau và bổ sung cho nhau.

Sau khi khôi phục, TN gửi lại đúng body đã dùng ở lượt lỗi. API trả `201` lúc 00:19:36 và `LeaveWorkflow-Api5XX` về `OK` lúc 00:20:04, chưa tới 1 phút sau đó ([apigateway-leaves-201-after-restore.png](../evidence/apigateway-leaves-201-after-restore.png), [cloudwatch-alarms-tn-all-ok.png](../evidence/cloudwatch-alarms-tn-all-ok.png)). Ảnh `201` giữ cả lượt `500` lúc 00:15:11 ở phía trên nên thấy rõ cùng một yêu cầu trước và sau khi khôi phục.

![Xóa tạm TABLE_NAME](../evidence/lambda-submitleavefunction-env-table-name-removed.png)
*Ảnh [lambda-submitleavefunction-env-table-name-removed.png](../evidence/lambda-submitleavefunction-env-table-name-removed.png): `SubmitLeaveFunction` sau khi xóa tạm `TABLE_NAME` (`590183819064`, 25/12 `00:13`).*

![POST /leaves trả 500](../evidence/apigateway-leaves-5xx-trigger.png)
*Ảnh [apigateway-leaves-5xx-trigger.png](../evidence/apigateway-leaves-5xx-trigger.png): Gửi đơn hợp lệ từ CloudShell, API trả `500` vì thiếu `TABLE_NAME` (`590183819064`, 25/12 `00:15`).*

![Alarm Api5XX In alarm](../evidence/cloudwatch-alarm-api5xx-in-alarm.png)
*Ảnh [cloudwatch-alarm-api5xx-in-alarm.png](../evidence/cloudwatch-alarm-api5xx-in-alarm.png): `LeaveWorkflow-Api5XX` ở trạng thái `In alarm`, 2 Alarm còn lại vẫn `OK` (`590183819064`, 25/12 `00:16`).*

![Email cảnh báo Api5XX](../evidence/email-alert-api5xx.png)
*Ảnh [email-alert-api5xx.png](../evidence/email-alert-api5xx.png): Email cảnh báo của `LeaveWorkflow-Api5XX` gửi tới hộp thư TN (`590183819064`, 25/12 `00:17`).*

![Khôi phục TABLE_NAME](../evidence/lambda-submitleavefunction-env-restored.png)
*Ảnh [lambda-submitleavefunction-env-restored.png](../evidence/lambda-submitleavefunction-env-restored.png): `SubmitLeaveFunction` đã có lại `TABLE_NAME = LeaveRequests` (`590183819064`, 25/12 `00:21`).*

![POST /leaves trả 201 sau khi khôi phục](../evidence/apigateway-leaves-201-after-restore.png)
*Ảnh [apigateway-leaves-201-after-restore.png](../evidence/apigateway-leaves-201-after-restore.png): Cùng một body, lượt trước trả `500`, lượt sau khi khôi phục trả `201` với đơn `REQ-20261224-SQWE` (`590183819064`, 25/12 `00:21`).*

![3 Alarm trên tài khoản TN đều OK](../evidence/cloudwatch-alarms-tn-all-ok.png)
*Ảnh [cloudwatch-alarms-tn-all-ok.png](../evidence/cloudwatch-alarms-tn-all-ok.png): `LeaveWorkflow-Api5XX` về `OK` lúc 17:20:04 UTC, cả 3 Alarm trên tài khoản TN đều `OK` (`590183819064`, 25/12 `00:20`).*

### 7.2. Alarm `SfnExecutionsFailed` và `LambdaErrors` trên tài khoản PN

PN giả lập lỗi bằng cách đổi tạm `MANAGER_TOPIC_ARN` của `SendApprovalEmailFunction` sang một Topic không tồn tại. Khi đó hàm ném lỗi thật lúc gọi `sns:Publish`, nên cả metric `Errors` của Lambda và `ExecutionsFailed` của State Machine đều tăng.

| Thời điểm | Sự kiện | Minh chứng |
| :--- | :--- | :--- |
| Khoảng 23:05 | Đổi `MANAGER_TOPIC_ARN` thành `arn:aws:sns:us-east-1:170159391325:ManagerApprovalTopic-NotExist` (`Last modified 15 seconds ago` lúc 23:05:08) | [lambda-sendapprovalemail-env-wrong-topic-arn.png](../evidence/lambda-sendapprovalemail-env-wrong-topic-arn.png) |
| 23:06:23 đến 23:06:31 | Execution `REQ-20261224-L6EX` kết thúc `Failed` với lỗi `SystemExecutionError` ở bước `SystemErrorFail` | [stepfunctions-leaveapprovalworkflow-error-branch.png](../evidence/stepfunctions-leaveapprovalworkflow-error-branch.png) |
| 23:07:26 (16:07:26 UTC) | `LeaveWorkflow-LambdaErrors` chuyển `In alarm` | [cloudwatch-alarm-lambdaerrors-in-alarm.png](../evidence/cloudwatch-alarm-lambdaerrors-in-alarm.png) |
| 23:07:51 (16:07:51 UTC) | `LeaveWorkflow-SfnExecutionsFailed` chuyển `In alarm` | [cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png) |
| 23:07 | 2 email cảnh báo `OK -> ALARM` từ `LeaveWorkflowAlertTopic` | [email-alert-sfn.png](../evidence/email-alert-sfn.png), [email-alert-lambda.png](../evidence/email-alert-lambda.png) |
| 23:08 | Bảng `LeaveRequests`: đơn `REQ-20261224-L6EX` có `status = ERROR`, `taskToken` rỗng | [dynamodb-leaverequests-status-error.png](../evidence/dynamodb-leaverequests-status-error.png) |
| Khoảng 23:13 | Khôi phục `MANAGER_TOPIC_ARN` về `ManagerApprovalTopic` (`Last modified 5 minutes ago` lúc chụp 23:17:56) | [lambda-sendapprovalemail-env-restored.png](../evidence/lambda-sendapprovalemail-env-restored.png) |
| 23:44:15 đến 23:49:22 | Gửi đơn kiểm tra lại: execution `REQ-20261224-C8X8` gửi email thành công, hết thời gian chờ, đi nhánh `PrepareOverdue` và kết thúc `Succeeded` | [stepfunctions-leaveapprovalworkflow-after-restore.png](../evidence/stepfunctions-leaveapprovalworkflow-after-restore.png) |
| 23:47 | Cả 3 Alarm trên tài khoản PN đều `OK` | [cloudwatch-alarms-all-ok.png](../evidence/cloudwatch-alarms-all-ok.png) |

Luồng lỗi đi đúng như thiết kế ở Tuần 2. Ở [stepfunctions-leaveapprovalworkflow-error-branch.png](../evidence/stepfunctions-leaveapprovalworkflow-error-branch.png), bước `SendApprovalEmail` có biểu tượng *Caught error*, sau đó luồng đi vào `MarkErrorStatus` rồi kết thúc ở `SystemErrorFail` (kiểu `Fail`), nên execution được tính là `Failed`. `SendApprovalEmailFunction` ghi `taskToken` vào bảng trước, rồi mới lỗi khi gửi SNS. Retry của ASL chỉ bắt các lỗi tạm thời của Lambda, không bắt lỗi `NotFound` của SNS, nên luồng đi thẳng vào `MarkErrorStatus` và `taskToken` được xóa rỗng ([dynamodb-leaverequests-status-error.png](../evidence/dynamodb-leaverequests-status-error.png)). Lỗi giả lập không để lại token trong bảng.

Email cảnh báo của `LeaveWorkflow-LambdaErrors` ghi rõ hành động khi `ALARM` là gửi tới `arn:aws:sns:us-east-1:170159391325:LeaveWorkflowAlertTopic` ([email-alert-lambda.png](../evidence/email-alert-lambda.png)).

Theo [cloudwatch-alarms-all-ok.png](../evidence/cloudwatch-alarms-all-ok.png), `LambdaErrors` về `OK` lúc 23:21:26 (16:21:26 UTC) và `SfnExecutionsFailed` về `OK` lúc 23:26:51 (16:26:51 UTC), sau khi biến môi trường đã khôi phục.

Lượt gửi đơn kiểm tra lại `REQ-20261224-C8X8` bắt đầu lúc 23:44:15 và kết thúc `Succeeded` lúc 23:49:22 ([stepfunctions-leaveapprovalworkflow-after-restore.png](../evidence/stepfunctions-leaveapprovalworkflow-after-restore.png)). Log ở [stepfunctions-leaveapprovalworkflow-logging-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png) có sự kiện `TaskTimedOut` của `invoke.waitForTaskToken` lúc 23:49:21 (16:49:21 UTC). Như vậy `SendApprovalEmail` đã gửi SNS thành công và chờ phản hồi, sau đó hết thời gian chờ nên đơn đi nhánh `PrepareOverdue` rồi kết thúc `Succeeded`. Lượt này cho thấy bước gửi email chạy bình thường trở lại. Execution này chạy trên State Machine đã tạo lại lúc 23:43:30 (mục 3.2). Vì cùng tên nên ARN của State Machine không đổi và Alarm `SfnExecutionsFailed` vẫn theo dõi đúng State Machine. Các execution chạy trước lúc tạo lại, như `REQ-20261224-L6EX`, không còn trong Console nhưng đã được chụp lại ở các ảnh của mục này.

Log ở [stepfunctions-leaveapprovalworkflow-logging-after-recreate.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png) còn ghi 4 execution thất bại khác: 2 lần lỗi `InvalidParameter` khi gửi SNS lúc 23:13:41 và 23:14:48, và 2 lần `ExecutionFailed` tại state `SendApprovalEmail` lúc 23:18:44 và 23:19:00. Các lỗi này xảy ra trong lúc PN khôi phục cấu hình sau lượt giả lập lỗi và xử lý việc tạo lại State Machine. Nhóm không ghi lại từng thao tác trong khoảng thời gian này nên không đối chiếu được lỗi nào ứng với thao tác nào. Sau 23:19, log không còn execution thất bại nào, `SfnExecutionsFailed` về `OK` lúc 23:26:51 và lượt kiểm tra lại `REQ-20261224-C8X8` chạy thành công.

![Đổi MANAGER_TOPIC_ARN](../evidence/lambda-sendapprovalemail-env-wrong-topic-arn.png)
*Ảnh [lambda-sendapprovalemail-env-wrong-topic-arn.png](../evidence/lambda-sendapprovalemail-env-wrong-topic-arn.png): `MANAGER_TOPIC_ARN` đổi tạm sang Topic không tồn tại (`170159391325`, 24/12 `23:05`).*

![Execution đi nhánh lỗi](../evidence/stepfunctions-leaveapprovalworkflow-error-branch.png)
*Ảnh [stepfunctions-leaveapprovalworkflow-error-branch.png](../evidence/stepfunctions-leaveapprovalworkflow-error-branch.png): Execution `REQ-20261224-L6EX` đi qua `MarkErrorStatus`, kết thúc `Failed` ở `SystemErrorFail` (`170159391325`, 24/12 `23:08`).*

![Bản ghi ERROR](../evidence/dynamodb-leaverequests-status-error.png)
*Ảnh [dynamodb-leaverequests-status-error.png](../evidence/dynamodb-leaverequests-status-error.png): Bản ghi `REQ-20261224-L6EX` có `status = ERROR`, cột `taskToken` là `<empty>` (`170159391325`, 24/12 `23:08`).*

![Alarm SfnExecutionsFailed In alarm](../evidence/cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png)
*Ảnh [cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png): `LeaveWorkflow-SfnExecutionsFailed` ở trạng thái `In alarm` (`170159391325`, 24/12 `23:09`).*

![Alarm LambdaErrors In alarm](../evidence/cloudwatch-alarm-lambdaerrors-in-alarm.png)
*Ảnh [cloudwatch-alarm-lambdaerrors-in-alarm.png](../evidence/cloudwatch-alarm-lambdaerrors-in-alarm.png): `LeaveWorkflow-LambdaErrors` ở trạng thái `In alarm` (`170159391325`, 24/12 `23:10`).*

![Email cảnh báo SfnExecutionsFailed](../evidence/email-alert-sfn.png)
*Ảnh [email-alert-sfn.png](../evidence/email-alert-sfn.png): Email cảnh báo của `LeaveWorkflow-SfnExecutionsFailed` (`170159391325`, 24/12 `23:10`).*

![Email cảnh báo LambdaErrors](../evidence/email-alert-lambda.png)
*Ảnh [email-alert-lambda.png](../evidence/email-alert-lambda.png): Email cảnh báo của `LeaveWorkflow-LambdaErrors`, có biểu thức `SUM([m1,m2,m3,m4])` và ARN của Topic nhận (`170159391325`, 24/12 `23:10`).*

![Khôi phục MANAGER_TOPIC_ARN](../evidence/lambda-sendapprovalemail-env-restored.png)
*Ảnh [lambda-sendapprovalemail-env-restored.png](../evidence/lambda-sendapprovalemail-env-restored.png): `MANAGER_TOPIC_ARN` đã khôi phục về `ManagerApprovalTopic`, `Last modified 5 minutes ago` (`170159391325`, 24/12 `23:17`).*

![Gửi đơn kiểm tra lại](../evidence/stepfunctions-leaveapprovalworkflow-after-restore.png)
*Ảnh [stepfunctions-leaveapprovalworkflow-after-restore.png](../evidence/stepfunctions-leaveapprovalworkflow-after-restore.png): Execution `REQ-20261224-C8X8` của lượt gửi đơn kiểm tra lại kết thúc `Succeeded` qua nhánh `PrepareOverdue` (`170159391325`, 25/12 `01:24`).*

![Cả 3 Alarm OK](../evidence/cloudwatch-alarms-all-ok.png)
*Ảnh [cloudwatch-alarms-all-ok.png](../evidence/cloudwatch-alarms-all-ok.png): Cả 3 Alarm trên tài khoản PN đều ở trạng thái `OK` (`170159391325`, 24/12 `23:47`).*

---

## 8. Tự động hóa bằng CloudFormation

Kế hoạch có phần IaC làm thêm nếu còn thời gian: TN viết phần template CloudFormation cho bảng `LeaveRequests` và Dashboard `LeaveWorkflowDashboard`, PN viết phần cho `LeaveWorkflowAlertTopic` và 3 Alarm, ghép thành 1 template, deploy thử thành một stack riêng rồi xóa. Nhóm chưa thực hiện phần này. Trong repo chưa có file template và chưa có ảnh minh chứng của stack CloudFormation. Thông số của Dashboard và 3 Alarm đã lưu ở [`leave-workflow-dashboard.json`](../src/cloudwatch/leave-workflow-dashboard.json) và [`alarms.md`](../src/cloudwatch/alarms.md) để dựng lại khi cần.

---

## 9. Hạn chế và việc còn lại

| # | Vấn đề | Mục liên quan | Hướng xử lý |
| :---: | :--- | :--- | :--- |
| 1 | Chưa thực hiện phần IaC bằng CloudFormation. | Mục 8 | Phần làm thêm, không bắt buộc. Dashboard và 3 Alarm dựng lại được từ các file trong [`src/cloudwatch/`](../src/cloudwatch/). |

---

[Bảo mật và kiểm thử tích hợp Tuần 3](./1-security-and-integration.md) · [Trở về báo cáo Tuần 3](../README.md)
