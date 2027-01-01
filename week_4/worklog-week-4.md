# Phân công và nhật ký công việc - Tuần 4

**Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

**Thành viên nhóm:**
- Huỳnh Trương Tuyết Như - MSSV: `24110041`
- Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Thời gian thực hiện:** 26/12/2026 - 1/1/2027 (Múi giờ Việt Nam `UTC+07:00`).  
**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (US East, N. Virginia), 2 tài khoản `590183819064` (Tuyết Như) và `170159391325` (Phương Như).  
**Thẻ quản lý (Tags):** `Project = LeaveWorkflow` | `Owner = 24110041_24110042`.

---

## 1. Phân công nhiệm vụ Tuần 4

| Nhóm công việc | Người phụ trách | Nội dung thực hiện & xác nhận | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Đồng bộ cấu hình Tuần 3** | Huỳnh Trương Tuyết Như (`24110041`) | Trên `590183819064`: kiểm tra Throttling `Rate 10`, `Burst 20` và access logs của stage `prod`, bật PITR cho bảng `LeaveRequests`, kiểm tra Logging mức `ERROR` của State Machine, gắn Tags cho log group `/aws/vendedlogs/states/LeaveApprovalWorkflow`, đặt retention `1 week`, kiểm tra `LeaveWorkflowAlertTopic` (subscription `Confirmed`, Tags) và 2 Alarm `SfnExecutionsFailed`, `LambdaErrors` (cấu hình, Tags) | 11 ảnh từ [apigateway-leaveapprovalapi-prod-throttling-tn.png](./evidence/apigateway-leaveapprovalapi-prod-throttling-tn.png) đến [cloudwatch-alarm-lambdaerrors-tags-tn.png](./evidence/cloudwatch-alarm-lambdaerrors-tags-tn.png) |
| **Đồng bộ cấu hình Tuần 3** | Nguyễn Hoàng Phương Như (`24110042`) | Trên `170159391325`: tạo Model `LeaveRequestModel`, bật Request Validator cho `POST /leaves` và `GET /decision`, deploy mã Lambda Tuần 3 cho `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction`, deploy lại stage `prod`, đặt log role `LabRole`, bật access logs, đặt retention `1 week`, kiểm tra Alarm `Api5XX` và Dashboard `LeaveWorkflowDashboard` | 14 ảnh từ [apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png) đến [cloudwatch-dashboard-leaveworkflowdashboard-pn.png](./evidence/cloudwatch-dashboard-leaveworkflowdashboard-pn.png) |
| **Kiểm tra tổng thể** | Huỳnh Trương Tuyết Như (`24110041`) | Trên `590183819064`: gửi đơn `201`, `400`, `409` (đơn `REQ-20261231-DDAV`), chạy E2E `APPROVED` (đơn `REQ-20261231-C446`), đặt `TIMEOUT_SECONDS = 60` để chạy E2E `OVERDUE` (đơn `REQ-20261231-NLR8`) rồi trả về `300`, kiểm tra Dashboard có số liệu và 3 Alarm `OK` | 15 ảnh từ [apigateway-leaves-201-final.png](./evidence/apigateway-leaves-201-final.png) đến [cloudwatch-alarms-final-ok-tn.png](./evidence/cloudwatch-alarms-final-ok-tn.png) |
| **Kiểm tra tổng thể** | Nguyễn Hoàng Phương Như (`24110042`) | Trên `170159391325`: chạy E2E `REJECTED` (đơn `REQ-20261231-C59K`), giả lập nhánh `ERROR` bằng ARN Topic sai (đơn `REQ-20261231-5PKM`) rồi khôi phục, bấm Approve và Reject cùng lúc (đơn `REQ-20261231-CFXV`: 1 lượt `200`, 1 lượt `409`), kiểm tra 3 Alarm về `OK` | 11 ảnh từ [email-manager-final-rejected.png](./evidence/email-manager-final-rejected.png) đến [apigateway-decision-concurrent-final.png](./evidence/apigateway-decision-concurrent-final.png) |
| **Chi phí, báo cáo, video demo** | Huỳnh Trương Tuyết Như (`24110041`) | Ghi chi phí trước khi dọn của `590183819064`, đọc metric số yêu cầu API Gateway và số lượt gọi Lambda, lập bảng chi phí theo dịch vụ (mục 2) và đề xuất tối ưu API, giám sát (mục 3.1) trong [tài liệu chi phí](./docs/2-cost-and-cleanup.md), viết mục 1, 3, 4 của [báo cáo cuối](./docs/1-final-report.md), vẽ sơ đồ kiến trúc cuối. Quay phần video demo trên `590183819064`: giới thiệu kiến trúc, gửi đơn `201`, `400`, `409`, Dashboard, Alarm, access log và chi phí | [learnerlab-budget-before-cleanup-tn.png](./evidence/learnerlab-budget-before-cleanup-tn.png), [cloudwatch-metrics-apigateway-count-tn.png](./evidence/cloudwatch-metrics-apigateway-count-tn.png), [cloudwatch-metrics-lambda-invocations-tn.png](./evidence/cloudwatch-metrics-lambda-invocations-tn.png), [architecture-final.png](./docs/architecture-final.png) |
| **Chi phí, báo cáo, video demo** | Nguyễn Hoàng Phương Như (`24110042`) | Ghi chi phí trước khi dọn của `170159391325`, lấy số liệu Lambda (`REPORT`) và Step Functions (số event, state transition) cho bảng chi phí, viết mục 2 và 5 của [báo cáo cuối](./docs/1-final-report.md), mục 3.2 và 4 của [tài liệu chi phí](./docs/2-cost-and-cleanup.md). Quay phần video demo trên `170159391325`: 3 kịch bản `APPROVED` (đơn `REQ-20261231-T8VG`), `REJECTED` và bấm lại link ra `409` (đơn `REQ-20261231-E2EP`), `OVERDUE` với `TIMEOUT_SECONDS = 60` (đơn `REQ-20261231-5RPP`) | [learnerlab-budget-before-cleanup-pn.png](./evidence/learnerlab-budget-before-cleanup-pn.png), [cloudwatch-lambda-report-max-memory-pn.png](./evidence/cloudwatch-lambda-report-max-memory-pn.png), [stepfunctions-execution-events-count-pn.png](./evidence/stepfunctions-execution-events-count-pn.png) |
| **Dọn dẹp tài nguyên và nộp bài** | Huỳnh Trương Tuyết Như (`24110041`) | Xóa tài nguyên trên `590183819064` theo thứ tự ở mục 2 của kế hoạch: API, State Machine, 4 hàm Lambda, bảng `LeaveRequests`, 3 SNS Topic và subscription, 3 Alarm, Dashboard, 6 log group. Chụp chi phí sau khi dọn | 10 ảnh, từ [apigateway-apis-after-cleanup-tn.png](./evidence/apigateway-apis-after-cleanup-tn.png) đến [learnerlab-budget-after-cleanup-tn.png](./evidence/learnerlab-budget-after-cleanup-tn.png), mục 5.1 và 6 của [tài liệu chi phí](./docs/2-cost-and-cleanup.md) |
| **Dọn dẹp tài nguyên và nộp bài** | Nguyễn Hoàng Phương Như (`24110042`) | Xóa tài nguyên trên `170159391325` theo thứ tự ở mục 2 của kế hoạch: API, State Machine, 4 hàm Lambda, bảng `LeaveRequests`, 3 SNS Topic và subscription, 3 Alarm, Dashboard, 6 log group. Chụp chi phí sau khi dọn. Đưa link video demo vào README | 10 ảnh, từ [apigateway-apis-after-cleanup-pn.png](./evidence/apigateway-apis-after-cleanup-pn.png) đến [learnerlab-budget-after-cleanup-pn.png](./evidence/learnerlab-budget-after-cleanup-pn.png), mục 5.2 và 6 của [tài liệu chi phí](./docs/2-cost-and-cleanup.md) |

