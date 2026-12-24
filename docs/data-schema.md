# Quy ước chung và lược đồ dữ liệu

Tài liệu quy định các thông số hạ tầng, quy tắc quản lý tài nguyên dùng chung xuyên suốt 4 tuần triển khai, lược đồ bảng cơ sở dữ liệu Amazon DynamoDB và định dạng gói tin JSON luân chuyển giữa Amazon API Gateway, AWS Step Functions và các hàm AWS Lambda.

## 1. Thông tin nhóm và quy ước môi trường

### 1.1. Thành viên thực hiện

1. **Huỳnh Trương Tuyết Như** (MSSV: `24110041`)
2. **Nguyễn Hoàng Phương Như** (MSSV: `24110042`)

### 1.2. Thông số môi trường, phân quyền và gắn thẻ (Tags)

Toàn bộ tài nguyên của đồ án được khởi tạo thống nhất trên môi trường thực hành AWS Academy Learner Lab theo bộ quy ước dưới đây:

| Hạng mục | Giá trị quy ước | Phạm vi và nguyên tắc áp dụng |
| :--- | :--- | :--- |
| **Môi trường triển khai** | AWS Academy Learner Lab | Tài khoản thực hành học phần Điện toán đám mây (`CLCO332779`) |
| **Vùng triển khai (Region)** | `us-east-1` (N. Virginia) | Bắt buộc đồng nhất trên tất cả dịch vụ để tránh lỗi gọi chéo vùng |
| **Vai trò thực thi (IAM Role)** | `LabRole` | Dùng chung cho toàn bộ hàm Lambda và Step Functions, không tự tạo Role mới |
| **Thẻ quản lý (Tags)** | `Project = LeaveWorkflow`<br>`Owner = 24110041_24110042` | Gắn bắt buộc cho mọi tài nguyên khởi tạo (DynamoDB, SNS, Lambda, Step Functions, API Gateway, CloudWatch Logs, CloudWatch Alarm). Riêng CloudWatch Dashboard không hỗ trợ Tags |

## 2. Quy ước tài nguyên và biến môi trường (Tuần 1 đến Tuần 4)

### 2.1. Danh sách tài nguyên trên AWS

Bảng dưới đây chốt tên chính thức của 16 tài nguyên dùng chung cho cả hai tài khoản Learner Lab (3 tài nguyên hoàn thành ở Tuần 1, 6 tài nguyên hoàn thành ở Tuần 2 và 7 tài nguyên giám sát hoàn thành ở Tuần 3). Tuần 4 không tạo tài nguyên mới mà dùng bảng này để kiểm tra và dọn dẹp.

