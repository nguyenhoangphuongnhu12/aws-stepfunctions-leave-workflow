# Tuần 4 - Chi phí, tối ưu và dọn dẹp tài nguyên

**Ngày chuẩn bị:** 28/12/2026

**Ngày hoàn thành:** 01/01/2027

Tài liệu ghi lại chi phí đã dùng của 2 tài khoản, đề xuất tối ưu, so sánh `Standard` và `Express` và kết quả dọn dẹp tài nguyên theo [kế hoạch tuần 4](../0-plan.md).

**Tài khoản `590183819064`** (Huỳnh Trương Tuyết Như, viết tắt TN): bảng chi phí theo dịch vụ, tối ưu API và giám sát, dọn dẹp tài nguyên.

**Tài khoản `170159391325`** (Nguyễn Hoàng Phương Như, viết tắt PN): tối ưu Lambda, DynamoDB, Step Functions, so sánh `Standard` và `Express`, dọn dẹp tài nguyên.

**Môi trường áp dụng:** AWS Academy Learner Lab, vùng `us-east-1`, dùng `LabRole`.

**Ảnh minh chứng:** [learnerlab-budget-before-cleanup-tn.png](../evidence/learnerlab-budget-before-cleanup-tn.png), [learnerlab-budget-before-cleanup-pn.png](../evidence/learnerlab-budget-before-cleanup-pn.png), [cloudwatch-metrics-apigateway-count-tn.png](../evidence/cloudwatch-metrics-apigateway-count-tn.png), [cloudwatch-metrics-lambda-invocations-tn.png](../evidence/cloudwatch-metrics-lambda-invocations-tn.png), [cloudwatch-lambda-report-max-memory-pn.png](../evidence/cloudwatch-lambda-report-max-memory-pn.png), [stepfunctions-execution-events-count-pn.png](../evidence/stepfunctions-execution-events-count-pn.png), 20 ảnh dọn dẹp tài nguyên của 2 tài khoản ở mục 5 và 6.

**Công cụ:** trang Learner Lab (mục *Used*), CloudWatch *Metrics* và *Log Management*, Step Functions Console (*Event view*), trang giá AWS vùng `us-east-1`.

---

## 1. Chi phí trước khi dọn dẹp

| Tài khoản | Chi phí đã dùng | Thời điểm ghi | Minh chứng |
| :--- | :--- | :--- | :--- |
| `590183819064` | `$0.7` trên `$50` | 31/12/2026 14:30 | [learnerlab-budget-before-cleanup-tn.png](../evidence/learnerlab-budget-before-cleanup-tn.png) |
| `170159391325` | `$0.1` trên `$50` | 31/12/2026 22:40 | [learnerlab-budget-before-cleanup-pn.png](../evidence/learnerlab-budget-before-cleanup-pn.png) |

Số tiền trên trang Learner Lab là tổng chi phí của cả tài khoản, không tách riêng theo dịch vụ.

## 2. Bảng chi phí theo dịch vụ (TN)

Số lượt dùng đọc trên tài khoản `590183819064` bằng CloudWatch *Metrics*, Statistic `Sum`, chế độ *Time range value*, khoảng thời gian từ 12/12/2026 00:00 tới 31/12/2026 07:00 UTC (14:00 giờ Việt Nam). Đơn giá tra ngày 31/12/2026 trên trang giá AWS cho vùng `us-east-1`. Thành tiền = Số lượng x Đơn giá, chưa trừ mức miễn phí.