## 2. Nhật ký chi tiết triển khai trên AWS (đối chiếu từ ảnh minh chứng)

Mốc giờ trong bảng đọc từ đồng hồ hệ thống trên từng ảnh.

### 2.1. Huỳnh Trương Tuyết Như - Account `590183819064` (39 ảnh)

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **31/12** `13:22` | API Gateway (Stage `prod`) | Throttling `Rate 10`, `Burst 20`, bản deploy `0ztxeo` (24/12 `21:30`) đang `Active`. Access logging `Active`, đích là `/aws/apigateway/LeaveApprovalAPI-prod`, định dạng JSON 7 trường. | [apigateway-leaveapprovalapi-prod-throttling-tn.png](./evidence/apigateway-leaveapprovalapi-prod-throttling-tn.png) |
| **31/12** `13:25` | DynamoDB `LeaveRequests` (Backups) | Bật *Point-in-time recovery*, thời gian lưu `35` ngày, mốc khôi phục sớm nhất và mới nhất `13:25:53`. | [dynamodb-leaverequests-pitr-tn.png](./evidence/dynamodb-leaverequests-pitr-tn.png) |
| **31/12** `13:31` | Step Functions (Logging) | State Machine `LeaveApprovalWorkflow` ghi log mức `ERROR`, *Include execution data* `No`, log group `/aws/vendedlogs/states/LeaveApprovalWorkflow`, dùng `LabRole`. | [stepfunctions-leaveapprovalworkflow-logging-tn.png](./evidence/stepfunctions-leaveapprovalworkflow-logging-tn.png) |
| **31/12** `13:34` | CloudWatch Logs (Tags) | Log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` cập nhật 2 Tags `Project = LeaveWorkflow`, `Owner = 24110041_24110042`. | [cloudwatch-loggroup-vendedlogs-states-tags-tn.png](./evidence/cloudwatch-loggroup-vendedlogs-states-tags-tn.png) |
| **31/12** `13:41` | CloudWatch Logs (Retention) | Đặt `1 week` cho log group của `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction` và `/aws/vendedlogs/states/LeaveApprovalWorkflow`. 6 log group của dự án đều đang `1 week`, các log group mặc định của Learner Lab giữ `Never expire`. | [cloudwatch-loggroups-retention-tn.png](./evidence/cloudwatch-loggroups-retention-tn.png) |
| **31/12** `13:44` | SNS `LeaveWorkflowAlertTopic` | Topic `Standard`, chủ sở hữu `590183819064`, có 1 subscription email trạng thái `Confirmed`. | [sns-leaveworkflowalerttopic-subscription-tn.png](./evidence/sns-leaveworkflowalerttopic-subscription-tn.png) |
| **31/12** `13:45` | SNS `LeaveWorkflowAlertTopic` (Tags) | Topic có đủ 2 Tags `Owner = 24110041_24110042`, `Project = LeaveWorkflow`. | [sns-leaveworkflowalerttopic-tags-tn.png](./evidence/sns-leaveworkflowalerttopic-tags-tn.png) |
| **31/12** `13:47` | CloudWatch Alarm `LeaveWorkflow-SfnExecutionsFailed` | Metric `ExecutionsFailed` của State Machine `LeaveApprovalWorkflow`, `Sum`, Period 1 phút, ngưỡng `>= 1` trong 1/1 datapoint, missing data tính là good, *Actions enabled*, đang `OK`. | [cloudwatch-alarm-sfnexecutionsfailed-tn.png](./evidence/cloudwatch-alarm-sfnexecutionsfailed-tn.png) |
| **31/12** `13:48` | CloudWatch Alarm `LeaveWorkflow-SfnExecutionsFailed` (Tags) | Alarm có đủ 2 Tags `Owner = 24110041_24110042`, `Project = LeaveWorkflow`. | [cloudwatch-alarm-sfnexecutionsfailed-tags-tn.png](./evidence/cloudwatch-alarm-sfnexecutionsfailed-tags-tn.png) |
| **31/12** `13:50` | CloudWatch Alarm `LeaveWorkflow-LambdaErrors` | Biểu thức `SUM([m1,m2,m3,m4])` trên metric `Errors` của 4 hàm Lambda, Period 1 phút, ngưỡng `>= 1` trong 1/1 datapoint, missing data tính là good, đang `OK`. | [cloudwatch-alarm-lambdaerrors-tn.png](./evidence/cloudwatch-alarm-lambdaerrors-tn.png) |
| **31/12** `13:50` | CloudWatch Alarm `LeaveWorkflow-LambdaErrors` (Tags) | Alarm có đủ 2 Tags `Owner = 24110041_24110042`, `Project = LeaveWorkflow`. | [cloudwatch-alarm-lambdaerrors-tags-tn.png](./evidence/cloudwatch-alarm-lambdaerrors-tags-tn.png) |
| **31/12** `13:54` | API `POST /leaves` | Gửi đơn hợp lệ lúc `13:54:36`, trả `201`, đơn `REQ-20261231-DDAV` `PENDING`. | [apigateway-leaves-201-final.png](./evidence/apigateway-leaves-201-final.png) |
| **31/12** `13:55` | API `POST /leaves` | Gửi body đã xóa `reason` lúc `13:55:22`, Request Validator trả `400` `"Invalid request body"`. | [apigateway-leaves-400-final.png](./evidence/apigateway-leaves-400-final.png) |
| **31/12** `13:56` | API `POST /leaves` | Gửi lại body có `requestId` `REQ-20261231-DDAV` lúc `13:56:11`, trả `409` `"Ma don requestId da ton tai"`. | [apigateway-leaves-409-final.png](./evidence/apigateway-leaves-409-final.png) |
| **31/12** `13:58` | Email duyệt (`ManagerApprovalTopic`) | Email `[Leave Approval] Yeu cau duyet don nghi phep - REQ-20261231-C446` đến lúc `13:57`, nhân viên `Huynh Truong Tuyet Nhu`, `ANNUAL` từ `2027-01-05` đến `2027-01-06`, lý do `Kiem thu Tuan 4`. Phần `taskToken` trong 2 link đã che. | [email-manager-final-approved.png](./evidence/email-manager-final-approved.png) |
| **31/12** `13:58` | API `GET /decision` | Bấm Approve, trả `200` `"Da ghi nhan quyet dinh phe duyet"`, `decision` `APPROVED`, `updatedAt` `2026-12-31T06:58:28Z`. Phần `taskToken` trên thanh địa chỉ đã che. | [apigateway-decision-200-final-approved.png](./evidence/apigateway-decision-200-final-approved.png) |
| **31/12** `14:05` | Step Functions (E2E `APPROVED`) | Execution `REQ-20261231-C446` `Succeeded`, chạy từ `13:57:36.352` đến `13:58:30.632` (`00:00:54.280`), 10 state transition. | [stepfunctions-leaveapprovalworkflow-final-approved.png](./evidence/stepfunctions-leaveapprovalworkflow-final-approved.png) |
| **31/12** `14:10` | DynamoDB `LeaveRequests` | Query lúc `14:09:31` theo `REQ-20261231-C446`: `status` `APPROVED`, `taskToken` rỗng. | [dynamodb-leaverequests-final-approved.png](./evidence/dynamodb-leaverequests-final-approved.png) |
| **31/12** `14:13` | Email kết quả (`EmployeeNotificationTopic`) | Email `[Leave Result] Ket qua don nghi phep REQ-20261231-C446: APPROVED` đến lúc `13:58`, thời gian cập nhật `2026-12-31T06:58:28Z`. | [email-employee-final-approved.png](./evidence/email-employee-final-approved.png) |
| **31/12** `14:14` | Lambda `SubmitLeaveFunction` | Đổi `TIMEOUT_SECONDS` thành `60` để chạy kịch bản `OVERDUE`, *Last updated* `14:14:53`. | [lambda-submitleavefunction-env-timeout-60-tn.png](./evidence/lambda-submitleavefunction-env-timeout-60-tn.png) |
| **31/12** `14:21` | Step Functions (E2E `OVERDUE`) | Execution `REQ-20261231-NLR8` `Succeeded`, chạy từ `14:16:35.525` đến `14:17:42.121` (`00:01:06.596`), 9 state transition. `SendApprovalEmail` bắt lỗi hết hạn chờ rồi chuyển sang `PrepareOverdue`. | [stepfunctions-leaveapprovalworkflow-final-overdue.png](./evidence/stepfunctions-leaveapprovalworkflow-final-overdue.png) |
| **31/12** `14:23` | DynamoDB `LeaveRequests` | Query lúc `14:22:47` theo `REQ-20261231-NLR8`: `status` `OVERDUE`, `taskToken` rỗng. | [dynamodb-leaverequests-final-overdue.png](./evidence/dynamodb-leaverequests-final-overdue.png) |
| **31/12** `14:23` | Email kết quả (`EmployeeNotificationTopic`) | Email `[Leave Result] Ket qua don nghi phep REQ-20261231-NLR8: OVERDUE` đến lúc `14:17`, ghi chú `Don nghi phep qua han phe duyet theo quy dinh`. | [email-employee-final-overdue.png](./evidence/email-employee-final-overdue.png) |
| **31/12** `14:25` | Lambda `SubmitLeaveFunction` | Trả `TIMEOUT_SECONDS` về `300`, *Last updated* `14:24:58`. | [lambda-submitleavefunction-env-timeout-300-tn.png](./evidence/lambda-submitleavefunction-env-timeout-300-tn.png) |
| **31/12** `14:27` | CloudWatch Dashboard | `LeaveWorkflowDashboard` ở khoảng `1d` có số liệu mới ở 4 biểu đồ, 3 ô Alarm đều `OK`. | [cloudwatch-dashboard-leaveworkflowdashboard-final.png](./evidence/cloudwatch-dashboard-leaveworkflowdashboard-final.png) |
| **31/12** `14:28` | CloudWatch Alarms | Cả 3 Alarm `Api5XX`, `LambdaErrors`, `SfnExecutionsFailed` đang `OK`, *Actions enabled*. | [cloudwatch-alarms-final-ok-tn.png](./evidence/cloudwatch-alarms-final-ok-tn.png) |
| **31/12** `14:30` | Learner Lab | Chi phí đã dùng trước khi dọn dẹp `$0.7` trên `$50`. | [learnerlab-budget-before-cleanup-tn.png](./evidence/learnerlab-budget-before-cleanup-tn.png) |
| **31/12** `14:41` | CloudWatch Metrics (API Gateway) | Metric `Count` của `LeaveApprovalAPI`, `Sum`, từ 12/12 00:00 đến 31/12 07:00 UTC: `26` yêu cầu. | [cloudwatch-metrics-apigateway-count-tn.png](./evidence/cloudwatch-metrics-apigateway-count-tn.png) |
| **31/12** `14:47` | CloudWatch Metrics (Lambda) | Metric `Invocations` cùng khoảng thời gian: `SubmitLeaveFunction` 20, `ProcessApprovalCallbackFunction` 8, `SendApprovalEmailFunction` 14, `UpdateLeaveStatusFunction` 14. | [cloudwatch-metrics-lambda-invocations-tn.png](./evidence/cloudwatch-metrics-lambda-invocations-tn.png) |
| **01/01/2027** `11:45` | API Gateway | Xóa `LeaveApprovalAPI`, thông báo *Successfully deleted API `LeaveApprovalAPI`*, danh sách APIs `(0/0)`. | [apigateway-apis-after-cleanup-tn.png](./evidence/apigateway-apis-after-cleanup-tn.png) |
| **01/01/2027** `11:54` | Step Functions | Danh sách State machines `(0)`, không còn `LeaveApprovalWorkflow`. | [stepfunctions-statemachines-after-cleanup-tn.png](./evidence/stepfunctions-statemachines-after-cleanup-tn.png) |
| **01/01/2027** `11:55` | Lambda | Thông báo *Successfully deleted 4 functions*. Còn 5 hàm mặc định của Learner Lab: `ModLabRole`, `RedshiftOverwatch`, `RoleCreationFunction`, `MainMonitoringFunction`, `RedshiftEventSubscription`. | [lambda-functions-after-cleanup-tn.png](./evidence/lambda-functions-after-cleanup-tn.png) |
| **01/01/2027** `11:57` | DynamoDB | Danh sách Tables `(0)`, không còn bảng `LeaveRequests`. | [dynamodb-tables-after-cleanup-tn.png](./evidence/dynamodb-tables-after-cleanup-tn.png) |
| **01/01/2027** `11:58` | SNS Topics | Thông báo xóa `ManagerApprovalTopic` thành công. Danh sách Topics còn 1 Topic mặc định `RedshiftSNS`. | [sns-topics-after-cleanup-tn.png](./evidence/sns-topics-after-cleanup-tn.png) |
| **01/01/2027** `12:00` | SNS Subscriptions | Thông báo xóa subscription thành công. Còn 1 subscription `LAMBDA` của Topic `RedshiftSNS` (mặc định của Learner Lab). | [sns-subscriptions-after-cleanup-tn.png](./evidence/sns-subscriptions-after-cleanup-tn.png) |
| **01/01/2027** `12:02` | CloudWatch Alarms | Thông báo *Alarms were successfully deleted*, danh sách Alarms `(0)`. | [cloudwatch-alarms-after-cleanup-tn.png](./evidence/cloudwatch-alarms-after-cleanup-tn.png) |
| **01/01/2027** `12:03` | CloudWatch Dashboards | Custom Dashboards `(0)`, không còn `LeaveWorkflowDashboard`. | [cloudwatch-dashboards-after-cleanup-tn.png](./evidence/cloudwatch-dashboards-after-cleanup-tn.png) |
| **01/01/2027** `12:05` | CloudWatch Logs | Đã xóa 6 log group (thông báo liệt kê `/aws/apigateway/LeaveApprovalAPI-prod`, log của `ProcessApprovalCallbackFunction`, `SendApprovalEmailFunction`, `SubmitLeaveFunction` và *+2 more*). Còn 4 log group: `/aws/apigateway/welcome` và log của 3 hàm Redshift, RoleCreation. | [cloudwatch-loggroups-after-cleanup-tn.png](./evidence/cloudwatch-loggroups-after-cleanup-tn.png) |
| **01/01/2027** `12:10` | Learner Lab | Chi phí đã dùng sau khi dọn dẹp `$0.8` trên `$50`. | [learnerlab-budget-after-cleanup-tn.png](./evidence/learnerlab-budget-after-cleanup-tn.png) |

### 2.2. Nguyễn Hoàng Phương Như - Account `170159391325` (39 ảnh)

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **30/12** `23:34` | API Gateway (Model) | Tạo `LeaveRequestModel` (`application/json`), API có 3 Model `Empty`, `Error`, `LeaveRequestModel`. | [apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png) |
| **30/12** `23:42` | Lambda `SubmitLeaveFunction` | Deploy mã Tuần 3: `request_id = "-"` ở đầu `lambda_handler`, có lệnh `print(f"status=... requestId=...")` trước các lệnh `return`. | [lambda-submitleavefunction-week3-code-pn.png](./evidence/lambda-submitleavefunction-week3-code-pn.png) |
| **30/12** `23:46` | API `POST /leaves` | Request validator `Validate body`, request body `application/json` gắn `LeaveRequestModel`. | [apigateway-leaveapprovalapi-validator-post-leaves-pn.png](./evidence/apigateway-leaveapprovalapi-validator-post-leaves-pn.png) |
| **30/12** `23:48` | API `GET /decision` | Request validator `Validate query string parameters and headers`, 3 query string `decision`, `requestId`, `taskToken` đều `Required = True`. | [apigateway-leaveapprovalapi-validator-get-decision-pn.png](./evidence/apigateway-leaveapprovalapi-validator-get-decision-pn.png) |
| **30/12** `23:53` | API Gateway (Stage `prod`) | Deploy `rsowyw` lúc `23:49` và `tlc520` lúc `23:50`, bản `tlc520` đang `Active`. Stage vẫn giữ `Rate 10`, `Burst 20`. | [apigateway-leaveapprovalapi-deploy-prod-pn.png](./evidence/apigateway-leaveapprovalapi-deploy-prod-pn.png) |
| **30/12** `23:57` | Lambda `ProcessApprovalCallbackFunction` | Deploy mã Tuần 3: `request_id = "-"` ở đầu `lambda_handler`, có lệnh `print` cho nhánh `500` và `400`. | [lambda-processapprovalcallback-week3-code-pn.png](./evidence/lambda-processapprovalcallback-week3-code-pn.png) |
| **31/12** `00:00` | API Gateway (Settings) | CloudWatch log role ARN cập nhật thành `arn:aws:iam::170159391325:role/LabRole`. | [apigateway-settings-cloudwatch-log-role-pn.png](./evidence/apigateway-settings-cloudwatch-log-role-pn.png) |
| **31/12** `00:02` | CloudWatch Logs | Tạo log group `/aws/apigateway/LeaveApprovalAPI-prod`, gắn 2 Tags `Project = LeaveWorkflow`, `Owner = 24110041_24110042`. | [cloudwatch-loggroup-apigateway-prod-tags-pn.png](./evidence/cloudwatch-loggroup-apigateway-prod-tags-pn.png) |
| **31/12** `00:06` | API Gateway (Stage `prod`) | Access logging `Active`, đích là log group `/aws/apigateway/LeaveApprovalAPI-prod`, định dạng JSON 7 trường theo `week_3/src/api_gateway/access-log-format.json`. | [apigateway-prod-access-logs-pn.png](./evidence/apigateway-prod-access-logs-pn.png) |
| **31/12** `00:12` | CloudWatch Logs (Retention) | Đặt `1 week` cho `/aws/apigateway/LeaveApprovalAPI-prod`, `/aws/lambda/ProcessApprovalCallbackFunction`, `/aws/lambda/SubmitLeaveFunction`. Các log group của dự án đều đang `1 week`. | [cloudwatch-loggroups-retention-pn.png](./evidence/cloudwatch-loggroups-retention-pn.png) |
| **31/12** `00:26` | CloudWatch Logs (Access log) | Lượt `POST /leaves` lúc `00:24:11` ghi 1 dòng access log `"status":"201"`, `responseLatency` `1420` ms. | [cloudwatch-apigateway-access-logs-events-pn.png](./evidence/cloudwatch-apigateway-access-logs-events-pn.png) |
| **31/12** `00:30` | CloudWatch Alarm `LeaveWorkflow-Api5XX` | Metric `5XXError` của `LeaveApprovalAPI`, `Sum`, Period 1 phút, ngưỡng `>= 1` trong 1/1 datapoint, missing data tính là good, đang `OK`. | [cloudwatch-alarm-api5xx-pn.png](./evidence/cloudwatch-alarm-api5xx-pn.png) |
| **31/12** `00:30` | CloudWatch Alarm `LeaveWorkflow-Api5XX` (Tags) | Alarm có đủ 2 Tags `Owner = 24110041_24110042`, `Project = LeaveWorkflow`. | [cloudwatch-alarm-api5xx-tags-pn.png](./evidence/cloudwatch-alarm-api5xx-tags-pn.png) |
| **31/12** `00:34` | CloudWatch Dashboard | `LeaveWorkflowDashboard` đủ 5 widget (4 biểu đồ Step Functions, Lambda Errors, Lambda Duration, API Gateway và 1 widget trạng thái 3 Alarm), cả 3 Alarm đang `OK`. | [cloudwatch-dashboard-leaveworkflowdashboard-pn.png](./evidence/cloudwatch-dashboard-leaveworkflowdashboard-pn.png) |
| **31/12** `22:01` | Email duyệt (`ManagerApprovalTopic`) | Email `[Leave Approval] Yeu cau duyet don nghi phep - REQ-20261231-C59K` đến lúc `22:00`, nhân viên `Huynh Truong Tuyet Nhu`, `ANNUAL` từ `2027-01-05` đến `2027-01-06`. Link Approve, Reject và link hủy đăng ký đã che. | [email-manager-final-rejected.png](./evidence/email-manager-final-rejected.png) |
| **31/12** `22:02` | API `GET /decision` | Bấm Reject, trả `200` `"Da ghi nhan quyet dinh phe duyet"`, `decision` `REJECTED`, `updatedAt` `2026-12-31T15:02:00Z`. Phần `taskToken` trên thanh địa chỉ đã che. | [apigateway-decision-200-final-rejected.png](./evidence/apigateway-decision-200-final-rejected.png) |
| **31/12** `22:06` | Step Functions (E2E `REJECTED`) | Execution `REQ-20261231-C59K` `Succeeded`, `Standard`, chạy từ `22:00:19.384` đến `22:02:02.845` (`00:01:43.461`), 10 state transition, đi qua `PrepareRejected` rồi `FinalizeRequest`. | [stepfunctions-leaveapprovalworkflow-final-rejected.png](./evidence/stepfunctions-leaveapprovalworkflow-final-rejected.png) |
| **31/12** `22:08` | DynamoDB `LeaveRequests` | Scan lúc `22:07:22` có 14 bản ghi. Đơn `C59K` có `status` `REJECTED`, `taskToken` rỗng, `updatedAt` `2026-12-31T15:02:00Z`. | [dynamodb-leaverequests-final-rejected.png](./evidence/dynamodb-leaverequests-final-rejected.png) |
| **31/12** `22:12` | Lambda `SendApprovalEmailFunction` | Giả lập lỗi: đổi `MANAGER_TOPIC_ARN` thành `...:ManagerApprovalTopic-NotExist`, *Last updated* `10:12:15 PM`. | [lambda-sendapprovalemail-env-wrong-arn-final.png](./evidence/lambda-sendapprovalemail-env-wrong-arn-final.png) |
| **31/12** `22:13` | Step Functions (nhánh `ERROR`) | Execution `REQ-20261231-5PKM` `Failed` sau `7.851` giây (`22:12:42.723` đến `22:12:50.574`), 6 state transition. `SendApprovalEmail` bắt lỗi, chuyển sang `MarkErrorStatus` rồi dừng ở `SystemErrorFail` với lỗi `SystemExecutionError`. | [stepfunctions-leaveapprovalworkflow-final-error.png](./evidence/stepfunctions-leaveapprovalworkflow-final-error.png) |
| **31/12** `22:13` | DynamoDB `LeaveRequests` | Scan lúc `22:13:41` có 15 bản ghi. Đơn `5PKM` có `status` `ERROR`, `taskToken` rỗng, `updatedAt` `2026-12-31T15:12:49.116Z`. | [dynamodb-leaverequests-final-error.png](./evidence/dynamodb-leaverequests-final-error.png) |
| **31/12** `22:14` | Lambda `SendApprovalEmailFunction` | Khôi phục `MANAGER_TOPIC_ARN` về `arn:aws:sns:us-east-1:170159391325:ManagerApprovalTopic`, *Last updated* `10:14:27 PM`. | [lambda-sendapprovalemail-env-restored-final.png](./evidence/lambda-sendapprovalemail-env-restored-final.png) |
| **31/12** `22:28` | CloudWatch Alarms | Cả 3 Alarm `OK`. `SfnExecutionsFailed` và `LambdaErrors` có *Last state update* lúc `22:19:58` và `22:19:43`, tức đã đổi trạng thái sau lượt giả lập lỗi rồi về lại `OK`. `Api5XX` giữ `OK` từ `2026-12-24`. | [cloudwatch-alarms-final-ok-pn.png](./evidence/cloudwatch-alarms-final-ok-pn.png) |
| **31/12** `22:33` | DynamoDB `LeaveRequests` | Scan lúc `22:33:13` có 16 bản ghi. Đơn `REQ-20261231-CFXV` chỉ có 1 kết quả `APPROVED`, `taskToken` rỗng, `updatedAt` `2026-12-31T15:32:35Z`. | [dynamodb-leaverequests-concurrent-final.png](./evidence/dynamodb-leaverequests-concurrent-final.png) |
| **31/12** `22:36` | Email kết quả (`EmployeeNotificationTopic`) | Email `[Leave Result] Ket qua don nghi phep REQ-20261231-C59K: REJECTED` đến lúc `22:02`, ghi chú quản lý đã từ chối qua email. Ảnh chụp trên hộp thư của Tuyết Như. | [email-employee-final-rejected.png](./evidence/email-employee-final-rejected.png) |
| **31/12** `22:40` | Learner Lab | Chi phí đã dùng trước khi dọn dẹp `$0.1` trên `$50`. | [learnerlab-budget-before-cleanup-pn.png](./evidence/learnerlab-budget-before-cleanup-pn.png) |
| **31/12** `22:42` | CloudWatch Logs (`SendApprovalEmailFunction`) | Dòng `REPORT` lúc `22:30:04`: `Duration` `575.06` ms, `Billed Duration` `1046` ms, `Memory Size` `128` MB, `Max Memory Used` `94` MB, `Init Duration` `470.67` ms. | [cloudwatch-lambda-report-max-memory-pn.png](./evidence/cloudwatch-lambda-report-max-memory-pn.png) |
| **31/12** `22:44` | Step Functions (Event view) | Execution `CFXV` có 30 event, từ `22:29:57.922` đến `22:32:37.220`, đi qua `PrepareApproved` rồi `FinalizeRequest` và kết thúc `ExecutionSucceeded`. | [stepfunctions-execution-events-count-pn.png](./evidence/stepfunctions-execution-events-count-pn.png) |
| **31/12** `23:17` | API `GET /decision` (bấm cùng lúc) | Chạy 2 lệnh `start /b curl` trong CMD lúc `22:32:35` cho đơn `CFXV`: lượt `REJECTED` nhận `409` `"Don nghi phep da duoc xu ly, sai taskToken hoac da qua han"`, lượt `APPROVED` nhận `200`. Ảnh chụp lại sau khi che `taskToken`. | [apigateway-decision-concurrent-final.png](./evidence/apigateway-decision-concurrent-final.png) |
| **01/01/2027** `11:34` | API Gateway | Xóa `LeaveApprovalAPI`, thông báo *Successfully deleted API `LeaveApprovalAPI`*, danh sách APIs `(0/0)`. | [apigateway-apis-after-cleanup-pn.png](./evidence/apigateway-apis-after-cleanup-pn.png) |
| **01/01/2027** `11:35` | Step Functions | Danh sách State machines `(0)`, không còn `LeaveApprovalWorkflow`. | [stepfunctions-statemachines-after-cleanup-pn.png](./evidence/stepfunctions-statemachines-after-cleanup-pn.png) |
| **01/01/2027** `11:36` | Lambda | Thông báo *Successfully deleted 4 functions*. Còn 5 hàm mặc định của Learner Lab: `MainMonitoringFunction`, `RoleCreationFunction`, `ModLabRole`, `RedshiftOverwatch`, `RedshiftEventSubscription`. | [lambda-functions-after-cleanup-pn.png](./evidence/lambda-functions-after-cleanup-pn.png) |
| **01/01/2027** `11:37` | DynamoDB | Thông báo yêu cầu xóa bảng `LeaveRequests` đã gửi thành công, danh sách Tables `(0)`. | [dynamodb-tables-after-cleanup-pn.png](./evidence/dynamodb-tables-after-cleanup-pn.png) |
| **01/01/2027** `11:39` | SNS Topics | Thông báo xóa `ManagerApprovalTopic` thành công. Danh sách Topics còn 1 Topic mặc định `RedshiftSNS`. | [sns-topics-after-cleanup-pn.png](./evidence/sns-topics-after-cleanup-pn.png) |
| **01/01/2027** `11:39` | SNS Subscriptions | Thông báo xóa subscription thành công. Còn 1 subscription `LAMBDA` của Topic `RedshiftSNS` (mặc định của Learner Lab). | [sns-subscriptions-after-cleanup-pn.png](./evidence/sns-subscriptions-after-cleanup-pn.png) |
| **01/01/2027** `11:40` | CloudWatch Alarms | Thông báo *Alarms were successfully deleted*, danh sách Alarms `(0)`. | [cloudwatch-alarms-after-cleanup-pn.png](./evidence/cloudwatch-alarms-after-cleanup-pn.png) |
| **01/01/2027** `11:40` | CloudWatch Dashboards | Custom Dashboards `(0)`, không còn `LeaveWorkflowDashboard`. | [cloudwatch-dashboards-after-cleanup-pn.png](./evidence/cloudwatch-dashboards-after-cleanup-pn.png) |
| **01/01/2027** `11:41` | CloudWatch Logs | Đã xóa 6 log group: `/aws/apigateway/LeaveApprovalAPI-prod`, log của 4 hàm và `/aws/vendedlogs/states/LeaveApprovalWorkflow`. Còn 4 log group: `/aws/apigateway/welcome` và log của 3 hàm Redshift, RoleCreation. | [cloudwatch-loggroups-after-cleanup-pn.png](./evidence/cloudwatch-loggroups-after-cleanup-pn.png) |
| **01/01/2027** `11:46` | Learner Lab | Chi phí đã dùng sau khi dọn dẹp `$0.1` trên `$50`, bằng với lúc trước khi dọn. | [learnerlab-budget-after-cleanup-pn.png](./evidence/learnerlab-budget-after-cleanup-pn.png) |

## 3. Các mốc tiến độ tổng thể trong Tuần 4

| Ngày | Hạng mục công việc | Kết quả ghi nhận |
| :--- | :--- | :--- |
| **30/12/2026 (khuya) - 31/12/2026 (rạng sáng)** | Đồng bộ cấu hình Tuần 3 trên tài khoản Phương Như | Phương Như bật Request Validator, deploy mã Lambda Tuần 3 và deploy `prod` (`23:34 – 23:57`), bật access logs và đặt retention (`00:00 – 00:12`), xác nhận access log ghi được (`00:26`), kiểm tra Alarm `Api5XX` và Dashboard (`00:30 – 00:34`). |
| **31/12/2026 (chiều)** | Đồng bộ cấu hình Tuần 3 và kiểm tra tổng thể trên tài khoản Tuyết Như | Tuyết Như kiểm tra Throttling, bật PITR, kiểm tra Logging, Tags và retention (`13:22 – 13:41`), kiểm tra `LeaveWorkflowAlertTopic` và 2 Alarm (`13:44 – 13:50`), gửi đơn `201`, `400`, `409` (`13:54 – 13:56`), E2E `APPROVED` (`13:57 – 14:13`), E2E `OVERDUE` (`14:14 – 14:25`), Dashboard và 3 Alarm `OK` (`14:27 – 14:28`), ghi chi phí và đọc metric cho bảng chi phí (`14:30 – 14:47`). |
| **31/12/2026 (tối)** | Kiểm tra tổng thể trên tài khoản Phương Như | E2E `REJECTED` (`22:00 – 22:08`), nhánh `ERROR` và khôi phục cấu hình (`22:12 – 22:14`), 3 Alarm về `OK` (`22:28`), bấm Approve và Reject cùng lúc (`22:32 – 22:33`), ghi chi phí trước khi dọn và số liệu Lambda, Step Functions (`22:40 – 22:44`). |
| **01/01/2027 (rạng sáng)** | Quay và ghép video demo | Video dài `9:43` gồm 7 phần: kiến trúc, gửi đơn `201`/`400`/`409` (Tuyết Như), `APPROVED`, `REJECTED`, `OVERDUE` (Phương Như), giám sát và chi phí (Tuyết Như). |
| **01/01/2027 (trưa)** | Dọn dẹp tài nguyên trên tài khoản Phương Như | Phương Như xóa API, State Machine, 4 hàm Lambda, bảng `LeaveRequests`, 3 Topic, 3 Alarm, Dashboard và 6 log group (`11:34 – 11:41`). Chi phí sau khi dọn `$0.1` trên `$50` (`11:46`). |
| **01/01/2027 (trưa)** | Dọn dẹp tài nguyên trên tài khoản Tuyết Như | Tuyết Như xóa API, State Machine, 4 hàm Lambda, bảng `LeaveRequests`, 3 Topic, 3 Alarm, Dashboard và 6 log group (`11:45 – 12:05`). Chi phí sau khi dọn `$0.8` trên `$50` (`12:10`). |
| **01/01/2027** | Hoàn tất báo cáo và nộp bài | Cập nhật kết quả dọn dẹp, chi phí cuối và tổng số ảnh vào README, nhật ký và 2 tài liệu Tuần 4. Cả nhóm có 78 ảnh minh chứng. |

## 4. Tổng hợp thời lượng thực hiện

Thời lượng phân bổ theo [kế hoạch Tuần 4](./0-plan.md), mốc thực hiện thực tế đối chiếu ở mục 2 và 3.

| Giai đoạn công việc | Huỳnh Trương Tuyết Như (`24110041`) | Nguyễn Hoàng Phương Như (`24110042`) |
| :--- | :---: | :---: |
| 0. Đồng bộ cấu hình Tuần 3 trên cả hai tài khoản | `1 giờ` | `1 giờ` |
| 1. Kiểm tra tổng thể | `2.5 giờ` | `2.5 giờ` |
| 2. Chi phí, báo cáo cuối & video demo | `4 giờ` | `4 giờ` |
| 3. Dọn dẹp tài nguyên & nộp bài | `2.5 giờ` | `2.5 giờ` |
| **Tổng thời lượng Tuần 4** *(yêu cầu ≥ 8 giờ/người)* | `10 giờ` | `10 giờ` |

---

## 5. Ghi chú phối hợp môi trường & Phần có LLM/AI hỗ trợ

* **Phối hợp 2 tài khoản Learner Lab:** Mỗi thành viên đồng bộ cấu hình, kiểm thử, chụp minh chứng và dọn dẹp trên tài khoản của mình theo phần phụ trách. Video demo và báo cáo cuối hoàn tất trước khi dọn dẹp vì 2 tài khoản sẽ hết hạn sau kỳ học.
* **Vấn đề còn tồn đọng:**
  - 2 SNS Topic của luồng nghiệp vụ (`ManagerApprovalTopic`, `EmployeeNotificationTopic`) vẫn chưa bật mã hóa phía máy chủ ([báo cáo cuối, mục 3](./docs/1-final-report.md#3-bảo-mật-tn)).
  - Các hàm Lambda và State Machine dùng chung `LabRole` nên chưa đạt nguyên tắc quyền tối thiểu.
  - Chưa kiểm thử nhánh `ProcessApprovalCallbackFunction` trả `500` khi lệnh `SendTaskSuccess` gặp lỗi tạm thời của AWS.
* **Phạm vi LLM/AI hỗ trợ:** Nhóm sử dụng Claude Code (Claude Opus 5.5) trong VS Code cho các công việc sau:
  - **Rà soát kế hoạch:** Đối chiếu kế hoạch Tuần 4 với yêu cầu của GVHD và cấu hình Tuần 3, gợi ý thứ tự các bước, danh sách ảnh minh chứng cần chụp và góp ý kịch bản video demo.
  - **Soạn thảo tài liệu:** Viết bản nháp và định dạng lại [`README.md`](./README.md), [`worklog-week-4.md`](./worklog-week-4.md), một số mục của [`docs/1-final-report.md`](./docs/1-final-report.md) và [`docs/2-cost-and-cleanup.md`](./docs/2-cost-and-cleanup.md).
  - **Đối chiếu minh chứng:** Đọc ảnh chụp màn hình để trích xuất mốc giờ, mã đơn, mã HTTP, trạng thái Alarm và số liệu chi phí, kiểm tra liên kết và số lượng ảnh, kiểm tra ảnh không lộ `taskToken` trước khi đẩy lên Git.
  - **Hỗ trợ video demo:** Rà soát video so với kế hoạch và hỗ trợ che `taskToken` trong video trước khi tải lên.

  Toàn bộ thao tác trên AWS Console, chạy kiểm thử, quay video, dọn dẹp tài nguyên và chụp ảnh minh chứng do hai thành viên trực tiếp thực hiện. Nhóm đọc lại và chỉnh sửa nội dung AI soạn trước khi đưa lên Git.

---

## 6. Video demo

Video demo dài `9:43` (dưới giới hạn 10 phút). Phần `taskToken` trong 3 email duyệt, link hủy đăng ký và thanh địa chỉ trình duyệt đã được làm mờ trước khi tải lên. Video trình bày theo thứ tự:

| Thời điểm | Nội dung | Người quay |
| :--- | :--- | :--- |
| `0:00 - 1:36` | Sơ đồ kiến trúc cuối | Tuyết Như |
| `1:40 - 2:45` | Gửi đơn bằng `curl`: `201`, `400` (thiếu `reason`), `409` (trùng `requestId`) | Tuyết Như |
| `2:50 - 4:35` | Kịch bản `APPROVED`: email duyệt, bấm Approve, Graph view, bản ghi DynamoDB, email kết quả | Phương Như |
| `4:40 - 6:00` | Kịch bản `REJECTED`: bấm Reject, bấm lại link nhận `409`, Graph view, bản ghi DynamoDB, email kết quả | Phương Như |
| `6:00 - 7:07` | Kịch bản `OVERDUE`: `TIMEOUT_SECONDS = 60`, gửi đơn, cắt đoạn chờ, Graph view đi nhánh `PrepareOverdue`, email `OVERDUE` | Phương Như |
| `7:10 - 8:53` | Dashboard `LeaveWorkflowDashboard`, Alarm gửi về `LeaveWorkflowAlertTopic`, access log của `POST /leaves` | Tuyết Như |
| `8:54 - 9:43` | Chi phí trước khi dọn dẹp | Tuyết Như |

Link video demo: [https://youtu.be/K26nf0jfUkI](https://youtu.be/K26nf0jfUkI)

---

[Trở về báo cáo Tuần 4](./README.md)
