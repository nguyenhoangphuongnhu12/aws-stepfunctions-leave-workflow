# Tuần 4 - Báo cáo cuối

**Ngày chuẩn bị:** 29/12/2026

**Ngày hoàn thành:** 01/01/2027

Tài liệu tổng kết đề tài theo [kế hoạch tuần 4](../0-plan.md): kiến trúc cuối, luồng xử lý, bảo mật, giám sát và kết quả kiểm thử tổng thể trên 2 tài khoản.

**Tài khoản `590183819064`** (Huỳnh Trương Tuyết Như, viết tắt TN): kiến trúc, bảo mật, giám sát.

**Tài khoản `170159391325`** (Nguyễn Hoàng Phương Như, viết tắt PN): luồng xử lý, Step Functions, kết quả kiểm thử 3 kịch bản và nhánh `ERROR`.

**Môi trường áp dụng:** AWS Academy Learner Lab, vùng `us-east-1`, dùng `LabRole`.

**Ảnh minh chứng:** thư mục [`evidence/`](../evidence/), 78 ảnh (TN 39, PN 39), gồm 58 ảnh trước khi dọn dẹp và 20 ảnh dọn dẹp tài nguyên, sơ đồ kiến trúc [`architecture-final.png`](./architecture-final.png).

**Công cụ:** AWS Console (API Gateway, Lambda, Step Functions, DynamoDB, SNS, CloudWatch), AWS CloudShell và Windows CMD (`curl -i`), hộp thư Gmail, draw.io (sơ đồ kiến trúc).

---

## 1. Kiến trúc cuối (TN)

![Sơ đồ kiến trúc cuối](./architecture-final.png)

Sơ đồ cuối giữ nguyên luồng chính của [sơ đồ Tuần 1](../../week_1/diagrams/architecture-diagram.png) và bổ sung các thành phần bảo mật, giám sát làm trong Tuần 3 và Tuần 4: khối CloudWatch (Logs, Alarms, Dashboard) và Topic cảnh báo `LeaveWorkflowAlertTopic`. Mô tả chi tiết luồng và dữ liệu ở [tài liệu kiến trúc Tuần 1](../../week_1/docs/2-architecture-and-data.md) và [quy ước dữ liệu](../../docs/data-schema.md).

| Thành phần | Tài nguyên | Vai trò trong hệ thống |
| :--- | :--- | :--- |
| Amazon API Gateway | `LeaveApprovalAPI` (REST, stage `prod`) | Nhận đơn qua `POST /leaves` và quyết định của quản lý qua `GET /decision`. Kiểm tra đầu vào bằng Request Validator, giới hạn tốc độ bằng Throttling, ghi access logs |
| AWS Lambda | `SubmitLeaveFunction`, `SendApprovalEmailFunction`, `ProcessApprovalCallbackFunction`, `UpdateLeaveStatusFunction` | Lưu đơn, gửi email duyệt, nhận quyết định và ghi trạng thái cuối |
| AWS Step Functions | `LeaveApprovalWorkflow` (`Standard`) | Điều phối luồng duyệt, chờ quản lý bằng `.waitForTaskToken`, rẽ nhánh `APPROVED`, `REJECTED`, `OVERDUE`, `ERROR` |
| Amazon DynamoDB | `LeaveRequests` (On-demand, khóa `requestId`) | Lưu đơn, `taskToken` tạm thời và trạng thái cuối. Bật PITR 35 ngày |
| Amazon SNS | `ManagerApprovalTopic`, `EmployeeNotificationTopic`, `LeaveWorkflowAlertTopic` | Gửi email duyệt cho quản lý, email kết quả cho nhân viên và email cảnh báo cho nhóm |
| Amazon CloudWatch | 6 log group, 3 Alarm, Dashboard `LeaveWorkflowDashboard` | Ghi log, cảnh báo khi có lỗi và theo dõi số liệu của cả hệ thống |
| AWS IAM | `LabRole` | Role dùng chung cho Lambda, Step Functions và ghi log của API Gateway, do Learner Lab không cho tạo Role mới |

Cả 2 tài khoản `590183819064` và `170159391325` đều triển khai cùng một kiến trúc trên vùng `us-east-1`, gắn 2 Tags `Project = LeaveWorkflow` và `Owner = 24110041_24110042`.

## 2. Luồng xử lý và Step Functions (PN)