| Dịch vụ AWS | Tên tài nguyên | Trạng thái | Chức năng chính |
| :--- | :--- | :---: | :--- |
| **Amazon DynamoDB** | `LeaveRequests` | Hoàn thành | Bảng lưu trữ thông tin và trạng thái đơn nghỉ phép |
| **Amazon SNS** | `ManagerApprovalTopic` | Hoàn thành | Kênh gửi email yêu cầu phê duyệt kèm liên kết chứa `taskToken` |
| **Amazon SNS** | `EmployeeNotificationTopic` | Hoàn thành | Kênh gửi email thông báo kết quả (`APPROVED` / `REJECTED` / `OVERDUE`) |
| **AWS Step Functions** | `LeaveApprovalWorkflow` | Hoàn thành | State Machine (`Standard Workflow`) điều phối toàn bộ quy trình |
| **AWS Lambda** | `SubmitLeaveFunction` | Hoàn thành | Nhận đơn từ API Gateway, lưu DynamoDB (`PENDING`) và gọi `StartExecution` |
| **AWS Lambda** | `SendApprovalEmailFunction` | Hoàn thành | Lưu tạm `taskToken` vào DynamoDB và phát thông báo tới quản lý qua SNS |
| **AWS Lambda** | `ProcessApprovalCallbackFunction` | Hoàn thành | Kiểm tra hợp lệ phản hồi từ quản lý và gọi `SendTaskSuccess` |
| **AWS Lambda** | `UpdateLeaveStatusFunction` | Hoàn thành | Cập nhật trạng thái cuối cùng lên DynamoDB và xóa rỗng `taskToken` |
| **Amazon API Gateway** | `LeaveApprovalAPI` | Hoàn thành | REST API mở 2 tuyến giao tiếp: `POST /leaves` và `GET /decision` |
| **Amazon SNS** | `LeaveWorkflowAlertTopic` | Hoàn thành | Kênh gửi email cảnh báo khi CloudWatch Alarm chuyển sang `In alarm` |
| **Amazon CloudWatch Logs** | `/aws/apigateway/LeaveApprovalAPI-prod` | Hoàn thành | Access logs của stage `prod` (không ghi query string nên không lộ `taskToken`) |
| **Amazon CloudWatch Logs** | `/aws/vendedlogs/states/LeaveApprovalWorkflow` | Hoàn thành | Log mức `ERROR` của State Machine, tắt *Include execution data* |
| **Amazon CloudWatch** | `LeaveWorkflow-Api5XX` | Hoàn thành | Alarm khi API trả lỗi `5XX` |
| **Amazon CloudWatch** | `LeaveWorkflow-SfnExecutionsFailed` | Hoàn thành | Alarm khi execution của State Machine thất bại |
| **Amazon CloudWatch** | `LeaveWorkflow-LambdaErrors` | Hoàn thành | Alarm tổng lỗi của 4 hàm Lambda (`SUM([m1,m2,m3,m4])`) |
| **Amazon CloudWatch** | `LeaveWorkflowDashboard` | Hoàn thành | Dashboard giám sát tổng hợp Step Functions, Lambda, API Gateway và trạng thái 3 Alarm |

### 2.2. Quy ước biến môi trường (Environment Variables) cho AWS Lambda

Mã nguồn Python (`boto3`) triển khai ở Tuần 2 đọc cấu hình thông qua tên biến môi trường thống nhất dưới đây thay vì gán cứng chuỗi ARN trong mã nguồn. `<AccountID>` và `{api-id}` khác nhau theo từng tài khoản, mỗi thành viên thay bằng giá trị của mình khi cấu hình Lambda:

| Tên biến môi trường | Giá trị cấu hình | Hàm Lambda sử dụng |
| :--- | :--- | :--- |
| `TABLE_NAME` | `LeaveRequests` | Cả 4 hàm Lambda |
| `MANAGER_TOPIC_ARN` | `arn:aws:sns:us-east-1:<AccountID>:ManagerApprovalTopic` | `SendApprovalEmailFunction` |
| `STATE_MACHINE_ARN` | `arn:aws:states:us-east-1:<AccountID>:stateMachine:LeaveApprovalWorkflow` | `SubmitLeaveFunction` |
| `API_BASE_URL` | `https://{api-id}.execute-api.us-east-1.amazonaws.com/prod` (không có `/` ở cuối) | `SendApprovalEmailFunction` |
| `TIMEOUT_SECONDS` | `300` (demo duyệt/từ chối), `60` (demo quá hạn), `86400` (thực tế) | `SubmitLeaveFunction` |

*Lưu ý về kênh thông báo nhân viên:* Vì AWS Step Functions không dùng cơ chế Environment Variables như Lambda, chuỗi ARN của `EmployeeNotificationTopic` *(tạo ở Tuần 1)* được khai báo trực tiếp vào tham số `TopicArn` trong nhánh `NotifyEmployeeTask` (`sns:publish`) của định nghĩa ASL (đã làm ở Tuần 2).

## 3. Lược đồ bảng Amazon DynamoDB (`LeaveRequests`)

* **Tên bảng:** `LeaveRequests`
* **Chế độ cấp phát năng lực (Capacity Mode):** `On-demand` (tự động co giãn tải đọc/ghi, tối ưu chi phí cho đồ án)
* **Khóa chính (Partition Key):** `requestId` (kiểu `String`), không sử dụng Sort Key hay Global Secondary Index (GSI) để giữ thiết kế gọn nhẹ, truy vấn trực tiếp theo mã đơn qua `GetItem` và `UpdateItem`.