| Dịch vụ | Đơn vị tính | Số lượt dùng | Đơn giá `us-east-1` | Ước tính chi phí | Nguồn số liệu |
| :--- | :--- | :--- | :--- | :--- | :--- |
| API Gateway (REST) | Số yêu cầu | 26 yêu cầu | `$3.50` / 1 triệu yêu cầu | `$0.000091` | [cloudwatch-metrics-apigateway-count-tn.png](../evidence/cloudwatch-metrics-apigateway-count-tn.png) |
| Lambda (số lượt gọi) | Số lượt gọi | 56 lượt (`SubmitLeave` 20, `ProcessApprovalCallback` 8, `SendApprovalEmail` 14, `UpdateLeaveStatus` 14) | `$0.20` / 1 triệu lượt | `$0.0000112` | [cloudwatch-metrics-lambda-invocations-tn.png](../evidence/cloudwatch-metrics-lambda-invocations-tn.png) |
| Lambda (thời gian chạy) | GB-giây | Khoảng 7,32 GB-giây, ước tính trên: 56 lượt x 0,125 GB x 1,046 giây (`Billed Duration` của 1 lượt khởi động nguội trên tài khoản `170159391325`) | `$0.0000166667` / GB-giây | Khoảng `$0.00012` | [cloudwatch-lambda-report-max-memory-pn.png](../evidence/cloudwatch-lambda-report-max-memory-pn.png) |
| Step Functions (`Standard`) | Số state transition | Khoảng 140, ước tính: 14 execution (bằng số lượt gọi `SendApprovalEmail`) x 10 state transition của 1 đơn duyệt hoặc từ chối | `$0.000025` / state transition | Khoảng `$0.0035` | [stepfunctions-leaveapprovalworkflow-final-rejected.png](../evidence/stepfunctions-leaveapprovalworkflow-final-rejected.png) |
| DynamoDB (On-demand) | Đơn vị ghi, đơn vị đọc, dung lượng | Khoảng 70 đơn vị ghi, ước tính: 14 đơn x 5 lượt ghi (`put_item` khi gửi đơn, các `update_item` khi lưu `executionArn`, lưu `taskToken`, nhận quyết định, ghi trạng thái cuối), mỗi bản ghi dưới 1 KB. Mã Lambda không đọc bảng, lượt đọc chỉ đến từ thao tác Scan trên Console | `$0.625` / 1 triệu đơn vị ghi, `$0.125` / 1 triệu đơn vị đọc, `$0.25` / GB-tháng | Dưới `$0.0001` | [dynamodb-leaverequests-concurrent-final.png](../evidence/dynamodb-leaverequests-concurrent-final.png) |
| SNS (`Standard` topic) | Số lượt publish và số email gửi | 27 email đã gửi (`ManagerApprovalTopic` 9, `EmployeeNotificationTopic` 16, `LeaveWorkflowAlertTopic` 2). Số lượt publish ước tính bằng số email vì mỗi Topic chỉ gửi qua email | Publish: 1 triệu yêu cầu đầu miễn phí, sau đó `$0.50` / 1 triệu. Email: 1.000 email đầu miễn phí, sau đó `$2.00` / 100.000 email | Email `$0.00054`, publish khoảng `$0.0000135` | Metric `NumberOfNotificationsDelivered` của 3 Topic, cùng khoảng thời gian, đọc lúc 31/12/2026 15:08 |
| CloudWatch Alarm | Alarm metric / tháng | 3 Alarm = 6 alarm metric (`Api5XX` 1, `SfnExecutionsFailed` 1, `LambdaErrors` 4) | `$0.10` / alarm metric / tháng | `$0.60` / tháng | [cloudwatch-alarms-final-ok-tn.png](../evidence/cloudwatch-alarms-final-ok-tn.png) |
| CloudWatch Dashboard | Dashboard / tháng | 1 Dashboard | `$3.00` / dashboard / tháng, tính theo số giờ tồn tại | Tối đa `$3.00` / tháng | [cloudwatch-dashboard-leaveworkflowdashboard-final.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard-final.png) |
| CloudWatch Logs | GB ghi vào và GB lưu | Khoảng 16,19 KB (cột *Stored bytes* của 5 log group, đọc lúc 31/12/2026 14:49) | Ghi vào `$0.50` / GB, lưu `$0.03` / GB | Dưới `$0.00001` | Cột *Stored bytes* trên CloudWatch *Log Management* |

Trang giá tham khảo: `aws.amazon.com/api-gateway/pricing`, `aws.amazon.com/lambda/pricing`, `aws.amazon.com/step-functions/pricing`, `aws.amazon.com/dynamodb/pricing/on-demand`, `aws.amazon.com/sns/pricing`, `aws.amazon.com/cloudwatch/pricing`.

Ghi chú về số liệu:

