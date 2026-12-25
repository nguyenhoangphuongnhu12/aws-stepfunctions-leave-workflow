# Thông số 3 CloudWatch Alarm (Tuần 3)

Cả 3 Alarm tạo bằng CloudWatch Console tại vùng `us-east-1`, gửi thông báo về SNS Topic `LeaveWorkflowAlertTopic` khi chuyển sang trạng thái `In alarm`. Thay `<AccountID>` bằng Account ID của tài khoản triển khai.

## Thông số chung

| Thông số | Giá trị |
| :--- | :--- |
| Period | `1 minute` (60 giây) |
| Statistic | `Sum` |
| Điều kiện | `Greater/Equal` (`>=`) ngưỡng `1` |
| Datapoints to alarm | `1 out of 1` |
| Missing data treatment | `Treat missing data as good (not breaching threshold)` |
| Hành động khi `In alarm` | Gửi tới `arn:aws:sns:us-east-1:<AccountID>:LeaveWorkflowAlertTopic` |
| Tags | `Project = LeaveWorkflow`, `Owner = 24110041_24110042` |

Chọn `Treat missing data as good` vì hệ thống ít yêu cầu. Khi không có yêu cầu nào thì không có dữ liệu metric, Alarm giữ trạng thái `OK` thay vì chuyển sang `Insufficient data`.

## 1. `LeaveWorkflow-Api5XX`

Phát hiện API trả lỗi `5XX`, ví dụ khi Lambda trả `500` do thiếu biến môi trường.

| Thông số | Giá trị |
| :--- | :--- |
| Namespace | `AWS/ApiGateway` |
| Metric | `5XXError` |
| Dimensions | `ApiName = LeaveApprovalAPI`, `Stage = prod` |
| Điều kiện | `5XXError >= 1` trong 1 phút |
| Tài khoản tạo | `590183819064` (Tuyết Như) |

## 2. `LeaveWorkflow-SfnExecutionsFailed`

Phát hiện execution của State Machine kết thúc `Failed`, ví dụ khi luồng đi vào `SystemErrorFail`.

| Thông số | Giá trị |
| :--- | :--- |
| Namespace | `AWS/States` |
| Metric | `ExecutionsFailed` |
| Dimensions | `StateMachineArn = arn:aws:states:us-east-1:<AccountID>:stateMachine:LeaveApprovalWorkflow` |
| Điều kiện | `ExecutionsFailed >= 1` trong 1 phút |
| Tài khoản tạo | `170159391325` (Phương Như) |

Dimension dùng ARN của State Machine. Nếu State Machine bị xóa rồi tạo lại cùng tên thì ARN không đổi, Alarm vẫn theo dõi đúng State Machine.

## 3. `LeaveWorkflow-LambdaErrors`

Phát hiện bất kỳ hàm nào trong 4 hàm Lambda ném exception. Dùng 1 biểu thức toán học thay vì tạo 4 Alarm riêng.

| Id | Namespace | Metric | Dimension | Statistic |
| :--- | :--- | :--- | :--- | :--- |
| `m1` | `AWS/Lambda` | `Errors` | `FunctionName = SubmitLeaveFunction` | `Sum` |
| `m2` | `AWS/Lambda` | `Errors` | `FunctionName = ProcessApprovalCallbackFunction` | `Sum` |
| `m3` | `AWS/Lambda` | `Errors` | `FunctionName = SendApprovalEmailFunction` | `Sum` |
| `m4` | `AWS/Lambda` | `Errors` | `FunctionName = UpdateLeaveStatusFunction` | `Sum` |
| `e1` | | Biểu thức `SUM([m1,m2,m3,m4])` | | |

| Thông số | Giá trị |
| :--- | :--- |
| Metric dùng để so sánh | `e1` (Console hiển thị là `Expression1`) |
| Điều kiện | `SUM([m1,m2,m3,m4]) >= 1` trong 1 phút |
| Tài khoản tạo | `170159391325` (Phương Như) |

Metric `Errors` chỉ tăng khi hàm ném exception. Hàm trả phản hồi `500` một cách bình thường (như khi thiếu `TABLE_NAME`) không làm Alarm này báo động, trường hợp đó do `LeaveWorkflow-Api5XX` phát hiện.

## Minh chứng

Ảnh cấu hình, Tags và kết quả kích hoạt thử của từng Alarm xem tại [tài liệu 2, mục 5 và mục 7](../../docs/2-monitoring-and-alerting.md#5-ba-cloudwatch-alarm).