| Tên thuộc tính | Kiểu dữ liệu | Bắt buộc | Mô tả và giá trị hợp lệ |
| :--- | :---: | :---: | :--- |
| `requestId` | `String` | Có (PK) | Mã định danh duy nhất của đơn nghỉ phép, sinh tự động theo định dạng `REQ-YYYYMMDD-XXXX` (ví dụ: `REQ-20261208-A1B2`). |
| `employeeId` | `String` | Có | Mã số nhân viên gửi đơn (ví dụ: `EMP-24110041` hoặc `EMP-24110042`). |
| `employeeName` | `String` | Có | Họ và tên đầy đủ của nhân viên gửi đơn. |
| `employeeEmail` | `String` | Có | Địa chỉ email của nhân viên nhận thông báo kết quả. |
| `managerEmail` | `String` | Có | Địa chỉ email của quản lý phụ trách phê duyệt. |
| `leaveType` | `String` | Có | Phân loại nghỉ phép: `ANNUAL` (nghỉ phép năm), `SICK` (nghỉ ốm), `PERSONAL` (việc riêng). |
| `startDate` | `String` | Có | Ngày bắt đầu nghỉ theo chuẩn `YYYY-MM-DD`. |
| `endDate` | `String` | Có | Ngày kết thúc nghỉ theo chuẩn `YYYY-MM-DD`. |
| `reason` | `String` | Có | Lý do xin nghỉ phép của nhân viên. |
| `status` | `String` | Có | Trạng thái xử lý của đơn: `PENDING` (chờ duyệt), `APPROVED` (đã duyệt), `REJECTED` (từ chối), `OVERDUE` (quá hạn duyệt), `ERROR` (lỗi kỹ thuật hệ thống). |
| `taskToken` | `String` | Không | Mã token tạm thời do Step Functions cấp ở bước `.waitForTaskToken`. Được xóa rỗng (`""`) ngay khi quản lý bấm duyệt lần đầu hoặc khi đơn kết thúc để chống duyệt trùng. |
| `executionArn` | `String` | Có | ARN phiên thực thi của Step Functions để đối soát nhật ký chạy *(dữ liệu thực tế sinh ra khi chạy ở Tuần 2)*. |
| `reviewerNote` | `String` | Không | Ghi chú do hệ thống tự động điền: kết quả duyệt kèm `managerEmail`, lý do quá hạn hoặc lỗi kỹ thuật. |
| `createdAt` | `String` | Có | Thời điểm khởi tạo đơn theo chuẩn ISO 8601 UTC (ví dụ: `2026-12-08T08:00:00Z`). |
| `updatedAt` | `String` | Có | Thời điểm cập nhật trạng thái gần nhất theo chuẩn ISO 8601 UTC. |

## 4. Cấu trúc gói tin JSON luân chuyển giữa các thành phần

*Lưu ý: Tên các hàm Lambda và State Machine trong mục này là tên chính thức đã chốt tại bảng 2.1.*

### 4.1. Gửi đơn mới: Client → API Gateway (`POST /leaves`) → `SubmitLeaveFunction`

**Gói JSON 1: Nhân viên gửi đơn xin nghỉ**

Đây là dữ liệu đầu vào nhân viên điền trên biểu mẫu rồi gửi lên hệ thống qua tuyến `POST /leaves`. Gói tin chỉ chứa các trường nghiệp vụ gồm người xin nghỉ, loại phép, ngày nghỉ và lý do. Hệ thống chưa sinh `requestId` ở bước này, còn các trường quản trị như `status` hay `createdAt` sẽ do phía máy chủ tự gán sau khi tiếp nhận.

