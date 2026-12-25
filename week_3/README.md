# Tuần 3 - Tích hợp, bảo mật và giám sát bằng Amazon CloudWatch

**Thời gian thực hiện:** 22/12/2026 - 25/12/2026

**Nhóm thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Môi trường triển khai:** AWS Academy Learner Lab (2 tài khoản `590183819064` và `170159391325`)

**Region:** `us-east-1`

**Tags:** `Project: LeaveWorkflow` | `Owner: 24110041_24110042`

## 1. Mục tiêu Tuần 3

- Bật *Request Validator* cho 2 tuyến `POST /leaves` và `GET /decision`, đặt *Throttling* cho stage `prod`.
- Kiểm tra mã hóa của bảng `LeaveRequests` và 2 SNS Topic, bật *Point-in-time recovery* cho bảng, xem lại quyền của `LabRole`.
- Rà soát log của các hàm Lambda, bảo đảm không ghi `taskToken` và email ra log.
- Bật access logs cho API, Logging cho State Machine, đặt retention `7 ngày`, viết 2 truy vấn Logs Insights, tạo 3 Alarm và Dashboard `LeaveWorkflowDashboard`.
- Kiểm thử lại sau khi bật bảo mật: các ca `400`, `409`, bấm link sau khi đơn quá hạn, bấm Approve và Reject cùng lúc, chạy lại E2E `APPROVED` và `REJECTED`.
- Kích hoạt thử 3 Alarm để kiểm tra email cảnh báo, sau đó khôi phục cấu hình.
- Xử lý 3 việc tồn đọng của Tuần 2: đơn `REQ-20261216-8FQA`, subscription và placeholder ARN trong tệp ASL.

## 2. Danh sách tài nguyên đã triển khai

