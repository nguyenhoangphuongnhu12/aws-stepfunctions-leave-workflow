# Phân công và nhật ký công việc - Tuần 3

**Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

**Thành viên nhóm:**
- Huỳnh Trương Tuyết Như - MSSV: `24110041`
- Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Thời gian thực hiện:** 22/12/2026 - 25/12/2026 (Múi giờ Việt Nam `UTC+07:00`).  
**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (US East, N. Virginia), 2 tài khoản `590183819064` (Tuyết Như) và `170159391325` (Phương Như).  
**Thẻ quản lý (Tags):** `Project = LeaveWorkflow` | `Owner = 24110041_24110042`.

---

## 1. Phân công nhiệm vụ Tuần 3

| Nhóm công việc | Người phụ trách | Nội dung thực hiện & xác nhận | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Bảo mật API Gateway** | Huỳnh Trương Tuyết Như (`24110041`) | Tạo Model `LeaveRequestModel` 8 trường bắt buộc, bật *Validate body* cho `POST /leaves`, bắt buộc 3 query string cho `GET /decision`, deploy lại stage `prod`. | [leave-request-model.json](./src/api_gateway/leave-request-model.json), [Model](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel.png), [Validator POST](./evidence/apigateway-leaveapprovalapi-validator-post-leaves.png), [Validator GET](./evidence/apigateway-leaveapprovalapi-validator-get-decision.png), [Deploy](./evidence/apigateway-leaveapprovalapi-deploy-prod.png) |
| **Throttling, PITR và quyền `LabRole`** | Nguyễn Hoàng Phương Như (`24110042`) | Đặt `Rate 10`, `Burst 20` cho stage `prod`, bật *Point-in-time recovery* 35 ngày cho `LeaveRequests`, đối chiếu 7 policy của `LabRole` và thử tạo Role riêng (bị chặn). | [throttling](./evidence/apigateway-leaveapprovalapi-prod-throttling.png), [PITR](./evidence/dynamodb-leaverequests-pitr-enabled.png), [LabRole](./evidence/iam-labrole-permissions.png), [CreateRole bị chặn](./evidence/iam-createrole-access-denied.png) |
| **Mã hóa và rà soát log Lambda** | Cả nhóm | Tuyết Như ghi nhận mã hóa của bảng và 2 SNS Topic, thêm dòng `print(f"status=... requestId=...")` và `request_id = "-"` cho 2 hàm của mình. Phương Như rà soát 2 hàm `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction`. | [submit_leave.py](./src/lambda/submit_leave.py), [process_approval_callback.py](./src/lambda/process_approval_callback.py), [Mã hóa DynamoDB](./evidence/dynamodb-leaverequests-encryption.png), [Mã hóa ManagerApprovalTopic](./evidence/sns-managerapprovaltopic-encryption.png), [Mã hóa EmployeeNotificationTopic](./evidence/sns-employeenotificationtopic-encryption.png), [Log callback](./evidence/cloudwatch-processapprovalcallback-log-no-tasktoken.png), [Log gửi email](./evidence/cloudwatch-sendapprovalemail-log-no-tasktoken.png) |
| **Kiểm thử tích hợp TC3-01 đến TC3-04** | Huỳnh Trương Tuyết Như (`24110041`) | `400` thiếu `taskToken`, `400` body sai, `409` trùng `requestId`, E2E `APPROVED` sau khi bật bảo mật. | [Tài liệu 1, mục 7](./docs/1-security-and-integration.md#7-kiểm-thử-tích-hợp-sau-khi-bật-bảo-mật) |
| **Kiểm thử tích hợp TC3-05 đến TC3-07** | Nguyễn Hoàng Phương Như (`24110042`) | Bấm link sau khi đơn `OVERDUE`, gửi Approve và Reject cùng lúc, E2E `REJECTED` sau khi bật bảo mật. | [Tài liệu 1, mục 7](./docs/1-security-and-integration.md#7-kiểm-thử-tích-hợp-sau-khi-bật-bảo-mật) |
| **Giám sát API Gateway** | Huỳnh Trương Tuyết Như (`24110041`) | Bật access logs cho stage `prod`, viết 2 truy vấn Logs Insights, tạo Alarm `LeaveWorkflow-Api5XX` và Dashboard `LeaveWorkflowDashboard`. | [access-log-format.json](./src/api_gateway/access-log-format.json), [logs-insights-queries.md](./src/cloudwatch/logs-insights-queries.md), [leave-workflow-dashboard.json](./src/cloudwatch/leave-workflow-dashboard.json) |
| **Giám sát Step Functions, Lambda và kênh cảnh báo** | Nguyễn Hoàng Phương Như (`24110042`) | Tạo `LeaveWorkflowAlertTopic`, bật Logging cho State Machine, tạo 2 Alarm `LeaveWorkflow-SfnExecutionsFailed` và `LeaveWorkflow-LambdaErrors`. | [alarms.md](./src/cloudwatch/alarms.md), [Tài liệu 2, mục 2, 3.2 và 5](./docs/2-monitoring-and-alerting.md) |
| **Kích hoạt thử Alarm** | Cả nhóm | Tuyết Như xóa tạm `TABLE_NAME` để kích hoạt `Api5XX`. Phương Như đổi tạm `MANAGER_TOPIC_ARN` để kích hoạt 2 Alarm còn lại. Cả 2 đều khôi phục và xác nhận Alarm về `OK`. | [Tài liệu 2, mục 7](./docs/2-monitoring-and-alerting.md#7-kích-hoạt-thử-các-alarm) |
| **Xử lý tồn đọng Tuần 2** | Cả nhóm | Tuyết Như ghi chú đơn `REQ-20261216-8FQA` và xác nhận 4 subscription `Confirmed`. Phương Như đổi ARN thật trong tệp ASL thành placeholder. | [Tài liệu 1, mục 8](./docs/1-security-and-integration.md#8-xử-lý-tồn-đọng-tuần-2) |
| **Tài liệu & báo cáo Tuần 3** | Cả nhóm (`24110041` & `24110042`) | Tuyết Như viết [`README.md`](./README.md) và [`docs/1-security-and-integration.md`](./docs/1-security-and-integration.md). Phương Như viết [`docs/2-monitoring-and-alerting.md`](./docs/2-monitoring-and-alerting.md), [`worklog-week-3.md`](./worklog-week-3.md) và bổ sung 7 tài nguyên Tuần 3 vào [`docs/data-schema.md`](../docs/data-schema.md). | 68 ảnh tại [`evidence/`](./evidence/) |

---

## 2. Nhật ký chi tiết triển khai trên AWS (đối chiếu từ ảnh minh chứng)

Mốc thời gian dưới đây lấy từ **đồng hồ hệ thống (`UTC+07:00`)** trên thanh tác vụ của từng ảnh tại [`week_3/evidence/`](./evidence/). Ở các ảnh biến môi trường của Lambda, thời điểm thay đổi được tính từ mục `Last modified` vì mục `Last updated` chỉ là lúc tải lại bảng.

### 2.1. Huỳnh Trương Tuyết Như - Account `590183819064` (33 ảnh)

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **22/12** `21:22` | Amazon SNS (Subscriptions) | Cả 4 subscription đều `Confirmed`, không còn `Pending confirmation` (tồn đọng Tuần 2). | [sns-subscriptions-all-confirmed.png](./evidence/sns-subscriptions-all-confirmed.png) |
| **24/12** `21:07` | Step Functions (`REQ-20261216-8FQA`) | Execution có output `"status": "TIMED_OUT"` do chạy bản ASL cũ. | [stepfunctions-req-20261216-8fqa-timed-out.png](./evidence/stepfunctions-req-20261216-8fqa-timed-out.png) |
| **24/12** `21:12` | DynamoDB `LeaveRequests` | Giữ bản ghi `8FQA`, sửa `reviewerNote` thành ghi chú dữ liệu thử. | [dynamodb-leaverequests-8fqa-resolved.png](./evidence/dynamodb-leaverequests-8fqa-resolved.png) |
| **24/12** `21:20` | API Gateway (Model) | Tạo `LeaveRequestModel` (`application/json`, 8 trường bắt buộc, `requestId` theo mẫu `REQ-YYYYMMDD-XXXX`). | [apigateway-leaveapprovalapi-model-leaverequestmodel.png](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel.png) |
| **24/12** `21:25` | API `POST /leaves` | Request validator `Validate body`, request body gắn `LeaveRequestModel`. | [apigateway-leaveapprovalapi-validator-post-leaves.png](./evidence/apigateway-leaveapprovalapi-validator-post-leaves.png) |
| **24/12** `21:28` | API `GET /decision` | Request validator `Validate query string parameters and headers`, 3 query string `Required = True`. | [apigateway-leaveapprovalapi-validator-get-decision.png](./evidence/apigateway-leaveapprovalapi-validator-get-decision.png) |
| **24/12** `21:31` | API Gateway (Stage `prod`) | Bản deploy `0ztxeo` lúc `21:30`, mô tả `Week 3 - Request Validator`, `Active`. | [apigateway-leaveapprovalapi-deploy-prod.png](./evidence/apigateway-leaveapprovalapi-deploy-prod.png) |
| **24/12** `21:32 – 21:34` | DynamoDB, SNS (Encryption) | Bảng dùng `AWS-owned key`. `ManagerApprovalTopic` và `EmployeeNotificationTopic` có Encryption `Disabled`. | [dynamodb-leaverequests-encryption.png](./evidence/dynamodb-leaverequests-encryption.png), [sns-managerapprovaltopic-encryption.png](./evidence/sns-managerapprovaltopic-encryption.png), [sns-employeenotificationtopic-encryption.png](./evidence/sns-employeenotificationtopic-encryption.png) |
| **24/12** `22:08` | Lambda `ProcessApprovalCallbackFunction` (Log) | Log chỉ có dòng `status=200 requestId=REQ-20261224-EW2R`, không có `taskToken`. | [cloudwatch-processapprovalcallback-log-no-tasktoken.png](./evidence/cloudwatch-processapprovalcallback-log-no-tasktoken.png) |
| **24/12** `22:11 – 22:15` | TC3-04: E2E `APPROVED` (`REQ-20261224-EW2R`) | Execution chạy `22:01:35 – 22:02:36`, `Succeeded`. Bảng ghi `APPROVED`, `taskToken = <empty>`. Nhân viên nhận email `APPROVED` lúc `22:02`. | [stepfunctions-leaveapprovalworkflow-e2e-approved.png](./evidence/stepfunctions-leaveapprovalworkflow-e2e-approved.png), [dynamodb-leaverequests-e2e-approved.png](./evidence/dynamodb-leaverequests-e2e-approved.png), [email-employee-e2e-approved.png](./evidence/email-employee-e2e-approved.png) |
| **24/12** `22:17` | TC3-01: `GET /decision` | Thiếu `taskToken`: API trả `Missing required request parameters: [taskToken]`. | [apigateway-decision-400-missing-param.png](./evidence/apigateway-decision-400-missing-param.png) |
| **24/12** `22:19` | TC3-02: `POST /leaves` | Body thiếu `reason`: `HTTP/2 400`, `Invalid request body`. | [apigateway-leaves-400-invalid-body.png](./evidence/apigateway-leaves-400-invalid-body.png) |
| **24/12** `22:20` | TC3-03: `POST /leaves` | Gửi lại mã `REQ-20261224-EW2R`: `HTTP/2 409`, `Ma don requestId da ton tai`. | [apigateway-leaves-409-duplicate-requestid.png](./evidence/apigateway-leaves-409-duplicate-requestid.png) |
| **24/12** `22:24` | API Gateway (Settings) | Khai báo `LabRole` làm CloudWatch log role, Console báo cập nhật thành công. | [apigateway-settings-cloudwatch-log-role.png](./evidence/apigateway-settings-cloudwatch-log-role.png) |
| **24/12** `22:28` | API Gateway (Stage `prod`) | `Access logging = Active`, execution logging và data tracing `Inactive`. | [apigateway-prod-access-logs-config.png](./evidence/apigateway-prod-access-logs-config.png) |
| **24/12** `22:32` | CloudWatch Logs (access log) | 3 dòng log JSON 7 trường cho 3 lượt `POST /leaves` (`201`, `400`, `409`) gửi lúc `22:29`. | [cloudwatch-apigateway-access-logs-events.png](./evidence/cloudwatch-apigateway-access-logs-events.png) |
| **24/12** `22:34` | CloudWatch Logs (Retention) | 3 log group của Tuyết Như đặt `1 week`. | [cloudwatch-loggroups-tn-retention-7d.png](./evidence/cloudwatch-loggroups-tn-retention-7d.png) |
| **24/12** `22:39` | Logs Insights (truy vấn 1) | Đếm lỗi theo mã: `400 POST /leaves` 1 lượt, `409 POST /leaves` 1 lượt. | [cloudwatch-logsinsights-query-4xx-5xx.png](./evidence/cloudwatch-logsinsights-query-4xx-5xx.png) |
| **24/12** `22:47` | Logs Insights (truy vấn 2) | Tìm lượt `409` theo mã đơn: `REQ-20261224-EW2R` có 2 lượt. | [cloudwatch-logsinsights-query-409-requestid.png](./evidence/cloudwatch-logsinsights-query-409-requestid.png) |
| **24/12** `23:11 – 23:12` | CloudWatch Alarm `LeaveWorkflow-Api5XX` | `5XXError >= 1`, `Sum`, `1 minute`, gửi về `LeaveWorkflowAlertTopic`, đủ 2 Tags. | [cloudwatch-alarm-api5xx-config.png](./evidence/cloudwatch-alarm-api5xx-config.png), [cloudwatch-alarm-api5xx-tags.png](./evidence/cloudwatch-alarm-api5xx-tags.png) |
| **25/12** `00:05` | CloudWatch Dashboard `LeaveWorkflowDashboard` | 4 biểu đồ và widget trạng thái 3 Alarm, cả 3 Alarm đều `OK`. | [cloudwatch-dashboard-leaveworkflowdashboard.png](./evidence/cloudwatch-dashboard-leaveworkflowdashboard.png) |
| **25/12** `00:13 – 00:17` | Kích hoạt thử `Api5XX` | Xóa tạm `TABLE_NAME` (khoảng `00:13`). `POST /leaves` trả `500` lúc `00:15:11`. Alarm chuyển `In alarm` lúc `00:16:04`, email cảnh báo đến lúc `00:16`. | [lambda-submitleavefunction-env-table-name-removed.png](./evidence/lambda-submitleavefunction-env-table-name-removed.png), [apigateway-leaves-5xx-trigger.png](./evidence/apigateway-leaves-5xx-trigger.png), [cloudwatch-alarm-api5xx-in-alarm.png](./evidence/cloudwatch-alarm-api5xx-in-alarm.png), [email-alert-api5xx.png](./evidence/email-alert-api5xx.png) |
| **25/12** `00:18 – 00:21` | Khôi phục sau thử `Api5XX` | Thêm lại `TABLE_NAME` (khoảng `00:18`). Gửi lại cùng đơn lúc `00:19:36` nhận `201` (`REQ-20261224-SQWE`). `Api5XX` về `OK` lúc `00:20:04`. | [lambda-submitleavefunction-env-restored.png](./evidence/lambda-submitleavefunction-env-restored.png), [apigateway-leaves-201-after-restore.png](./evidence/apigateway-leaves-201-after-restore.png), [cloudwatch-alarms-tn-all-ok.png](./evidence/cloudwatch-alarms-tn-all-ok.png) |

### 2.2. Nguyễn Hoàng Phương Như - Account `170159391325` (35 ảnh)

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **23/12** `21:44` | API Gateway (Stage `prod`) | Đặt Throttling `Rate 10`, `Burst 20`, Console báo *Successfully updated stage 'prod'*. | [apigateway-leaveapprovalapi-prod-throttling.png](./evidence/apigateway-leaveapprovalapi-prod-throttling.png) |
| **23/12** `22:06` | IAM `LabRole` | Role gắn 7 policy (4 *AWS managed*, 3 *Customer managed*). | [iam-labrole-permissions.png](./evidence/iam-labrole-permissions.png) |
| **23/12** `22:10` | IAM (Create role) | Thử tạo `TestLeastPrivilegeRole`, bị từ chối vì thiếu quyền `iam:CreateRole`. | [iam-createrole-access-denied.png](./evidence/iam-createrole-access-denied.png) |
| **23/12** `22:13` | DynamoDB `LeaveRequests` (Backups) | PITR `On`, lưu `35 days`, *Earliest restore point* `22:13:37`. | [dynamodb-leaverequests-pitr-enabled.png](./evidence/dynamodb-leaverequests-pitr-enabled.png) |
| **23/12** `22:26` | Lambda `SendApprovalEmailFunction` (Log) | Log stream ngày 17/12 chỉ có `INIT_START`, `START`, `END`, `REPORT`. | [cloudwatch-sendapprovalemail-log-no-tasktoken.png](./evidence/cloudwatch-sendapprovalemail-log-no-tasktoken.png) |
| **24/12** `21:20 – 21:22` | TC3-05: Bấm link sau `OVERDUE` (`REQ-20261224-L834`) | Execution `21:17:44 – 21:18:50` đi nhánh `PrepareOverdue`, `Succeeded`. Bấm link Approve lúc `21:22` nhận `409`. | [stepfunctions-leaveapprovalworkflow-overdue.png](./evidence/stepfunctions-leaveapprovalworkflow-overdue.png), [apigateway-decision-409-after-overdue.png](./evidence/apigateway-decision-409-after-overdue.png) |
| **24/12** `21:35 – 21:40` | TC3-06: Approve và Reject cùng lúc (`REQ-20261224-8859`) | 1 lượt `200` (`APPROVED`), 1 lượt `409` lúc `21:35:22`. Bảng quét lúc `21:39` chỉ có trạng thái `APPROVED`. | [apigateway-decision-concurrent-200-409.png](./evidence/apigateway-decision-concurrent-200-409.png), [dynamodb-leaverequests-concurrent-result.png](./evidence/dynamodb-leaverequests-concurrent-result.png) |
| **24/12** `21:43 – 22:04` | TC3-07: E2E `REJECTED` (`REQ-20261224-CEHR`) | Execution `21:25:19 – 21:27:11`, `Succeeded`. Bảng ghi `REJECTED`, `taskToken = <empty>`. Nhân viên nhận email `REJECTED` lúc `21:27`. | [stepfunctions-leaveapprovalworkflow-e2e-rejected.png](./evidence/stepfunctions-leaveapprovalworkflow-e2e-rejected.png), [dynamodb-leaverequests-e2e-rejected.png](./evidence/dynamodb-leaverequests-e2e-rejected.png), [email-employee-e2e-rejected.png](./evidence/email-employee-e2e-rejected.png) |
| **24/12** `22:21 – 22:24` | SNS `LeaveWorkflowAlertTopic` | Tạo Topic `Standard`, gắn 2 Tags, subscription email `Confirmed` lúc `22:24`. | [sns-leaveworkflowalerttopic-details.png](./evidence/sns-leaveworkflowalerttopic-details.png), [sns-leaveworkflowalerttopic-tags.png](./evidence/sns-leaveworkflowalerttopic-tags.png), [sns-leaveworkflowalerttopic-subscription-confirmed.png](./evidence/sns-leaveworkflowalerttopic-subscription-confirmed.png) |
| **24/12** `22:30 – 22:33` | Step Functions (Logging) | Tạo log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` (`1 week`), đặt Logging mức `ERROR`, không tích *Include execution data*. | [cloudwatch-loggroup-vendedlogs-states.png](./evidence/cloudwatch-loggroup-vendedlogs-states.png), [stepfunctions-leaveapprovalworkflow-logging-config.png](./evidence/stepfunctions-leaveapprovalworkflow-logging-config.png) |
| **24/12** `22:36` | CloudWatch Logs (Retention) | 3 log group của Phương Như đặt `1 week`. | [cloudwatch-loggroups-pn-retention-7d.png](./evidence/cloudwatch-loggroups-pn-retention-7d.png) |
| **24/12** `22:47` | CloudWatch Alarm `LeaveWorkflow-SfnExecutionsFailed` | `ExecutionsFailed >= 1` của `LeaveApprovalWorkflow`, `Sum`, `1 minute`, đủ 2 Tags. | [cloudwatch-alarm-sfnexecutionsfailed-config.png](./evidence/cloudwatch-alarm-sfnexecutionsfailed-config.png), [cloudwatch-alarm-sfnexecutionsfailed-tags.png](./evidence/cloudwatch-alarm-sfnexecutionsfailed-tags.png) |
| **24/12** `22:53 – 22:54` | CloudWatch Alarm `LeaveWorkflow-LambdaErrors` | Biểu thức `SUM([m1,m2,m3,m4]) >= 1` trên `Errors` của 4 hàm, đủ 2 Tags. | [cloudwatch-alarm-lambdaerrors-config.png](./evidence/cloudwatch-alarm-lambdaerrors-config.png), [cloudwatch-alarm-lambdaerrors-tags.png](./evidence/cloudwatch-alarm-lambdaerrors-tags.png) |
| **24/12** `23:05 – 23:10` | Kích hoạt thử 2 Alarm | Đổi `MANAGER_TOPIC_ARN` sang `ManagerApprovalTopic-NotExist` (khoảng `23:05`). Đơn `REQ-20261224-L6EX` kết thúc `Failed` ở `SystemErrorFail`, bảng ghi `ERROR`. `LambdaErrors` và `SfnExecutionsFailed` chuyển `In alarm` lúc `23:07`, 2 email cảnh báo đến lúc `23:07`. | [lambda-sendapprovalemail-env-wrong-topic-arn.png](./evidence/lambda-sendapprovalemail-env-wrong-topic-arn.png), [stepfunctions-leaveapprovalworkflow-error-branch.png](./evidence/stepfunctions-leaveapprovalworkflow-error-branch.png), [dynamodb-leaverequests-status-error.png](./evidence/dynamodb-leaverequests-status-error.png), [cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png](./evidence/cloudwatch-alarm-sfnexecutionsfailed-in-alarm.png), [cloudwatch-alarm-lambdaerrors-in-alarm.png](./evidence/cloudwatch-alarm-lambdaerrors-in-alarm.png), [email-alert-sfn.png](./evidence/email-alert-sfn.png), [email-alert-lambda.png](./evidence/email-alert-lambda.png) |
| **24/12** `23:17 – 23:47` | Khôi phục sau thử 2 Alarm | `MANAGER_TOPIC_ARN` về `ManagerApprovalTopic` (`Last modified 5 minutes ago` lúc `23:17:56`). `LambdaErrors` về `OK` lúc `23:21:26`, `SfnExecutionsFailed` về `OK` lúc `23:26:51`. | [lambda-sendapprovalemail-env-restored.png](./evidence/lambda-sendapprovalemail-env-restored.png), [cloudwatch-alarms-all-ok.png](./evidence/cloudwatch-alarms-all-ok.png) |
| **25/12** `00:11` | GitHub (tồn đọng ASL) | Thư mục `week_2/src/step_functions` có commit `33b5183` đổi ARN thật thành placeholder. | [github-asl-placeholder-commit.png](./evidence/github-asl-placeholder-commit.png) |
| **25/12** `01:24` | Step Functions (gửi đơn kiểm tra lại) | `LeaveApprovalWorkflow` được tạo lại lúc `23:43:30` sau khi xóa nhầm. Đơn `REQ-20261224-C8X8` chạy `23:44:15 – 23:49:22`, gửi email thành công, đi nhánh `PrepareOverdue`, `Succeeded`. | [stepfunctions-leaveapprovalworkflow-after-restore.png](./evidence/stepfunctions-leaveapprovalworkflow-after-restore.png) |
| **25/12** `01:30 – 01:33` | Step Functions (sau khi tạo lại) | Logging vẫn mức `ERROR`, `Include execution data = No`, đúng log group cũ. State Machine có lại đủ 2 Tags. | [stepfunctions-leaveapprovalworkflow-logging-after-recreate.png](./evidence/stepfunctions-leaveapprovalworkflow-logging-after-recreate.png), [stepfunctions-leaveapprovalworkflow-tags-after-recreate.png](./evidence/stepfunctions-leaveapprovalworkflow-tags-after-recreate.png) |

---

## 3. Các mốc tiến độ tổng thể trong Tuần 3

| Ngày | Hạng mục công việc | Kết quả ghi nhận |
| :--- | :--- | :--- |
| **22/12/2026** | Xử lý tồn đọng Tuần 2 | Tuyết Như xác nhận 4 subscription trên `590183819064` đều `Confirmed` (`21:22`). |
| **23/12/2026** | Khung thư mục & bảo mật tài khoản Phương Như | Tạo khung `week_3/` (`21:58 – 22:47`). Phương Như đặt Throttling (`21:44`), đối chiếu `LabRole` (`22:06 – 22:10`), bật PITR (`22:13`), rà soát log `SendApprovalEmailFunction` (`22:26`), đẩy commit `33b5183` thay ARN thật bằng placeholder (`22:45`). |
| **24/12/2026 (tối)** | Bảo mật & kiểm thử tích hợp | Tuyết Như xử lý đơn `8FQA` (`21:07 – 21:12`), bật Request Validator và deploy `prod` (`21:20 – 21:31`), ghi nhận mã hóa (`21:32 – 21:34`), chạy TC3-01 đến TC3-04 (`22:01 – 22:20`). Phương Như chạy TC3-05 đến TC3-07 (`21:17 – 22:04`). Kết quả 7/7 ca đạt. |
| **24/12/2026 (khuya)** | Giám sát bằng CloudWatch | Tuyết Như bật access logs, đặt retention, chạy 2 truy vấn Logs Insights, tạo `Api5XX` (`22:24 – 23:12`). Phương Như tạo `LeaveWorkflowAlertTopic`, bật Logging, đặt retention, tạo 2 Alarm (`22:21 – 22:54`), kích hoạt thử 2 Alarm và khôi phục (`23:05 – 23:47`). |
| **25/12/2026 (rạng sáng)** | Kích hoạt `Api5XX`, Dashboard & báo cáo | Tuyết Như chụp Dashboard (`00:05`), kích hoạt thử `Api5XX` và khôi phục (`00:13 – 00:21`). Hai thành viên đẩy ảnh, mã nguồn và tài liệu lên Git (`00:14 – 01:17`). Phương Như chụp bổ sung State Machine sau khi tạo lại (`01:24 – 01:33`). |

---

## 4. Tổng hợp thời lượng thực hiện

Thời lượng phân bổ theo [kế hoạch Tuần 3](./0-plan.md), mốc thực hiện thực tế đối chiếu ở mục 2 và 3.

| Giai đoạn công việc | Huỳnh Trương Tuyết Như (`24110041`) | Nguyễn Hoàng Phương Như (`24110042`) |
| :--- | :---: | :---: |
| 1. Tích hợp & bảo mật | `4 giờ` | `4 giờ` |
| 2. Giám sát bằng Amazon CloudWatch | `3.5 giờ` | `3.5 giờ` |
| 3. Kích hoạt thử Alarm, kiểm thử, báo cáo & minh chứng | `2.5 giờ` | `2.5 giờ` |
| **Tổng thời lượng Tuần 3** *(yêu cầu ≥ 8 giờ/người)* | `10 giờ` | `10 giờ` |

Phần IaC (CloudFormation) trong kế hoạch là phần làm thêm nếu còn thời gian. Nhóm chưa thực hiện phần này.

---

## 5. Ghi chú phối hợp môi trường & Phần có LLM/AI hỗ trợ

* **Phối hợp 2 tài khoản Learner Lab:** Mỗi thành viên cấu hình và chụp minh chứng trên tài khoản của mình theo phần phụ trách. Bảo mật và giám sát phía API Gateway làm trên `590183819064`, phía Step Functions, Lambda, dữ liệu và kênh cảnh báo làm trên `170159391325`.
* **Giới hạn Learner Lab:** `iam:CreateRole` bị từ chối nên không tạo được Role riêng theo nguyên tắc quyền tối thiểu. Cả 4 hàm Lambda và State Machine vẫn dùng `LabRole`. Cách nhóm bù lại ghi ở [tài liệu 1, mục 5](./docs/1-security-and-integration.md#5-quyền-labrole-và-giới-hạn-của-learner-lab-170159391325).
* **State Machine được tạo lại:** `LeaveApprovalWorkflow` trên `170159391325` bị xóa nhầm và được tạo lại lúc 24/12 `23:43:30` với cùng tên, `LabRole`, Logging và Tags. Các execution trước đó không còn trong Console nhưng đã có ảnh chụp từ trước. Chi tiết ở [tài liệu 2, mục 3.2](./docs/2-monitoring-and-alerting.md#32-logging-của-state-machine-pn).
* **Vấn đề còn tồn đọng:**
  - 2 SNS Topic của luồng nghiệp vụ (`ManagerApprovalTopic`, `EmployeeNotificationTopic`) chưa bật mã hóa phía máy chủ ([tài liệu 1, mục 3](./docs/1-security-and-integration.md#3-mã-hóa-dữ-liệu-lưu-trữ-590183819064)).
  - Chưa kiểm thử nhánh `ProcessApprovalCallbackFunction` trả `500` khi lệnh `SendTaskSuccess` gặp lỗi tạm thời của AWS ([tài liệu 1, mục 9](./docs/1-security-and-integration.md#9-vấn-đề-ghi-nhận)).
  - Chưa làm phần IaC ([tài liệu 2, mục 8](./docs/2-monitoring-and-alerting.md#8-tự-động-hóa-bằng-cloudformation)).
* **Phạm vi LLM/AI hỗ trợ:** Nhóm sử dụng Claude Code (Claude Opus 5.5) trong VS Code cho các công việc sau:
  - **Rà soát kế hoạch:** Đối chiếu kế hoạch Tuần 3 với mã nguồn và tài liệu Tuần 2, chỉ ra các bước có thể gây lỗi (như dòng `print` dùng `request_id` trước khi gán) và sửa bố cục tệp kế hoạch.
  - **Soạn thảo tài liệu:** Viết bản nháp và định dạng lại [`README.md`](./README.md), [`worklog-week-3.md`](./worklog-week-3.md), [`docs/1-security-and-integration.md`](./docs/1-security-and-integration.md), [`docs/2-monitoring-and-alerting.md`](./docs/2-monitoring-and-alerting.md), [`src/cloudwatch/alarms.md`](./src/cloudwatch/alarms.md), phần Tuần 3 của [`docs/data-schema.md`](../docs/data-schema.md) và kế hoạch Tuần 4. Sửa placeholder trong tệp ASL và các chỗ liên quan ở tài liệu Tuần 2.
  - **Đối chiếu minh chứng:** Đọc ảnh chụp màn hình để trích xuất mốc giờ, mã đơn, mã HTTP và trạng thái Alarm, kiểm tra liên kết và số lượng ảnh, kiểm tra ảnh không lộ `taskToken` trước khi đẩy lên Git.

  Toàn bộ thao tác trên AWS Console, chạy kiểm thử, kích hoạt Alarm và chụp ảnh minh chứng do hai thành viên trực tiếp thực hiện. Nhóm đọc lại và chỉnh sửa nội dung AI soạn trước khi đưa lên Git.

---

## 6. Kế hoạch triển khai Tuần 4

Tuần 4 tập trung vào:
- Kiểm tra tổng thể đủ 3 kịch bản `Approve`, `Reject`, `Overdue` trên bản cấu hình đã bật bảo mật và giám sát.
- Tối ưu chi phí và dọn dẹp tài nguyên sau khi hoàn tất demo.
- Viết báo cáo cuối và quay video demo (≤ 10 phút).

Kế hoạch chi tiết xem tại [`week_4/0-plan.md`](../week_4/0-plan.md).

---

[Trở về báo cáo Tuần 3](./README.md)