- 3 dòng Lambda (thời gian chạy), Step Functions và DynamoDB là ước tính trên, không đọc từ metric. Lượt khởi động nguội tính cả `Init Duration` nên dài hơn các lượt sau, và đơn `OVERDUE` hay `ERROR` có ít state transition hơn đơn duyệt.
- Alarm `LeaveWorkflow-LambdaErrors` dùng biểu thức `SUM([m1,m2,m3,m4])`. Trang giá CloudWatch tính phí cho từng metric trong biểu thức (tối đa 10 metric), nên 3 Alarm của nhóm được tính là 6 alarm metric.
- Dung lượng log được ước tính theo cột *Stored bytes*. Log group `/aws/vendedlogs/states/LeaveApprovalWorkflow` có cột *Stored bytes* hiện `-`, tức chưa ghi nhận dữ liệu, vì State Machine chỉ ghi log ở mức `ERROR`.
- Các trang giá có ghi mức miễn phí (ví dụ 3 Dashboard và 10 alarm metric mỗi tháng của CloudWatch). Nhóm chưa xác nhận được Learner Lab có áp dụng mức miễn phí hay không, nên bảng trên ghi chi phí chưa trừ miễn phí, còn chi phí thật lấy theo số tiền trên trang Learner Lab ở mục 1.

## 3. Đề xuất tối ưu

### 3.1. API Gateway và giám sát (TN)

| Đề xuất | Lý do | Minh chứng |
| :--- | :--- | :--- |
| Giữ log 7 ngày cho cả 6 log group của nhóm | Log tự xóa sau 7 ngày nên dung lượng lưu không tăng dần theo thời gian. Log của Learner Lab vẫn để `Never expire` vì không thuộc nhóm quản lý | [cloudwatch-loggroups-retention-tn.png](../evidence/cloudwatch-loggroups-retention-tn.png) |
| Chỉ bật access logs, không bật execution logging của API | Access logs ghi 1 dòng ngắn cho mỗi yêu cầu (mã trạng thái, thời gian, đường dẫn). Execution logging ghi chi tiết từng bước xử lý nên tốn dung lượng hơn, và khi bật ghi toàn bộ dữ liệu yêu cầu thì có thể ghi lại `taskToken` nằm trong đường dẫn `/decision`. Log group access logs hiện chỉ khoảng 1,46 KB | [apigateway-prod-access-logs-config.png](../../week_3/evidence/apigateway-prod-access-logs-config.png) |
| State Machine chỉ ghi log ở mức `ERROR`, không ghi dữ liệu execution | Chỉ sự kiện lỗi mới được ghi, nên log group của State Machine gần như không tốn dung lượng. Dữ liệu đầu vào có `taskToken` và email cũng không bị ghi ra log | [stepfunctions-leaveapprovalworkflow-logging-tn.png](../evidence/stepfunctions-leaveapprovalworkflow-logging-tn.png) |
| Request Validator và Throttling chặn yêu cầu xấu ngay ở API | Body sai định dạng bị trả `400` trước khi gọi Lambda, nên không tốn lượt chạy Lambda và Step Functions. Throttling (Rate 10, Burst 20) giới hạn số yêu cầu khi bị gửi dồn dập | [apigateway-leaves-400-final.png](../evidence/apigateway-leaves-400-final.png), [apigateway-leaveapprovalapi-prod-throttling-tn.png](../evidence/apigateway-leaveapprovalapi-prod-throttling-tn.png) |
| Giữ đúng 3 Alarm và 1 Dashboard | 3 Alarm dùng 6 alarm metric, vẫn dưới mức 10 alarm metric miễn phí ghi trên trang giá. 1 Dashboard nằm trong mức 3 Dashboard miễn phí mỗi tháng. Không tạo thêm Alarm hay Dashboard cho từng hàm | [cloudwatch-alarms-final-ok-tn.png](../evidence/cloudwatch-alarms-final-ok-tn.png), [cloudwatch-dashboard-leaveworkflowdashboard-final.png](../evidence/cloudwatch-dashboard-leaveworkflowdashboard-final.png) |
| Xóa Dashboard và Alarm khi dọn dẹp | Phí Dashboard tính theo số giờ tồn tại trong tháng, nên xóa ở bước dọn dẹp thì không phát sinh thêm phí | Mục 5.1 |

### 3.2. Lambda, DynamoDB và Step Functions (PN)