State Machine `LeaveApprovalWorkflow` loại `Standard`, chạy bằng `LabRole`. Định nghĩa ở [`leave-approval-workflow.asl.json`](../../week_2/src/step_functions/leave-approval-workflow.asl.json).

### 2.1. Các bước của luồng

| Bước | State | Loại | Việc thực hiện |
| :--- | :--- | :--- | :--- |
| 1 | `WaitBeforeNotify` | Wait | Chờ 5 giây trước khi gửi email duyệt |
| 2 | `SendApprovalEmail` | Task (`lambda:invoke.waitForTaskToken`) | `SendApprovalEmailFunction` lưu `taskToken` vào bảng và gửi email có link Approve, Reject qua `ManagerApprovalTopic`. Execution dừng lại chờ quản lý bấm link, tối đa `timeoutSeconds` giây |
| 3 | `CheckDecision` | Choice | `APPROVED` sang `PrepareApproved`, `REJECTED` sang `PrepareRejected`, giá trị khác sang `MarkErrorStatus` |
| 4 | `PrepareApproved`, `PrepareRejected`, `PrepareOverdue` | Pass | Chuẩn bị trạng thái cuối và ghi chú cho bản ghi |
| 5 | `FinalizeRequest` | Parallel | 2 nhánh chạy song song: `UpdateDatabaseTask` (`UpdateLeaveStatusFunction` ghi trạng thái cuối, xóa `taskToken`) và `NotifyEmployeeTask` (gửi email kết quả qua `EmployeeNotificationTopic`) |
| 6 | `WorkflowSucceeded` | Succeed | Kết thúc thành công |
| Lỗi | `MarkErrorStatus` rồi `SystemErrorFail` | Task, Fail | Ghi `status` `ERROR` vào bảng rồi dừng execution ở trạng thái `Failed` |

Khi quản lý bấm link, `ProcessApprovalCallbackFunction` cập nhật bản ghi có điều kiện rồi gọi `SendTaskSuccess` để execution chạy tiếp. Bản ghi chỉ được cập nhật khi đơn còn `PENDING` và `taskToken` khớp, nên lượt bấm thứ hai nhận `409`.

### 2.2. Xử lý lỗi và hết hạn

| Tình huống | Cách xử lý trong ASL |
| :--- | :--- |
| Lỗi tạm thời của Lambda (`Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException`, `Lambda.TooManyRequestsException`) | `Retry` ở `SendApprovalEmail` và `FinalizeRequest`. `FinalizeRequest` thử lại cả `States.TaskFailed` |
| Quản lý không phản hồi trước khi hết `timeoutSeconds` | `Catch` `States.Timeout` chuyển sang `PrepareOverdue`, đơn thành `OVERDUE` và execution vẫn `Succeeded` |
| Lỗi còn lại ở `SendApprovalEmail` hoặc `FinalizeRequest` | `Catch` `States.ALL` chuyển sang `MarkErrorStatus`, đơn thành `ERROR` |
| Lỗi ngay ở `MarkErrorStatus` | `Catch` `States.ALL` chuyển thẳng sang `SystemErrorFail` |

### 2.3. Đường đi thực tế trong lần kiểm thử cuối

| Đơn | Kết quả | Đường đi | Thời gian chạy, state transition | Minh chứng |
| :--- | :--- | :--- | :--- | :--- |
| `REQ-20261231-C446` (TN) | `APPROVED` | `CheckDecision` sang `PrepareApproved` rồi `FinalizeRequest` | `00:00:54.280`, 10 | [stepfunctions-leaveapprovalworkflow-final-approved.png](../evidence/stepfunctions-leaveapprovalworkflow-final-approved.png) |
| `REQ-20261231-C59K` (PN) | `REJECTED` | `CheckDecision` sang `PrepareRejected` rồi `FinalizeRequest` | `00:01:43.461`, 10 | [stepfunctions-leaveapprovalworkflow-final-rejected.png](../evidence/stepfunctions-leaveapprovalworkflow-final-rejected.png) |
| `REQ-20261231-NLR8` (TN) | `OVERDUE` | `SendApprovalEmail` hết hạn chờ, sang `PrepareOverdue` rồi `FinalizeRequest` | `00:01:06.596`, 9 | [stepfunctions-leaveapprovalworkflow-final-overdue.png](../evidence/stepfunctions-leaveapprovalworkflow-final-overdue.png) |
| `REQ-20261231-5PKM` (PN) | `ERROR` | `SendApprovalEmail` lỗi, sang `MarkErrorStatus` rồi `SystemErrorFail` | `00:00:07.851`, 6 | [stepfunctions-leaveapprovalworkflow-final-error.png](../evidence/stepfunctions-leaveapprovalworkflow-final-error.png) |