Chẳng hạn, nhân viên Huỳnh Trương Tuyết Như chọn nghỉ phép năm trong hai ngày `2026-12-15` và `2026-12-16` rồi gửi yêu cầu. Phần `body` của yêu cầu HTTP `POST` có cấu trúc như sau:

```json
{
  "employeeId": "EMP-24110041",
  "employeeName": "Huynh Truong Tuyet Nhu",
  "employeeEmail": "tuyetnhu.employee@example.com",
  "managerEmail": "phuongnhu.manager@example.com",
  "leaveType": "ANNUAL",
  "startDate": "2026-12-15",
  "endDate": "2026-12-16",
  "reason": "Giai quyet cong viec gia dinh"
}
```

### 4.2. Kích hoạt luồng: `SubmitLeaveFunction` → Step Functions (`StartExecution`)

**Gói JSON 2: Hệ thống tiếp nhận đơn và khởi chạy quy trình**

Hàm `SubmitLeaveFunction` tiếp nhận gói JSON 1 và kiểm tra tính hợp lệ của dữ liệu. Sau khi xác nhận đạt yêu cầu, hàm tự sinh mã `requestId`, gán trạng thái khởi đầu `status` là `PENDING` cùng mốc thời gian `createdAt`, đồng thời tự ghép trước chuỗi `executionArn` (`arn:aws:states:us-east-1:<AccountID>:execution:LeaveApprovalWorkflow:<requestId>`) bằng cách truyền tham số `name = requestId` khi khởi chạy State Machine. Hàm ghi bản ghi xuống bảng `LeaveRequests` trước qua `PutItem` (kèm điều kiện `attribute_not_exists(requestId)` để chống trùng mã), sau đó mới gọi `StartExecution` kích hoạt `LeaveApprovalWorkflow`. Nếu `StartExecution` lỗi, hàm cập nhật đơn sang `ERROR` và trả mã `500`.

Gói JSON dưới đây là đầu vào truyền trực tiếp cho State Machine (bổ sung tham số điều phối `timeoutSeconds` kiểu số nguyên, đọc từ biến môi trường `TIMEOUT_SECONDS`, phục vụ cấu hình `TimeoutSecondsPath` tại bước `SendApprovalEmail`. Trường này chỉ dùng trong luồng Step Functions, không lưu thành cột trong DynamoDB). Khi bắt đầu chạy, luồng đi qua bước `WaitBeforeNotify` chờ 5 giây làm khoảng đệm nghiệp vụ ngắn trước khi phát email và minh họa trạng thái `Wait`:

```json
{
  "requestId": "REQ-20261208-A1B2",
  "employeeId": "EMP-24110041",
  "employeeName": "Huynh Truong Tuyet Nhu",
  "employeeEmail": "tuyetnhu.employee@example.com",
  "managerEmail": "phuongnhu.manager@example.com",
  "leaveType": "ANNUAL",
  "startDate": "2026-12-15",
  "endDate": "2026-12-16",
  "reason": "Giai quyet cong viec gia dinh",
  "status": "PENDING",
  "createdAt": "2026-12-08T08:00:00Z",
  "timeoutSeconds": 300
}
```

### 4.3. Gửi yêu cầu duyệt: Step Functions (`.waitForTaskToken`) → `SendApprovalEmailFunction`

**Gói JSON 3: Hệ thống tạm dừng và gửi yêu cầu duyệt cho quản lý**

Tại trạng thái `SendApprovalEmail` áp dụng mẫu `.waitForTaskToken`, Step Functions tạm dừng tiến trình để chờ phản hồi của quản lý và giới hạn thời gian bằng `TimeoutSecondsPath` (đọc từ `$.timeoutSeconds`). Dịch vụ tự cấp một chuỗi `taskToken` (`$$.Task.Token`) rồi gửi kèm thông tin đơn sang `SendApprovalEmailFunction`. Hàm Lambda này cập nhật tạm `taskToken` vào bản ghi trong `LeaveRequests` và phát nội dung qua `ManagerApprovalTopic` để gửi email chứa hai liên kết `Approve` và `Reject`.