| Đề xuất | Lý do | Minh chứng |
| :--- | :--- | :--- |
| Giữ bộ nhớ Lambda ở `128` MB | Lượt chạy `SendApprovalEmailFunction` lúc `22:30:04` dùng tối đa `94` MB trên `128` MB, `Duration` `575.06` ms. Mức thấp nhất đã đủ, tăng bộ nhớ chỉ làm tăng GB-giây | [cloudwatch-lambda-report-max-memory-pn.png](../evidence/cloudwatch-lambda-report-max-memory-pn.png) |
| Tạo client `boto3` ngoài `lambda_handler` | Lượt khởi động nguội có `Init Duration` `470.67` ms, gần bằng thời gian xử lý. Client tạo một lần được dùng lại ở các lượt sau nên không tốn lại thời gian khởi tạo | [cloudwatch-lambda-report-max-memory-pn.png](../evidence/cloudwatch-lambda-report-max-memory-pn.png) |
| DynamoDB để On-demand, chỉ ghi theo khóa chính | Lượng ghi rất ít (khoảng 5 lượt mỗi đơn) và không đều, nên trả theo lượt rẻ hơn đặt trước capacity. Mã Lambda chỉ ghi theo `requestId`, không Scan bảng | [dynamodb-leaverequests-concurrent-final.png](../evidence/dynamodb-leaverequests-concurrent-final.png) |
| Ghi có điều kiện thay vì đọc rồi ghi | `ProcessApprovalCallbackFunction` cập nhật kèm điều kiện đơn còn `PENDING`, nên chặn được lượt bấm thứ hai bằng 1 lượt ghi, không cần thêm lượt đọc | [apigateway-decision-concurrent-final.png](../evidence/apigateway-decision-concurrent-final.png) |
| Giữ luồng Step Functions ngắn | 1 đơn duyệt hoặc từ chối chỉ có 10 state transition. Thời gian chờ quản lý nằm trong 1 Task `.waitForTaskToken` nên không phát sinh thêm state transition trong lúc chờ | [stepfunctions-leaveapprovalworkflow-final-rejected.png](../evidence/stepfunctions-leaveapprovalworkflow-final-rejected.png), [stepfunctions-execution-events-count-pn.png](../evidence/stepfunctions-execution-events-count-pn.png) |
| Chỉ thử lại lỗi tạm thời | `Retry` chỉ áp dụng cho lỗi tạm thời của Lambda. Lỗi cấu hình như Topic không tồn tại đi thẳng sang `MarkErrorStatus` (6 state transition), không tốn thêm lượt thử lại | [stepfunctions-leaveapprovalworkflow-final-error.png](../evidence/stepfunctions-leaveapprovalworkflow-final-error.png) |

## 4. So sánh `Standard` và `Express` (PN)

| Tiêu chí | `Standard` | `Express` |
| :--- | :--- | :--- |
| Thời gian chạy tối đa của 1 execution | 1 năm | 5 phút |
| Mô hình thực thi | Exactly-once | At-least-once (bất đồng bộ) hoặc at-most-once (đồng bộ) |
| Mẫu chờ `.waitForTaskToken` | Hỗ trợ | Không hỗ trợ |
| Cách tính phí | Theo số state transition (`$0.025` / 1.000) | Theo số execution và thời gian chạy x bộ nhớ |
| Xem lịch sử execution | Có trên Console (Graph view, Event view) | Chỉ xem qua CloudWatch Logs nếu bật logging |
| Phù hợp | Luồng dài, có người tham gia, cần kiểm tra lại từng bước | Luồng ngắn, số lượng lớn, ví dụ xử lý sự kiện hoặc dữ liệu |