| Dịch vụ | Tên tài nguyên | Cấu hình chính | Người phụ trách chính |
| :--- | :--- | :--- | :--- |
| **Amazon API Gateway** | `LeaveApprovalAPI`, Model `LeaveRequestModel` | `POST /leaves`: *Validate body* theo Model 8 trường bắt buộc. `GET /decision`: bắt buộc 3 query string `requestId`, `decision`, `taskToken` | Tuyết Như (`24110041`) |
| **Amazon API Gateway** | Stage `prod` | Access logs ghi vào `/aws/apigateway/LeaveApprovalAPI-prod` (7 trường), CloudWatch log role là `LabRole` | Tuyết Như (`24110041`) |
| **Amazon API Gateway** | Stage `prod` | *Throttling* `Rate 10`, `Burst 20` | Phương Như (`24110042`) |
| **AWS Lambda** | `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction` | Thêm dòng log `status=<mã> requestId=<mã đơn>` | Tuyết Như (`24110041`) |
| **Amazon DynamoDB** | `LeaveRequests` | Mã hóa `AWS-owned key` (Tuyết Như), bật *Point-in-time recovery* 35 ngày (Phương Như) | Tuyết Như, Phương Như |
| **AWS Step Functions** | `LeaveApprovalWorkflow` | Logging mức `ERROR`, không tích *Include execution data*, log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` | Phương Như (`24110042`) |
| **Amazon CloudWatch Logs** | Retention `1 week` | Tuyết Như: log của `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction` và access logs. Phương Như: log của `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction` và State Machine | Tuyết Như, Phương Như |
| **Amazon SNS** | `LeaveWorkflowAlertTopic` | `Standard`, subscription email `Confirmed`, nhận thông báo từ 3 Alarm | Phương Như (`24110042`) |
| **Amazon CloudWatch** | `LeaveWorkflow-Api5XX` | `5XXError >= 1` của `LeaveApprovalAPI` stage `prod`, `Sum`, `1 minute` | Tuyết Như (`24110041`) |
| **Amazon CloudWatch** | `LeaveWorkflow-SfnExecutionsFailed` | `ExecutionsFailed >= 1` của `LeaveApprovalWorkflow`, `Sum`, `1 minute` | Phương Như (`24110042`) |
| **Amazon CloudWatch** | `LeaveWorkflow-LambdaErrors` | `SUM([m1,m2,m3,m4]) >= 1` trên metric `Errors` của 4 hàm, `1 minute` | Phương Như (`24110042`) |
| **Amazon CloudWatch** | `LeaveWorkflowDashboard` | 5 widget gồm 4 biểu đồ (Step Functions, Lambda Errors, Lambda Duration, API Gateway) và 1 widget trạng thái 3 Alarm | Tuyết Như (`24110041`) |

Mỗi người chụp minh chứng trên tài khoản của mình: Tuyết Như trên `590183819064`, Phương Như trên `170159391325`. Các tài nguyên mới đều gắn đủ 2 Tags, riêng Dashboard không có mục Tags. Tên tài nguyên thống nhất theo [lược đồ dữ liệu dùng chung](../docs/data-schema.md).

## 3. Mã nguồn

| Tệp | Nội dung |
| :--- | :--- |
| [`src/api_gateway/leave-request-model.json`](./src/api_gateway/leave-request-model.json) | Schema của Model `LeaveRequestModel` |
| [`src/api_gateway/access-log-format.json`](./src/api_gateway/access-log-format.json) | Định dạng access log của stage `prod` |
| [`src/lambda/submit_leave.py`](./src/lambda/submit_leave.py) | `SubmitLeaveFunction` bản Tuần 3 (thêm dòng log trạng thái) |
| [`src/lambda/process_approval_callback.py`](./src/lambda/process_approval_callback.py) | `ProcessApprovalCallbackFunction` bản Tuần 3 (thêm dòng log trạng thái) |
| [`src/cloudwatch/logs-insights-queries.md`](./src/cloudwatch/logs-insights-queries.md) | 2 truy vấn Logs Insights: đếm lỗi `4XX`/`5XX`, tìm lượt `409` theo mã đơn |
| [`src/cloudwatch/leave-workflow-dashboard.json`](./src/cloudwatch/leave-workflow-dashboard.json) | Mã JSON của Dashboard (ARN theo tài khoản `590183819064`, cần đổi Account ID khi dùng trên tài khoản khác) |
| [`src/cloudwatch/alarms.md`](./src/cloudwatch/alarms.md) | Thông số của 3 Alarm `LeaveWorkflow-Api5XX`, `LeaveWorkflow-SfnExecutionsFailed`, `LeaveWorkflow-LambdaErrors` |

Bản Tuần 2 của 2 hàm Lambda vẫn giữ nguyên tại [`week_2/src/lambda/`](../week_2/src/lambda/).

## 4. Kết quả hoàn thành & Minh chứng

Tổng cộng **68 ảnh minh chứng** tại [`evidence/`](./evidence/): 33 ảnh của Tuyết Như (tài khoản `590183819064`) và 35 ảnh của Phương Như (tài khoản `170159391325`).

**Bảo mật API Gateway**
- [x] **Request Validator:** Model 8 trường bắt buộc, `POST /leaves` dùng *Validate body*, `GET /decision` bắt buộc 3 query string, deploy lên `prod` ([model](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel.png), [POST /leaves](./evidence/apigateway-leaveapprovalapi-validator-post-leaves.png), [GET /decision](./evidence/apigateway-leaveapprovalapi-validator-get-decision.png), [deploy prod](./evidence/apigateway-leaveapprovalapi-deploy-prod.png)).
- [x] **Throttling:** stage `prod` đặt `Rate 10`, `Burst 20` ([throttling](./evidence/apigateway-leaveapprovalapi-prod-throttling.png)).

**Dữ liệu, quyền và log**
- [x] **Mã hóa:** bảng `LeaveRequests` dùng `AWS-owned key`, 2 Topic `ManagerApprovalTopic` và `EmployeeNotificationTopic` đang `Disabled` ([DynamoDB](./evidence/dynamodb-leaverequests-encryption.png), [ManagerApprovalTopic](./evidence/sns-managerapprovaltopic-encryption.png), [EmployeeNotificationTopic](./evidence/sns-employeenotificationtopic-encryption.png)).
- [x] **PITR:** bảng `LeaveRequests` bật *Point-in-time recovery*, lưu 35 ngày ([PITR](./evidence/dynamodb-leaverequests-pitr-enabled.png)).
- [x] **`LabRole`:** role có 7 policy. Learner Lab không cho tạo Role mới (`iam:CreateRole` bị từ chối) nên nhóm tiếp tục dùng `LabRole` ([LabRole](./evidence/iam-labrole-permissions.png), [tạo Role bị chặn](./evidence/iam-createrole-access-denied.png)).
- [x] **Log không có `taskToken`:** log của `ProcessApprovalCallbackFunction` chỉ có `status=200 requestId=REQ-20261224-EW2R`, log của `SendApprovalEmailFunction` chỉ có các dòng `START`/`END`/`REPORT` (tận dụng log ngày 17/12 vì mã hàm không đổi trong Tuần 3) ([ProcessApprovalCallbackFunction](./evidence/cloudwatch-processapprovalcallback-log-no-tasktoken.png), [SendApprovalEmailFunction](./evidence/cloudwatch-sendapprovalemail-log-no-tasktoken.png)).

**Kiểm thử tích hợp**
- [x] **TC3-01, `GET /decision` thiếu `taskToken` → `400`:** Validator chặn trước khi gọi Lambda ([400 thiếu tham số](./evidence/apigateway-decision-400-missing-param.png)).
- [x] **TC3-02, `POST /leaves` thiếu `reason` → `400 Invalid request body`** ([400 body sai](./evidence/apigateway-leaves-400-invalid-body.png)).
- [x] **TC3-03, `POST /leaves` gửi lại mã `REQ-20261224-EW2R` → `409`** ([409 trùng mã đơn](./evidence/apigateway-leaves-409-duplicate-requestid.png)).
- [x] **TC3-04, E2E `APPROVED` (`REQ-20261224-EW2R`):** [execution `Succeeded`](./evidence/stepfunctions-leaveapprovalworkflow-e2e-approved.png), [DynamoDB](./evidence/dynamodb-leaverequests-e2e-approved.png), [email nhân viên](./evidence/email-employee-e2e-approved.png).
- [x] **TC3-05, bấm link sau khi đơn `OVERDUE` → `409` (`REQ-20261224-L834`):** [execution qua `PrepareOverdue`](./evidence/stepfunctions-leaveapprovalworkflow-overdue.png), [409 sau quá hạn](./evidence/apigateway-decision-409-after-overdue.png).
- [x] **TC3-06, gửi Approve và Reject cùng lúc → 1 lượt `200`, 1 lượt `409` (`REQ-20261224-8859`):** [kết quả 200 và 409](./evidence/apigateway-decision-concurrent-200-409.png), [bản ghi chỉ có trạng thái `APPROVED`](./evidence/dynamodb-leaverequests-concurrent-result.png).
- [x] **TC3-07, E2E `REJECTED` (`REQ-20261224-CEHR`):** [execution `Succeeded`](./evidence/stepfunctions-leaveapprovalworkflow-e2e-rejected.png), [DynamoDB](./evidence/dynamodb-leaverequests-e2e-rejected.png), [email nhân viên](./evidence/email-employee-e2e-rejected.png).

**Giám sát bằng Amazon CloudWatch**
- [x] **Access logs của API:** log role `LabRole`, cấu hình stage `prod` và các dòng log `201`, `400`, `409` ([log role](./evidence/apigateway-settings-cloudwatch-log-role.png), [cấu hình](./evidence/apigateway-prod-access-logs-config.png), [log events](./evidence/cloudwatch-apigateway-access-logs-events.png)).
- [x] **Logging của State Machine:** mức `ERROR`, không tích *Include execution data* ([cấu hình](./evidence/stepfunctions-leaveapprovalworkflow-logging-config.png), [log group](./evidence/cloudwatch-loggroup-vendedlogs-states.png)). State Machine bị xóa nhầm và được tạo lại lúc 23:43:30 ngày 24/12, Logging và 2 Tags được bật lại như cũ ([Logging sau khi tạo lại](./evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png), [Tags sau khi tạo lại](./evidence/stepfunctions-leaveapprovalworkflow-tags-after-recreate.png)).
- [x] **Retention `1 week`:** [log group trên tài khoản Tuyết Như](./evidence/cloudwatch-loggroups-tn-retention-7d.png), [log group trên tài khoản Phương Như](./evidence/cloudwatch-loggroups-pn-retention-7d.png).
- [x] **Logs Insights:** truy vấn 1 ra 2 dòng `400` và `409` của `POST /leaves`, truy vấn 2 ra 2 lượt `409` của `REQ-20261224-EW2R` ([truy vấn 4XX/5XX](./evidence/cloudwatch-logsinsights-query-4xx-5xx.png), [truy vấn 409](./evidence/cloudwatch-logsinsights-query-409-requestid.png)).
- [x] **`LeaveWorkflowAlertTopic`:** [chi tiết](./evidence/sns-leaveworkflowalerttopic-details.png), [tags](./evidence/sns-leaveworkflowalerttopic-tags.png), [subscription `Confirmed`](./evidence/sns-leaveworkflowalerttopic-subscription-confirmed.png).
- [x] **3 Alarm:** `LeaveWorkflow-Api5XX` ([cấu hình](./evidence/cloudwatch-alarm-api5xx-config.png), [tags](./evidence/cloudwatch-alarm-api5xx-tags.png)), `LeaveWorkflow-SfnExecutionsFailed` ([cấu hình](./evidence/cloudwatch-alarm-sfnexecutionsfailed-config.png), [tags](./evidence/cloudwatch-alarm-sfnexecutionsfailed-tags.png)), `LeaveWorkflow-LambdaErrors` ([cấu hình](./evidence/cloudwatch-alarm-lambdaerrors-config.png), [tags](./evidence/cloudwatch-alarm-lambdaerrors-tags.png)).
- [x] **Dashboard `LeaveWorkflowDashboard`:** đủ 5 widget, gồm 4 biểu đồ và 1 widget trạng thái 3 Alarm ([dashboard](./evidence/cloudwatch-dashboard-leaveworkflowdashboard.png)).

**Kích hoạt thử Alarm**
- [x] **`LeaveWorkflow-Api5XX`:** xóa tạm biến `TABLE_NAME` của `SubmitLeaveFunction`, API trả `500` lúc 00:15 ngày 25/12, Alarm chuyển `In alarm` lúc 00:16 và gửi email. Sau khi thêm lại biến, đơn `REQ-20261224-SQWE` trả `201` và Alarm về `OK` lúc 00:20 ([xóa biến](./evidence/lambda-submitleavefunction-env-table-name-removed.png), [API trả 500](./evidence/apigateway-leaves-5xx-trigger.png), [In alarm](./evidence/cloudwatch-alarm-api5xx-in-alarm.png), [email cảnh báo](./evidence/email-alert-api5xx.png), [đã khôi phục](./evidence/lambda-submitleavefunction-env-restored.png), [201 sau khi khôi phục](./evidence/apigateway-leaves-201-after-restore.png), [3 Alarm OK](./evidence/cloudwatch-alarms-tn-all-ok.png)).
- [x] **`LeaveWorkflow-SfnExecutionsFailed` và `LeaveWorkflow-LambdaErrors`:** đổi tạm `MANAGER_TOPIC_ARN` của `SendApprovalEmailFunction` thành `ManagerApprovalTopic-NotExist` lúc 23:05 ngày 24/12. Đơn `REQ-20261224-L6EX` chạy vào `SystemErrorFail` (execution `Failed`) và được ghi `ERROR`, 2 Alarm chuyển `In alarm` lúc 23:07 và gửi email. Biến được khôi phục khoảng 23:13, cả 3 Alarm về `OK` lúc 23:47. Đơn kiểm tra lại `REQ-20261224-C8X8` gửi email thành công và kết thúc `Succeeded` ([đổi biến](./evidence/lambda-sendapprovalemail-env-wrong-topic-arn.png), [execution lỗi](./evidence/stepfunctions-leaveapprovalworkflow-error-branch.png), [DynamoDB `ERROR`](./evidence/dynamodb-leaverequests-status-error.png), [Sfn In alarm](./evidence/cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png), [Lambda In alarm](./evidence/cloudwatch-alarm-lambdaerrors-in-alarm.png), [email Sfn](./evidence/email-alert-sfn.png), [email Lambda](./evidence/email-alert-lambda.png), [đã khôi phục](./evidence/lambda-sendapprovalemail-env-restored.png), [3 Alarm OK](./evidence/cloudwatch-alarms-all-ok.png), [đơn kiểm tra lại](./evidence/stepfunctions-leaveapprovalworkflow-after-restore.png)).

**Xử lý tồn đọng Tuần 2**
- [x] **Đơn `REQ-20261216-8FQA`:** execution chạy theo bản ASL cũ nên ghi `TIMED_OUT` thay vì `OVERDUE`. Bản ghi được giữ lại và ghi chú là dữ liệu thử ([execution](./evidence/stepfunctions-req-20261216-8fqa-timed-out.png), [bản ghi đã ghi chú](./evidence/dynamodb-leaverequests-8fqa-resolved.png)).
- [x] **Subscription:** cả 4 subscription trên `590183819064` đều `Confirmed`, ảnh chụp ngày 22/12 khi xử lý tồn đọng Tuần 2 ([subscriptions](./evidence/sns-subscriptions-all-confirmed.png)).
- [x] **Placeholder ARN:** commit `33b5183` đổi các ARN thật trong tệp ASL thành placeholder, commit `c646fb1` sửa dòng 139 thành `<EMPLOYEE_NOTIFICATION_TOPIC_ARN>`. Ảnh chụp thư mục `week_2/src` trên GitHub có commit `33b5183` ([commit trên GitHub](./evidence/github-asl-placeholder-commit.png)).

## 5. Tài liệu Tuần 3

| Tài liệu | Nội dung |
| :--- | :--- |
| [`0-plan.md`](./0-plan.md) | Kế hoạch và bảng phân công Tuần 3 |
| [`docs/1-security-and-integration.md`](./docs/1-security-and-integration.md) | Cấu hình bảo mật, mã hóa, quyền `LabRole` và kết quả các ca kiểm thử tích hợp |
| [`docs/2-monitoring-and-alerting.md`](./docs/2-monitoring-and-alerting.md) | Access logs, Logging, retention, Logs Insights, 3 Alarm, Dashboard và kết quả kích hoạt thử Alarm |

## 6. Phân công và nhật ký công việc - Tuần 3

Tổng hợp phân công của hai thành viên, nhật ký chi tiết theo mốc thời gian trên từng ảnh minh chứng, tổng thời lượng làm việc và phần ghi nhận công cụ AI hỗ trợ. Xem chi tiết tại [Phân công và nhật ký công việc Tuần 3](./worklog-week-3.md).

## 7. Kế hoạch Tuần 4

Tuần 4 tập trung vào kiểm tra tổng thể, tối ưu chi phí, dọn dẹp tài nguyên, báo cáo cuối và video demo. Kế hoạch chi tiết xem tại [`week_4/0-plan.md`](../week_4/0-plan.md).

---

[Trở về trang chủ repository](../README.md)