Gói dữ liệu dưới đây gom đúng các trường cần hiển thị trong email duyệt kèm `taskToken`. Hai mã này đảm nhiệm hai chức năng riêng: `requestId` định danh bản ghi đơn nghỉ phép trong cơ sở dữ liệu, còn `taskToken` giúp Step Functions nhận diện chính xác lượt thực thi đang tạm dừng để chạy tiếp khi có phản hồi. Token thật phải được giữ bí mật, tuyệt đối không đưa lên GitHub hoặc để lộ trên ảnh chụp minh chứng:

```json
{
  "requestId": "REQ-20261208-A1B2",
  "employeeName": "Huynh Truong Tuyet Nhu",
  "leaveType": "ANNUAL",
  "startDate": "2026-12-15",
  "endDate": "2026-12-16",
  "reason": "Giai quyet cong viec gia dinh",
  "managerEmail": "phuongnhu.manager@example.com",
  "taskToken": "AAAAKgAAAAIAAAAAAAAAAbCdEfGhIjKlMnOpQrStUvWxYz..."
}
```

### 4.4. Phản hồi phê duyệt: API Gateway (`GET /decision`) → `ProcessApprovalCallbackFunction` → Step Functions

**Gói JSON 4: Quản lý gửi quyết định và đánh thức luồng**

Khi quản lý (Nguyễn Hoàng Phương Như) bấm vào liên kết `Approve` hoặc `Reject` trong email, trình duyệt gửi yêu cầu `GET /decision` mang theo ba tham số `requestId`, `decision` và `taskToken` trên đường dẫn URL. API Gateway chuyển yêu cầu sang `ProcessApprovalCallbackFunction` để trích xuất dữ liệu từ `queryStringParameters`.

Gói JSON dưới đây minh họa bộ tham số tách ra từ liên kết. Giá trị `decision` ghi nhận lựa chọn của quản lý (`APPROVED` hoặc `REJECTED`), còn `taskToken` dùng để đối chiếu và gửi phản hồi về đúng phiên Step Functions đang chờ:

```json
{
  "requestId": "REQ-20261208-A1B2",
  "decision": "APPROVED",
  "taskToken": "AAAAKgAAAAIAAAAAAAAAAbCdEfGhIjKlMnOpQrStUvWxYz..."
}
```

Trước khi chấp nhận phản hồi, `ProcessApprovalCallbackFunction` gọi `UpdateItem` có điều kiện trên bảng `LeaveRequests`: đơn phải còn `PENDING` và khớp đúng `taskToken` đã lưu. Lệnh này xóa rỗng `taskToken` và giữ nguyên `PENDING`, nên lượt bấm thứ hai nhận mã `409`. Nếu khóa thành công, hàm gọi API `SendTaskSuccess` trả kết quả về Step Functions.

Gói JSON tiếp theo chỉ chứa phần kết quả phê duyệt gửi về Step Functions thay vì lặp lại toàn bộ nội dung đơn. Nhờ cấu hình `ResultPath: "$.approvalResult"`, phần kết quả này được lưu vào nhánh con `approvalResult` trong gói dữ liệu đang chạy. Các thông tin đơn gốc như `requestId` hay `employeeEmail` vẫn được giữ nguyên cho các bước sau, trong khi khối `CheckDecision` đọc quyết định từ `$.approvalResult.decision`:

```json
{
  "decision": "APPROVED",
  "reviewerNote": "Quan ly phuongnhu.manager@example.com da phe duyet qua email",
  "updatedAt": "2026-12-08T09:15:00Z"
}
```

### 4.5. Cập nhật trạng thái cuối: Step Functions (`Parallel`) → `UpdateLeaveStatusFunction` & SNS

**Gói JSON 5: Chốt trạng thái đơn và thông báo kết quả**