**Lựa chọn của nhóm:** giữ `Standard`. Luồng phải dừng chờ quản lý bấm link bằng `.waitForTaskToken`, mà `Express` không hỗ trợ mẫu này. Thời gian chờ thật là `TIMEOUT_SECONDS = 300` giây cộng 5 giây `WaitBeforeNotify`, đã vượt giới hạn 5 phút của `Express`, và trong môi trường thật quản lý có thể duyệt sau nhiều ngày. Lịch sử execution trên Console cũng là minh chứng chính của các ca kiểm thử ở [mục 5 báo cáo cuối](./1-final-report.md#5-kết-quả-kiểm-thử-tổng-thể-pn).

Chi phí của `Standard` với nhóm không đáng kể: khoảng 140 state transition, tức khoảng `$0.0035` theo bảng ở mục 2.

Thông tin trong bảng lấy theo tài liệu AWS *Choosing workflow type in Step Functions* (`docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html`) và trang giá `aws.amazon.com/step-functions/pricing`.

## 5. Dọn dẹp tài nguyên

### 5.1. Tài khoản `590183819064` (TN)

TN dọn dẹp ngày 01/01/2027 từ `11:45` đến `12:05`, theo thứ tự ở mục 2 của [kế hoạch tuần 4](../0-plan.md). Giờ ghi theo đồng hồ hệ thống trên từng ảnh.

| Bước | Dịch vụ | Kết quả sau khi xóa | Minh chứng |
| :---: | :--- | :--- | :--- |
| 1 | API Gateway | Xóa `LeaveApprovalAPI`, thông báo *Successfully deleted API `LeaveApprovalAPI`*, danh sách APIs `(0/0)`. | [apigateway-apis-after-cleanup-tn.png](../evidence/apigateway-apis-after-cleanup-tn.png) |
| 2 | Step Functions | Danh sách State machines `(0)`, không còn `LeaveApprovalWorkflow`. | [stepfunctions-statemachines-after-cleanup-tn.png](../evidence/stepfunctions-statemachines-after-cleanup-tn.png) |
| 3 | Lambda | Thông báo *Successfully deleted 4 functions*. Còn 5 hàm mặc định của Learner Lab: `ModLabRole`, `RedshiftOverwatch`, `RoleCreationFunction`, `MainMonitoringFunction`, `RedshiftEventSubscription`. | [lambda-functions-after-cleanup-tn.png](../evidence/lambda-functions-after-cleanup-tn.png) |
| 4 | DynamoDB | Danh sách Tables `(0)`, không còn bảng `LeaveRequests`. | [dynamodb-tables-after-cleanup-tn.png](../evidence/dynamodb-tables-after-cleanup-tn.png) |
| 5 | SNS Topics | Thông báo xóa `ManagerApprovalTopic` thành công. Danh sách Topics còn 1 Topic mặc định `RedshiftSNS`. | [sns-topics-after-cleanup-tn.png](../evidence/sns-topics-after-cleanup-tn.png) |
| 6 | SNS Subscriptions | Thông báo xóa subscription thành công. Còn 1 subscription `LAMBDA` của Topic `RedshiftSNS` (mặc định của Learner Lab). | [sns-subscriptions-after-cleanup-tn.png](../evidence/sns-subscriptions-after-cleanup-tn.png) |
| 7 | CloudWatch Alarms | Thông báo *Alarms were successfully deleted*, danh sách Alarms `(0)`. | [cloudwatch-alarms-after-cleanup-tn.png](../evidence/cloudwatch-alarms-after-cleanup-tn.png) |
| 8 | CloudWatch Dashboards | Custom Dashboards `(0)`, không còn `LeaveWorkflowDashboard`. | [cloudwatch-dashboards-after-cleanup-tn.png](../evidence/cloudwatch-dashboards-after-cleanup-tn.png) |
| 9 | CloudWatch Logs | Đã xóa 6 log group (thông báo liệt kê `/aws/apigateway/LeaveApprovalAPI-prod`, log của `ProcessApprovalCallbackFunction`, `SendApprovalEmailFunction`, `SubmitLeaveFunction` và *+2 more*). Còn 4 log group: `/aws/apigateway/welcome` và log của 3 hàm Redshift, RoleCreation. | [cloudwatch-loggroups-after-cleanup-tn.png](../evidence/cloudwatch-loggroups-after-cleanup-tn.png) |

### 5.2. Tài khoản `170159391325` (PN)

PN dọn dẹp ngày 01/01/2027 từ `11:34` đến `11:41`, theo thứ tự ở mục 2 của [kế hoạch tuần 4](../0-plan.md). Giờ ghi theo đồng hồ hệ thống trên từng ảnh.

| Bước | Dịch vụ | Kết quả sau khi xóa | Minh chứng |
| :---: | :--- | :--- | :--- |
| 1 | API Gateway | Xóa `LeaveApprovalAPI`, thông báo *Successfully deleted API `LeaveApprovalAPI`*, danh sách APIs `(0/0)`. | [apigateway-apis-after-cleanup-pn.png](../evidence/apigateway-apis-after-cleanup-pn.png) |
| 2 | Step Functions | Danh sách State machines `(0)`, không còn `LeaveApprovalWorkflow`. | [stepfunctions-statemachines-after-cleanup-pn.png](../evidence/stepfunctions-statemachines-after-cleanup-pn.png) |
| 3 | Lambda | Thông báo *Successfully deleted 4 functions*. Còn 5 hàm mặc định của Learner Lab: `MainMonitoringFunction`, `RoleCreationFunction`, `ModLabRole`, `RedshiftOverwatch`, `RedshiftEventSubscription`. | [lambda-functions-after-cleanup-pn.png](../evidence/lambda-functions-after-cleanup-pn.png) |
| 4 | DynamoDB | Thông báo yêu cầu xóa bảng `LeaveRequests` đã gửi thành công, danh sách Tables `(0)`. | [dynamodb-tables-after-cleanup-pn.png](../evidence/dynamodb-tables-after-cleanup-pn.png) |
| 5 | SNS Topics | Thông báo xóa `ManagerApprovalTopic` thành công. Danh sách Topics còn 1 Topic mặc định `RedshiftSNS`. | [sns-topics-after-cleanup-pn.png](../evidence/sns-topics-after-cleanup-pn.png) |
| 6 | SNS Subscriptions | Thông báo xóa subscription thành công. Còn 1 subscription `LAMBDA` của Topic `RedshiftSNS` (mặc định của Learner Lab). | [sns-subscriptions-after-cleanup-pn.png](../evidence/sns-subscriptions-after-cleanup-pn.png) |
| 7 | CloudWatch Alarms | Thông báo *Alarms were successfully deleted*, danh sách Alarms `(0)`. | [cloudwatch-alarms-after-cleanup-pn.png](../evidence/cloudwatch-alarms-after-cleanup-pn.png) |
| 8 | CloudWatch Dashboards | Custom Dashboards `(0)`, không còn `LeaveWorkflowDashboard`. | [cloudwatch-dashboards-after-cleanup-pn.png](../evidence/cloudwatch-dashboards-after-cleanup-pn.png) |
| 9 | CloudWatch Logs | Đã xóa 6 log group: `/aws/apigateway/LeaveApprovalAPI-prod`, log của 4 hàm và `/aws/vendedlogs/states/LeaveApprovalWorkflow`. Còn 4 log group: `/aws/apigateway/welcome` và log của 3 hàm Redshift, RoleCreation. | [cloudwatch-loggroups-after-cleanup-pn.png](../evidence/cloudwatch-loggroups-after-cleanup-pn.png) |

### 5.3. Tài nguyên còn lại sau khi dọn

Trên cả 2 tài khoản, các tài nguyên còn lại đều không thuộc hệ thống của nhóm:

- 5 hàm Lambda, Topic `RedshiftSNS` cùng subscription của nó, và log group của 3 hàm `RedshiftEventSubscription`, `RedshiftOverwatch`, `RoleCreationFunction` do Learner Lab tạo sẵn. Kế hoạch ghi rõ không xóa nhóm tài nguyên này.
- Log group `/aws/apigateway/welcome` do API Gateway tự tạo khi khai báo log role `LabRole` cho access logs, đã có từ trước khi dọn ([cloudwatch-loggroups-retention-pn.png](../evidence/cloudwatch-loggroups-retention-pn.png)). Log group này không có trong danh sách dọn dẹp của kế hoạch.
- Kế hoạch có bước kiểm tra Stack CloudFormation (nếu còn). Nhóm không dùng CloudFormation trong đề tài nên bước này không có ảnh.

## 6. Chi phí sau khi dọn dẹp

| Tài khoản | Chi phí cuối | Thời điểm ghi | Minh chứng |
| :--- | :--- | :--- | :--- |
| `590183819064` | `$0.8` trên `$50` | 01/01/2027 12:10 | [learnerlab-budget-after-cleanup-tn.png](../evidence/learnerlab-budget-after-cleanup-tn.png) |
| `170159391325` | `$0.1` trên `$50` | 01/01/2027 11:46 | [learnerlab-budget-after-cleanup-pn.png](../evidence/learnerlab-budget-after-cleanup-pn.png) |

So với lúc trước khi dọn (mục 1), tài khoản `170159391325` giữ nguyên `$0.1`, còn tài khoản `590183819064` tăng từ `$0.7` lên `$0.8`. Phần tăng `$0.1` phát sinh trong khoảng từ lần ghi trước (31/12/2026 14:30) đến khi dọn xong, lúc tài nguyên vẫn còn chạy cho các lượt kiểm thử và quay video, và Dashboard, Alarm vẫn tính phí theo thời gian tồn tại. Trang Learner Lab không tách chi phí theo dịch vụ nên nhóm không xác định được phần tăng thêm thuộc dịch vụ nào. Số tiền trên trang Learner Lab là tổng đã dùng nên không giảm sau khi dọn dẹp, việc dọn dẹp giúp không phát sinh thêm chi phí từ các tài nguyên của nhóm.

---

[Báo cáo cuối](./1-final-report.md) · [Trở về báo cáo Tuần 4](../README.md)