Execution `REQ-20261231-CFXV` của ca bấm cùng lúc có 30 event trong Event view, từ `ExecutionStarted` lúc `22:29:57.922` đến `ExecutionSucceeded` lúc `22:32:37.220` ([stepfunctions-execution-events-count-pn.png](../evidence/stepfunctions-execution-events-count-pn.png)). Hai nhánh `UpdateDatabaseTask` và `NotifyEmployeeTask` bắt đầu cùng lúc `22:32:35.786`, cho thấy `FinalizeRequest` chạy song song đúng thiết kế.

## 3. Bảo mật (TN)

Các biện pháp bảo mật được cấu hình trong Tuần 3 và đồng bộ lên cả 2 tài khoản ở giai đoạn 0 của Tuần 4. Cách cấu hình chi tiết ở [tài liệu bảo mật Tuần 3](../../week_3/docs/1-security-and-integration.md).

| Biện pháp | Cấu hình | Tài khoản TN | Tài khoản PN | Chi tiết Tuần 3 |
| :--- | :--- | :--- | :--- | :--- |
| Request Validator | `POST /leaves` dùng *Validate body* với `LeaveRequestModel`. `GET /decision` bắt buộc 3 tham số `requestId`, `decision`, `taskToken` | [apigateway-leaves-400-final.png](../evidence/apigateway-leaves-400-final.png) (body thiếu `reason` bị trả `400`) | [apigateway-leaveapprovalapi-validator-post-leaves-pn.png](../evidence/apigateway-leaveapprovalapi-validator-post-leaves-pn.png), [apigateway-leaveapprovalapi-validator-get-decision-pn.png](../evidence/apigateway-leaveapprovalapi-validator-get-decision-pn.png) | [Mục 1](../../week_3/docs/1-security-and-integration.md#1-request-validator-cho-2-tuyến-api-590183819064) |
| Throttling | Stage `prod`, Rate `10`, Burst `20` | [apigateway-leaveapprovalapi-prod-throttling-tn.png](../evidence/apigateway-leaveapprovalapi-prod-throttling-tn.png) | [apigateway-leaveapprovalapi-prod-throttling.png](../../week_3/evidence/apigateway-leaveapprovalapi-prod-throttling.png) | [Mục 2](../../week_3/docs/1-security-and-integration.md#2-throttling-stage-prod-170159391325) |
| Chặn trùng mã đơn và duyệt trùng | `SubmitLeaveFunction` trả `409` khi `requestId` đã có. Cập nhật trạng thái có điều kiện `PENDING` và đúng `taskToken` | [apigateway-leaves-409-final.png](../evidence/apigateway-leaves-409-final.png) | [apigateway-decision-concurrent-final.png](../evidence/apigateway-decision-concurrent-final.png) (bấm cùng lúc, 1 lượt `200`, 1 lượt `409`) | [Mục 5](../../week_3/docs/1-security-and-integration.md#5-quyền-labrole-và-giới-hạn-của-learner-lab-170159391325) |
| Mã hóa dữ liệu lưu trữ | Bảng `LeaveRequests` mã hóa mặc định bằng `AWS-owned key`. 2 Topic `ManagerApprovalTopic` và `EmployeeNotificationTopic` đang để Encryption `Disabled` | | | [Mục 3](../../week_3/docs/1-security-and-integration.md#3-mã-hóa-dữ-liệu-lưu-trữ-590183819064), [dynamodb-leaverequests-encryption.png](../../week_3/evidence/dynamodb-leaverequests-encryption.png) |
| Point-in-time recovery | Bảng `LeaveRequests` bật PITR, lưu 35 ngày | [dynamodb-leaverequests-pitr-tn.png](../evidence/dynamodb-leaverequests-pitr-tn.png) | [dynamodb-leaverequests-pitr-enabled.png](../../week_3/evidence/dynamodb-leaverequests-pitr-enabled.png) | [Mục 4](../../week_3/docs/1-security-and-integration.md#4-point-in-time-recovery-cho-bảng-leaverequests-170159391325) |
| Không ghi `taskToken` ra log | State Machine ghi log mức `ERROR`, không ghi dữ liệu execution. Hàm `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction` chỉ ghi mã trạng thái HTTP và `requestId`, ví dụ `status=201 requestId=...` | [stepfunctions-leaveapprovalworkflow-logging-tn.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-tn.png) | [lambda-submitleavefunction-week3-code-pn.png](../evidence/lambda-submitleavefunction-week3-code-pn.png), [lambda-processapprovalcallback-week3-code-pn.png](../evidence/lambda-processapprovalcallback-week3-code-pn.png) | [Mục 6](../../week_3/docs/1-security-and-integration.md#6-rà-soát-log-của-4-hàm-lambda) |
| Quyền `LabRole` | Learner Lab không cho tạo Role mới, nên cả hệ thống dùng chung `LabRole`. Nhóm bù lại bằng 6 biện pháp ở các dòng trên và đề xuất policy quyền tối thiểu cho môi trường thật | | | [Mục 5](../../week_3/docs/1-security-and-integration.md#5-quyền-labrole-và-giới-hạn-của-learner-lab-170159391325), [iam-createrole-access-denied.png](../../week_3/evidence/iam-createrole-access-denied.png) |

Ngoài cấu hình trên AWS, các ảnh có `taskToken` (email duyệt và trang phản hồi `/decision`) đều được che phần token trước khi đẩy lên Git, ví dụ [email-manager-final-approved.png](../evidence/email-manager-final-approved.png) và [apigateway-decision-200-final-approved.png](../evidence/apigateway-decision-200-final-approved.png).

**Điểm chưa đạt:** 2 Topic SNS chưa bật mã hóa và hệ thống chưa đạt nguyên tắc quyền tối thiểu vì phải dùng `LabRole`. Hướng xử lý trong môi trường thật là bật server-side encryption với khóa `aws/sns` và tạo Role riêng cho từng hàm theo policy ở [mục 5 tài liệu Tuần 3](../../week_3/docs/1-security-and-integration.md#5-quyền-labrole-và-giới-hạn-của-learner-lab-170159391325).

## 4. Giám sát và cảnh báo (TN)

Phần giám sát được dựng trong Tuần 3 và kiểm tra lại sau các lượt kiểm thử của Tuần 4. Cách cấu hình và kết quả kích hoạt thử từng Alarm ở [tài liệu giám sát Tuần 3](../../week_3/docs/2-monitoring-and-alerting.md).

### 4.1. Ghi log

| Thành phần | Cấu hình | Minh chứng |
| :--- | :--- | :--- |
| Access logs của API | Stage `prod` ghi về `/aws/apigateway/LeaveApprovalAPI-prod` theo định dạng ở [`access-log-format.json`](../../week_3/src/api_gateway/access-log-format.json). Không bật execution logging | [apigateway-prod-access-logs-pn.png](../evidence/apigateway-prod-access-logs-pn.png), [cloudwatch-apigateway-access-logs-events-pn.png](../evidence/cloudwatch-apigateway-access-logs-events-pn.png) |
| Log của State Machine | `/aws/vendedlogs/states/LeaveApprovalWorkflow`, mức `ERROR`, gắn 2 Tags | [stepfunctions-leaveapprovalworkflow-logging-tn.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-tn.png), [cloudwatch-loggroup-vendedlogs-states-tags-tn.png](../evidence/cloudwatch-loggroup-vendedlogs-states-tags-tn.png) |
| Log của 4 hàm Lambda | `/aws/lambda/<tên hàm>` | [cloudwatch-loggroups-retention-tn.png](../evidence/cloudwatch-loggroups-retention-tn.png), [cloudwatch-loggroups-retention-pn.png](../evidence/cloudwatch-loggroups-retention-pn.png) |
| Giữ log 7 ngày | Cả 6 log group của nhóm để Retention `1 week`. Log của Learner Lab giữ nguyên | [cloudwatch-loggroups-retention-tn.png](../evidence/cloudwatch-loggroups-retention-tn.png), [cloudwatch-loggroups-retention-pn.png](../evidence/cloudwatch-loggroups-retention-pn.png) |
| Truy vấn Logs Insights | 2 truy vấn ở [`logs-insights-queries.md`](../../week_3/src/cloudwatch/logs-insights-queries.md) | [Mục 4 Tuần 3](../../week_3/docs/2-monitoring-and-alerting.md#4-truy-vấn-cloudwatch-logs-insights-tn) |

### 4.2. Ba Alarm và kênh cảnh báo

Cả 3 Alarm gửi email về `LeaveWorkflowAlertTopic` khi chuyển sang `In alarm`. Thông số của từng Alarm ghi ở [`alarms.md`](../../week_3/src/cloudwatch/alarms.md).

| Alarm | Metric và điều kiện | Minh chứng |
| :--- | :--- | :--- |
| `LeaveWorkflow-Api5XX` | `5XXError` của `LeaveApprovalAPI` stage `prod`, `Sum`, 1 phút, `>= 1` | [cloudwatch-alarm-api5xx-config.png](../../week_3/evidence/cloudwatch-alarm-api5xx-config.png), [cloudwatch-alarm-api5xx-pn.png](../evidence/cloudwatch-alarm-api5xx-pn.png), [cloudwatch-alarm-api5xx-tags-pn.png](../evidence/cloudwatch-alarm-api5xx-tags-pn.png) |
| `LeaveWorkflow-SfnExecutionsFailed` | `ExecutionsFailed` của `LeaveApprovalWorkflow`, `Sum`, 1 phút, `>= 1` | [cloudwatch-alarm-sfnexecutionsfailed-tn.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-tn.png), [cloudwatch-alarm-sfnexecutionsfailed-tags-tn.png](../evidence/cloudwatch-alarm-sfnexecutionsfailed-tags-tn.png) |
| `LeaveWorkflow-LambdaErrors` | Biểu thức `SUM([m1,m2,m3,m4])` gộp `Errors` của 4 hàm, 1 phút, `>= 1` | [cloudwatch-alarm-lambdaerrors-tn.png](../evidence/cloudwatch-alarm-lambdaerrors-tn.png), [cloudwatch-alarm-lambdaerrors-tags-tn.png](../evidence/cloudwatch-alarm-lambdaerrors-tags-tn.png) |
| Kênh cảnh báo | `LeaveWorkflowAlertTopic`, subscription email `Confirmed`, gắn 2 Tags | [sns-leaveworkflowalerttopic-subscription-tn.png](../evidence/sns-leaveworkflowalerttopic-subscription-tn.png), [sns-leaveworkflowalerttopic-tags-tn.png](../evidence/sns-leaveworkflowalerttopic-tags-tn.png) |

### 4.3. Dashboard và kết quả sau kiểm thử

Dashboard `LeaveWorkflowDashboard` có 5 widget: Step Functions, Lambda Errors, Lambda Duration, API Gateway và trạng thái 3 Alarm. Cấu hình ở [`leave-workflow-dashboard.json`](../../week_3/src/cloudwatch/leave-workflow-dashboard.json).

Sau các lượt kiểm thử trên tài khoản `590183819064` ngày 31/12/2026 (gửi đơn `201`, `400`, `409`, đơn `REQ-20261231-C446` `APPROVED` và đơn `REQ-20261231-NLR8` `OVERDUE`), Dashboard ở khoảng `1d` có số liệu mới ở cả 4 biểu đồ, ảnh chụp lúc 14:27. Biểu đồ Lambda Errors chỉ có điểm ở mức 0, và 3 ô Alarm đều xanh. Danh sách Alarm chụp lúc 14:28 cho thấy cả 3 Alarm vẫn ở `OK`.

| Kết quả | Tài khoản TN | Tài khoản PN |
| :--- | :--- | :--- |
| Dashboard có số liệu | [cloudwatch-dashboard-leaveworkflowdashboard-final.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard-final.png) | [cloudwatch-dashboard-leaveworkflowdashboard-pn.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard-pn.png) |
| 3 Alarm `OK` | [cloudwatch-alarms-final-ok-tn.png](../evidence/cloudwatch-alarms-final-ok-tn.png) | [cloudwatch-alarms-final-ok-pn.png](../evidence/cloudwatch-alarms-final-ok-pn.png) |

Ở đơn `OVERDUE`, bước `SendApprovalEmail` có trạng thái *Caught error* trên Graph view vì hết hạn chờ được bắt lại để chuyển sang `PrepareOverdue`. Execution vẫn `Succeeded` nên Alarm `SfnExecutionsFailed` không báo, đúng với thiết kế ([stepfunctions-leaveapprovalworkflow-final-overdue.png](../evidence/stepfunctions-leaveapprovalworkflow-final-overdue.png)).

## 5. Kết quả kiểm thử tổng thể (PN)

Kiểm thử lại ngày 31/12/2026 trên cả 2 tài khoản sau khi đồng bộ cấu hình Tuần 3. Mốc giờ đọc từ ảnh minh chứng, chi tiết từng bước ở [nhật ký Tuần 4](../worklog-week-4.md).

| Mã | Ca kiểm thử | Tài khoản | Kết quả mong đợi | Kết quả thực tế | Đánh giá | Minh chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| TC4-01 | `POST /leaves` đơn hợp lệ | `590183819064` | `201`, đơn `PENDING` | `201` lúc `13:54:36`, đơn `REQ-20261231-DDAV` `PENDING` | Đạt | [apigateway-leaves-201-final.png](../evidence/apigateway-leaves-201-final.png) |
| TC4-02 | `POST /leaves` thiếu `reason` | `590183819064` | `400` từ Request Validator | `400` `"Invalid request body"` lúc `13:55:22` | Đạt | [apigateway-leaves-400-final.png](../evidence/apigateway-leaves-400-final.png) |
| TC4-03 | `POST /leaves` trùng `requestId` | `590183819064` | `409` | `409` `"Ma don requestId da ton tai"` lúc `13:56:11` | Đạt | [apigateway-leaves-409-final.png](../evidence/apigateway-leaves-409-final.png) |
| TC4-04 | E2E `APPROVED` | `590183819064` | Execution `Succeeded`, đơn `APPROVED`, nhân viên nhận email kết quả | Đơn `REQ-20261231-C446` `APPROVED`, execution `Succeeded` lúc `13:58:30` | Đạt | [stepfunctions-leaveapprovalworkflow-final-approved.png](../evidence/stepfunctions-leaveapprovalworkflow-final-approved.png), [dynamodb-leaverequests-final-approved.png](../evidence/dynamodb-leaverequests-final-approved.png), [email-employee-final-approved.png](../evidence/email-employee-final-approved.png) |
| TC4-05 | E2E `REJECTED` | `170159391325` | Execution `Succeeded`, đơn `REJECTED`, nhân viên nhận email kết quả | Bấm Reject trả `200` lúc `22:02`, đơn `REQ-20261231-C59K` `REJECTED`, `taskToken` rỗng, email kết quả đến lúc `22:02` | Đạt | [email-manager-final-rejected.png](../evidence/email-manager-final-rejected.png), [apigateway-decision-200-final-rejected.png](../evidence/apigateway-decision-200-final-rejected.png), [stepfunctions-leaveapprovalworkflow-final-rejected.png](../evidence/stepfunctions-leaveapprovalworkflow-final-rejected.png), [dynamodb-leaverequests-final-rejected.png](../evidence/dynamodb-leaverequests-final-rejected.png), [email-employee-final-rejected.png](../evidence/email-employee-final-rejected.png) |
| TC4-06 | E2E `OVERDUE` (`TIMEOUT_SECONDS = 60`) | `590183819064` | Hết hạn chờ, đơn `OVERDUE`, execution vẫn `Succeeded` | Đơn `REQ-20261231-NLR8` `OVERDUE`, execution `Succeeded` lúc `14:17:42` | Đạt | [stepfunctions-leaveapprovalworkflow-final-overdue.png](../evidence/stepfunctions-leaveapprovalworkflow-final-overdue.png), [dynamodb-leaverequests-final-overdue.png](../evidence/dynamodb-leaverequests-final-overdue.png), [email-employee-final-overdue.png](../evidence/email-employee-final-overdue.png) |
| TC4-07 | Nhánh `ERROR` (đổi `MANAGER_TOPIC_ARN` thành Topic không tồn tại) | `170159391325` | Execution `Failed`, đơn `ERROR`, Alarm về `OK` sau khi khôi phục | Đơn `REQ-20261231-5PKM` `ERROR`, execution `Failed` lúc `22:12:50`. Khôi phục ARN lúc `22:14:27`. `SfnExecutionsFailed` và `LambdaErrors` cập nhật trạng thái lúc `22:19` và đang `OK` lúc `22:28` | Đạt | [lambda-sendapprovalemail-env-wrong-arn-final.png](../evidence/lambda-sendapprovalemail-env-wrong-arn-final.png), [stepfunctions-leaveapprovalworkflow-final-error.png](../evidence/stepfunctions-leaveapprovalworkflow-final-error.png), [dynamodb-leaverequests-final-error.png](../evidence/dynamodb-leaverequests-final-error.png), [lambda-sendapprovalemail-env-restored-final.png](../evidence/lambda-sendapprovalemail-env-restored-final.png), [cloudwatch-alarms-final-ok-pn.png](../evidence/cloudwatch-alarms-final-ok-pn.png) |
| TC4-08 | Bấm Approve và Reject gần như cùng lúc | `170159391325` | 1 lượt `200`, 1 lượt `409`, bảng chỉ có 1 kết quả | Lúc `22:32:35`, lượt `APPROVED` nhận `200`, lượt `REJECTED` nhận `409`. Đơn `REQ-20261231-CFXV` chỉ có `APPROVED` | Đạt | [apigateway-decision-concurrent-final.png](../evidence/apigateway-decision-concurrent-final.png), [dynamodb-leaverequests-concurrent-final.png](../evidence/dynamodb-leaverequests-concurrent-final.png) |

**Tổng kết:** 8/8 ca đạt. Ở TC4-07, bước `SendApprovalEmail` không thử lại vì lỗi Topic không tồn tại không nằm trong danh sách `Retry`, nên luồng chuyển thẳng sang `MarkErrorStatus` và `taskToken` không còn trong bản ghi. Các ảnh có `taskToken` đều đã che phần token trước khi đẩy lên Git.

## 6. Hạn chế và hướng phát triển

Các hạn chế dưới đây được ghi nhận qua 4 tuần triển khai trên Learner Lab.

| Hạn chế | Ảnh hưởng | Hướng phát triển |
| :--- | :--- | :--- |
| Mọi hàm Lambda và State Machine dùng chung `LabRole` | Chưa đạt nguyên tắc quyền tối thiểu, một hàm bị lỗi có thể truy cập tài nguyên ngoài phạm vi cần dùng | Tạo IAM Role riêng cho từng hàm theo policy đã đề xuất ở [mục 5 tài liệu bảo mật Tuần 3](../../week_3/docs/1-security-and-integration.md#5-quyền-labrole-và-giới-hạn-của-learner-lab-170159391325) |
| 2 Topic `ManagerApprovalTopic` và `EmployeeNotificationTopic` chưa bật mã hóa | Nội dung email (tên nhân viên, lý do nghỉ, link duyệt) lưu trong SNS không được mã hóa bằng khóa KMS | Bật server-side encryption với khóa `aws/sns` |
| Email gửi tới mọi địa chỉ đã đăng ký Topic, không theo `employeeEmail` và `managerEmail` trong đơn | Khi có nhiều nhân viên và quản lý, mỗi người sẽ nhận email của cả đơn không liên quan | Gắn message attribute và filter policy cho từng subscription, hoặc gửi email qua Amazon SES theo địa chỉ trong đơn |
| API chưa xác thực người gọi, link duyệt chỉ dựa vào `taskToken` | Ai có link trong email đều bấm duyệt được, ai biết Invoke URL đều gửi đơn được | Thêm Amazon Cognito hoặc Lambda authorizer cho `POST /leaves`, yêu cầu quản lý đăng nhập trước khi duyệt |
| Chưa kiểm thử nhánh `500` khi `SendTaskSuccess` gặp lỗi tạm thời | Chưa có bằng chứng nhánh này trả đúng mã lỗi | Viết unit test giả lập lỗi bằng thư viện mock cho `boto3` |
| Tài nguyên tạo bằng tay trên Console, chưa có IaC | Mỗi tài khoản phải làm lại từng bước, dễ lệch cấu hình giữa 2 tài khoản như ở giai đoạn đồng bộ của Tuần 4 | Viết template AWS SAM hoặc CloudFormation cho toàn bộ hệ thống |
| Chưa có giao diện cho nhân viên | Nhân viên phải gửi đơn bằng `curl` | Làm trang web tĩnh gọi `POST /leaves` |

---

[Chi phí và dọn dẹp tài nguyên](./2-cost-and-cleanup.md) · [Trở về báo cáo Tuần 4](../README.md)