Sau khi tiếp nhận gói JSON 4, khối `CheckDecision` (`Choice`) kiểm tra giá trị quyết định và rẽ sang trạng thái chuẩn hóa dữ liệu tương ứng (`PrepareApproved` hoặc `PrepareRejected`). Nếu quá hạn chờ, luồng chuyển qua `PrepareOverdue`. Cả ba kịch bản cuối cùng đều đi vào khối `FinalizeRequest` (`Parallel`) để thực hiện đồng thời hai nhánh: gọi `UpdateLeaveStatusFunction` cập nhật bảng `LeaveRequests` kèm xóa rỗng `taskToken`, và gọi `sns:publish` gửi email thông báo qua `EmployeeNotificationTopic`.

* **Trường hợp `APPROVED` hoặc `REJECTED`:** Gói dữ liệu bên dưới minh họa kết quả cuối cùng khi đơn được phê duyệt. Nếu quản lý từ chối, trường `status` chuyển thành `REJECTED` và `reviewerNote` là `Quan ly <managerEmail> da tu choi qua email`.

```json
{
  "requestId": "REQ-20261208-A1B2",
  "employeeId": "EMP-24110041",
  "employeeName": "Huynh Truong Tuyet Nhu",
  "employeeEmail": "tuyetnhu.employee@example.com",
  "status": "APPROVED",
  "reviewerNote": "Quan ly phuongnhu.manager@example.com da phe duyet qua email",
  "updatedAt": "2026-12-08T09:15:00Z"
}
```

* **Trường hợp quá hạn `OVERDUE` (`States.Timeout`):** Khi vượt quá thời hạn `$.timeoutSeconds` mà không có phản hồi từ quản lý, Step Functions phát sinh ngoại lệ `States.Timeout`. Khối `Catch` bắt lỗi này ở vị trí ưu tiên đầu tiên, lưu chi tiết lỗi vào `$.errorInfo` để giữ lại toàn bộ thông tin đơn gốc rồi chuyển sang `PrepareOverdue`. Tại đây, hệ thống gán `status` là `OVERDUE`, điền ghi chú quá hạn vào `reviewerNote` và lấy mốc thời gian hệ thống `$$.State.EnteredTime` cho `updatedAt`. Gói dữ liệu minh họa cho đơn quá hạn của thành viên Nguyễn Hoàng Phương Như:

```json
{
  "requestId": "REQ-20261208-C3D4",
  "employeeId": "EMP-24110042",
  "employeeName": "Nguyen Hoang Phuong Nhu",
  "employeeEmail": "phuongnhu.employee@example.com",
  "status": "OVERDUE",
  "reviewerNote": "Don nghi phep qua han phe duyet theo quy dinh",
  "updatedAt": "2026-12-09T08:00:00Z"
}
```

* **Trường hợp lỗi kỹ thuật `ERROR`:** Luồng chuyển sang `MarkErrorStatus` và gọi `UpdateLeaveStatusFunction` với gói dữ liệu dưới đây. Hàm chỉ ghi `ERROR` khi đơn còn `PENDING`, xóa rỗng `taskToken` và không gửi email cho nhân viên:

```json
{
  "requestId": "REQ-20261208-A1B2",
  "status": "ERROR",
  "reviewerNote": "He thong gap su co ky thuat khi xu ly don",
  "updatedAt": "2026-12-08T08:00:30Z"
}
```

## 5. Quy tắc minh chứng và bảo mật kho lưu trữ

* **Tiêu chuẩn ảnh minh chứng (`evidence/`):** Mọi ảnh chụp màn hình từ AWS Console phải hiển thị rõ **Account ID**, **Region (`us-east-1`)**, **đồng hồ ngày giờ trên thanh công cụ máy tính**. Mỗi tài nguyên của Tuần 2 có thêm một ảnh **tab Tags** đã gắn đủ 2 thẻ `Project = LeaveWorkflow` và `Owner = 24110041_24110042`.
* **Bảo mật thông tin:** Tuyệt đối không đưa khóa truy cập (`aws_access_key_id`, `aws_secret_access_key`, `aws_session_token`), mã `taskToken` thật hoặc thông tin đăng nhập lên GitHub.
