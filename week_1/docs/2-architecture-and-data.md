# Tuần 1 - Thiết kế kiến trúc hệ thống và Dữ liệu

**Ngày chuẩn bị:** 08/12/2026. Tài liệu này trình bày sơ đồ kiến trúc tổng thể, luồng điều phối trạng thái chi tiết bằng ngôn ngữ Amazon States Language (ASL), giao diện API, mô hình dữ liệu và cấu hình kênh thông báo bất đồng bộ qua Amazon SNS cho hệ thống phê duyệt đơn nghỉ phép tự động trên nền tảng AWS Serverless (`us-east-1`, `LabRole`). Toàn bộ tên tài nguyên, biến môi trường và cấu trúc gói tin JSON đều tuân thủ quy ước thống nhất tại [docs/data-schema.md](../../docs/data-schema.md).

**Ngày hoàn thành:** 09/12/2026

**Nhóm thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`

## 1. Kiến trúc hệ thống, API và Mô hình dữ liệu

### 1.1. Kiến trúc tổng thể và sơ đồ kết nối dịch vụ

Hệ thống phê duyệt đơn nghỉ phép chạy theo mô hình hướng sự kiện trên AWS Academy Learner Lab tại vùng `us-east-1`. Mọi dịch vụ tính toán và điều phối dùng chung vai trò thực thi `LabRole`, đồng thời gắn đủ hai thẻ quản lý `Project = LeaveWorkflow` và `Owner = 24110041_24110042`. Thay vì vận hành máy chủ ảo liên tục, năm dịch vụ AWS (API Gateway, Lambda, Step Functions, DynamoDB và SNS) chỉ chạy khi nhân viên gửi đơn mới hoặc quản lý bấm nút phản hồi trong email.

*Lưu ý về tên tài nguyên: Tên của ba tài nguyên Tuần 1 (`LeaveRequests`, `ManagerApprovalTopic`, `EmployeeNotificationTopic`) là tên chính thức. Các tên gọi của API Gateway, Step Functions và bốn hàm Lambda dưới đây là tên thiết kế tạm thời phục vụ mô tả luồng dữ liệu, sẽ được chốt và cập nhật vào bảng 2.1 tại [docs/data-schema.md](../../docs/data-schema.md) khi triển khai ở Tuần 2.*

Sơ đồ dưới đây mô tả kiến trúc tổng thể và luồng kết nối giữa hai nhóm người dùng với năm dịch vụ AWS trong hệ thống:

![Sơ đồ kiến trúc tổng thể hệ thống](../diagrams/architecture-diagram.png)

Các ký hiệu hình học và đường nối trên sơ đồ [`architecture-diagram.png`](../diagrams/architecture-diagram.png) mang ý nghĩa sau:

| Ký hiệu trên sơ đồ | Ý nghĩa trong hệ thống |
| :--- | :--- |
| Khung viền nét đứt (`AWS Cloud`) | Phạm vi hạ tầng triển khai của nhóm tại vùng `us-east-1`, áp dụng chung quyền thực thi từ `LabRole`. |
| Khối bo tròn (`Employee`, `Manager`) | Hai nhóm người dùng bên ngoài hệ thống AWS, tương tác qua yêu cầu HTTP và hộp thư điện tử. |
| Khối chữ nhật vuông | Các dịch vụ cổng giao tiếp, tính toán, điều phối và gửi thông báo (API Gateway, Lambda, Step Functions, SNS). |
| Hình trụ đứng (`LeaveRequests`) | Bảng cơ sở dữ liệu Amazon DynamoDB lưu trữ thông tin đơn nghỉ phép và trạng thái xử lý. |
| Mũi tên một chiều | Hướng gửi yêu cầu HTTP, kích hoạt Lambda Proxy hoặc phát email thông báo đơn hướng. |
| Mũi tên hai chiều | Tương tác hai chiều giữa Lambda với Step Functions (khởi chạy, nhận callback, cập nhật trạng thái) và giữa Lambda với bảng `LeaveRequests` (lưu, đối chiếu token, cập nhật cuối). |
| Nhãn số `(1)` đến `(6)` nền xanh | Thứ tự luân chuyển chính của một vòng đời đơn nghỉ phép từ lúc nộp đến khi nhận kết quả. |

Luồng tương tác tổng thể giữa người dùng và năm dịch vụ AWS diễn ra qua sáu bước đánh số tương ứng trên sơ đồ:

1. **Bước `(1)` — Nộp đơn (`POST /leaves`):** Nhân viên (`Employee`) gửi dữ liệu đơn nghỉ phép dạng JSON tới `LeaveApprovalAPI`. API Gateway chuyển qua chế độ `Lambda Proxy` tới `SubmitLeaveFunction` để kiểm tra dữ liệu, sinh mã `requestId`, lưu bản ghi `PENDING` xuống bảng `LeaveRequests` và gọi `StartExecution` khởi chạy `LeaveApprovalWorkflow`.
2. **Bước `(2)` — Điều phối hai chiều (`StartExecution / Callback & Update trạng thái`):** `LeaveApprovalWorkflow` chờ 5 giây (`WaitBeforeNotify`) làm khoảng đệm nghiệp vụ ngắn trước khi phát email và minh họa trạng thái `Wait`, rồi bước vào trạng thái `SendApprovalEmail` áp dụng cơ chế `.waitForTaskToken` kèm `TimeoutSecondsPath` đọc từ `$.timeoutSeconds` (`300s` demo duyệt/từ chối, `60–120s` demo quá hạn, `86400s` thực tế). Step Functions cấp chuỗi `$$.Task.Token` gọi sang `SendApprovalEmailFunction` và tạm dừng tiến trình chờ phản hồi.
3. **Bước `(3)` — Phát mail duyệt:** Hàm `SendApprovalEmailFunction` ghi tạm `taskToken` vào bảng `LeaveRequests` rồi phát nội dung qua `ManagerApprovalTopic` (Amazon SNS). Quản lý (`Manager`) nhận email có gắn sẵn hai liên kết `Approve` và `Reject` kèm `requestId` và `taskToken`.
4. **Bước `(4)` — Bấm duyệt (`GET /decision`):** Khi quản lý bấm liên kết trong email, `LeaveApprovalAPI` kích hoạt `ProcessApprovalCallbackFunction`. Hàm đọc bảng `LeaveRequests` qua kết nối hai chiều để xác minh đơn đang ở trạng thái `PENDING` và khớp `taskToken`, sau đó gọi `SendTaskSuccess` trả quyết định về `LeaveApprovalWorkflow`.
5. **Bước `(5)` — Phân nhánh kết quả (`CheckDecision / Catch`):** Khối `CheckDecision` bên trong `LeaveApprovalWorkflow` rẽ nhánh theo quyết định `APPROVED` hoặc `REJECTED`. Nếu hết thời hạn chờ mà không có phản hồi, khối `Catch` bắt lỗi `States.Timeout` (lưu thông tin lỗi vào `$.errorInfo` để giữ nguyên dữ liệu đơn gốc) rồi chuyển sang nhánh `OVERDUE`.
6. **Bước `(6)` — Hoàn tất song song (`sns:publish` & `Parallel`):** Khối `FinalizeRequest` thực hiện đồng thời hai tác vụ: gọi ngược lại `UpdateLeaveStatusFunction` cập nhật trạng thái cuối cùng kèm xóa rỗng `taskToken` trên bảng `LeaveRequests`, và gọi trực tiếp `sns:publish` tới `EmployeeNotificationTopic` để gửi email thông báo kết quả (`APPROVED`, `REJECTED` hoặc `OVERDUE`) về cho nhân viên.

Bốn hàm AWS Lambda dự kiến lập trình bằng Python (`boto3`), tách biệt từng nhiệm vụ và đọc cấu hình qua biến môi trường thay vì gán cứng chuỗi ARN trong mã nguồn:

| Tên hàm thiết kế (Tuần 2) | Chức năng xử lý | Biến môi trường Lambda |
| :--- | :--- | :--- |
| `SubmitLeaveFunction` | Kiểm tra hợp lệ, sinh `requestId`, ghi bản ghi `PENDING` vào DynamoDB và gọi `StartExecution`. | `TABLE_NAME`, `STATE_MACHINE_ARN` |
| `SendApprovalEmailFunction` | Lưu tạm `taskToken` vào bảng `LeaveRequests`, tạo liên kết duyệt và gửi thông báo tới `ManagerApprovalTopic`. | `TABLE_NAME`, `MANAGER_TOPIC_ARN`, `API_BASE_URL` |
| `ProcessApprovalCallbackFunction` | Đọc tham số URL, đối chiếu trạng thái `PENDING` cùng `taskToken` hợp lệ rồi gọi `SendTaskSuccess`. | `TABLE_NAME` |
| `UpdateLeaveStatusFunction` | Cập nhật `status` cuối (`APPROVED`, `REJECTED`, `OVERDUE`, `ERROR`), ghi `reviewerNote`, `updatedAt` và xóa rỗng `taskToken`. | `TABLE_NAME` |

Kênh thông báo cho nhân viên không đi qua hàm Lambda mà được nhánh `NotifyEmployeeTask` trong Step Functions gọi trực tiếp qua tích hợp `sns:publish`, do đó chuỗi ARN của `EmployeeNotificationTopic` sẽ khai báo thẳng tại tham số `TopicArn` trong định nghĩa ASL.

### 1.2. Thiết kế giao diện API (Amazon API Gateway)

Cổng giao tiếp `LeaveApprovalAPI` cấu hình theo loại `REST API` để tương thích với AWS Academy Learner Lab và bật `Lambda Proxy Integration` cho cả hai tuyến. Nhờ chế độ này, API Gateway chuyển trọn vẹn phần `body` cùng `queryStringParameters` vào đối tượng `event` của Lambda và cho phép hàm chủ động trả về mã trạng thái HTTP tương ứng (`201`, `200`, `400`, `409`).

| Tuyến API | Phương thức | Hàm Lambda đích | Mục đích |
| :--- | :---: | :--- | :--- |
| `/leaves` | `POST` | `SubmitLeaveFunction` | Nhận dữ liệu đơn nghỉ phép mới dạng JSON từ nhân viên. |
| `/decision` | `GET` | `ProcessApprovalCallbackFunction` | Nhận lượt bấm liên kết `Approve` hoặc `Reject` trực tiếp từ email của quản lý. |

#### Minh họa 1: Nhân viên gửi đơn mới qua `POST /leaves`

Nhân viên Huỳnh Trương Tuyết Như gửi yêu cầu nghỉ phép năm từ ngày `2026-12-15` đến `2026-12-16`:

```http
POST /prod/leaves HTTP/1.1
Host: {api-id}.execute-api.us-east-1.amazonaws.com
Content-Type: application/json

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

Sau khi lưu đơn xuống bảng `LeaveRequests` và gọi `StartExecution` thành công, API trả về mã `201 Created`:

```json
{
  "message": "Da tiep nhan don nghi phep va gui yeu cau phe duyet",
  "requestId": "REQ-20261208-A1B2",
  "status": "PENDING",
  "createdAt": "2026-12-08T08:00:00Z"
}
```

#### Minh họa 2: Quản lý bấm liên kết duyệt qua `GET /decision`

Liên kết `Approve` trong email gửi tới quản lý Nguyễn Hoàng Phương Như có dạng sau (chuỗi `taskToken` được mã hóa URL để tránh lỗi ký tự đặc biệt):

```text
https://{api-id}.execute-api.us-east-1.amazonaws.com/prod/decision?requestId=REQ-20261208-A1B2&decision=APPROVED&taskToken=AAAAKgAAAAIAAAAAAAAAAbCdEfGhIjKlMnOpQrStUvWxYz...
```

Khi bản ghi khớp `taskToken` và đang mang trạng thái `PENDING`, `ProcessApprovalCallbackFunction` gọi `SendTaskSuccess` rồi trả mã `200 OK`:

```json
{
  "message": "Da ghi nhan ket qua phe duyet thanh cong",
  "requestId": "REQ-20261208-A1B2",
  "decision": "APPROVED",
  "updatedAt": "2026-12-08T09:15:00Z"
}
```

Nếu quản lý bấm lại liên kết cũ khi đơn đã chốt (lúc này `status` không còn là `PENDING` và `taskToken` đã xóa rỗng), hàm chặn xử lý trùng và trả mã `409 Conflict`:

```json
{
  "error": "Don nghi phep da duoc xu ly truoc do hoac ma xac thuc khong con hieu luc",
  "requestId": "REQ-20261208-A1B2",
  "currentStatus": "APPROVED"
}
```

### 1.3. Thiết kế lược đồ dữ liệu (Amazon DynamoDB) và luân chuyển JSON

Bảng `LeaveRequests` trên Amazon DynamoDB dùng một khóa chính đơn (`Partition Key`) là `requestId` kiểu `String` và chạy chế độ `On-demand`. Mọi thao tác đọc hoặc cập nhật của bốn hàm Lambda đều định vị trực tiếp theo `requestId` qua `GetItem` và `UpdateItem`, nên không cần thêm Sort Key hay chỉ mục phụ (GSI). Chế độ `On-demand` phù hợp với lưu lượng nộp đơn rời rạc và không phát sinh chi phí duy trì khi nhàn rỗi.

Cấu trúc đầy đủ 15 thuộc tính của bảng cùng năm mẫu gói tin JSON đã được quy định chi tiết tại [docs/data-schema.md](../../docs/data-schema.md), gồm hai nhóm:

* **Nhóm thông tin nghiệp vụ (9 thuộc tính):** `requestId`, `employeeId`, `employeeName`, `employeeEmail`, `managerEmail`, `leaveType` (`ANNUAL`, `SICK`, `PERSONAL`), `startDate`, `endDate`, `reason`.
* **Nhóm điều khiển quy trình và đối soát (6 thuộc tính):** `status` (`PENDING`, `APPROVED`, `REJECTED`, `OVERDUE`, `ERROR`), `taskToken`, `executionArn`, `reviewerNote`, `createdAt`, `updatedAt`.

Sự biến đổi của dữ liệu qua năm chặng luân chuyển JSON:

| Gói tin JSON | Chặng truyền dữ liệu | Thông tin bổ sung hoặc chuyển hóa |
| :--- | :--- | :--- |
| Gói 1 | Client → API Gateway (`POST /leaves`) → `SubmitLeaveFunction` | Dữ liệu đơn thô do nhân viên nhập (chưa có mã đơn và trạng thái). |
| Gói 2 | `SubmitLeaveFunction` → DynamoDB & Step Functions (`StartExecution`) | Gán thêm `requestId`, `status: "PENDING"`, `createdAt` (và truyền kèm `timeoutSeconds` cho Step Functions). |
| Gói 3 | Step Functions (`.waitForTaskToken`) → `SendApprovalEmailFunction` | Đính kèm chuỗi `taskToken` (`$$.Task.Token`) để nhúng vào liên kết duyệt. |
| Gói 4 | API Gateway (`GET /decision`) → `ProcessApprovalCallbackFunction` → Step Functions | Trích `requestId`, `decision`, `taskToken`; gọi `SendTaskSuccess` lưu kết quả vào `$.approvalResult`. |
| Gói 5 | Step Functions (`FinalizeRequest`) → `UpdateLeaveStatusFunction` & SNS | Tổng hợp dữ liệu gốc với `status` cuối (`APPROVED`, `REJECTED`, `OVERDUE`), `reviewerNote` và `updatedAt`. |

#### Minh họa vòng đời bản ghi trong bảng `LeaveRequests`

**Giai đoạn chờ duyệt (`PENDING`):** Bản ghi sau khi `SubmitLeaveFunction` khởi tạo và `SendApprovalEmailFunction` bổ sung `taskToken`:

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
  "taskToken": "AAAAKgAAAAIAAAAAAAAAAbCdEfGhIjKlMnOpQrStUvWxYz...",
  "executionArn": "arn:aws:states:us-east-1:123456789012:execution:LeaveApprovalWorkflow:exec-req-a1b2",
  "reviewerNote": "",
  "createdAt": "2026-12-08T08:00:00Z",
  "updatedAt": "2026-12-08T08:00:08Z"
}
```

**Giai đoạn hoàn tất sau khi quản lý duyệt (`APPROVED`):** Hàm `UpdateLeaveStatusFunction` cập nhật trạng thái cuối, lưu ghi chú và xóa rỗng `taskToken` để vô hiệu hóa liên kết cũ:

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
  "status": "APPROVED",
  "taskToken": "",
  "executionArn": "arn:aws:states:us-east-1:123456789012:execution:LeaveApprovalWorkflow:exec-req-a1b2",
  "reviewerNote": "Nguyen Hoang Phuong Nhu da phe duyet qua email",
  "createdAt": "2026-12-08T08:00:00Z",
  "updatedAt": "2026-12-08T09:15:00Z"
}
```

**Giai đoạn tự động đóng đơn do quá hạn (`OVERDUE`):** Minh họa với đơn của Nguyễn Hoàng Phương Như khi vượt quá thời hạn `$.timeoutSeconds` mà không có phản hồi từ quản lý:

```json
{
  "requestId": "REQ-20261208-C3D4",
  "employeeId": "EMP-24110042",
  "employeeName": "Nguyen Hoang Phuong Nhu",
  "employeeEmail": "phuongnhu.employee@example.com",
  "managerEmail": "tuyetnhu.manager@example.com",
  "leaveType": "PERSONAL",
  "startDate": "2026-12-18",
  "endDate": "2026-12-18",
  "reason": "Giai quyet thu tuc ca nhan",
  "status": "OVERDUE",
  "taskToken": "",
  "executionArn": "arn:aws:states:us-east-1:123456789012:execution:LeaveApprovalWorkflow:exec-req-c3d4",
  "reviewerNote": "Don nghi phep qua han phe duyet theo quy dinh",
  "createdAt": "2026-12-08T08:00:00Z",
  "updatedAt": "2026-12-09T08:00:00Z"
}
```

---
## 2. Thiết kế luồng trạng thái AWS Step Functions — ASL (LeaveApprovalWorkflow)

### 2.1. Tổng quan State Machine và bảng các trạng thái (States)

Trong mục 2.1.3 tại [1-services-research.md](./1-services-research.md), nhóm đã lựa chọn áp dụng `Standard Workflow` cho State Machine `LeaveApprovalWorkflow`. Sơ đồ dưới đây mô tả trực quan luồng điều phối và xử lý ngoại lệ giữa các trạng thái:

![Sơ đồ luồng xử lý AWS Step Functions](../diagrams/workflow-diagram.png)

**Bảng chú thích ký hiệu trên sơ đồ:**

| Ký hiệu | Thành phần ASL | Ý nghĩa trên sơ đồ |
| :--- | :--- | :--- |
| **Hình tròn** | `StartAt`, `Succeed`, `Fail` | Điểm bắt đầu (`Start`) và các trạng thái kết thúc phiên thực thi (`WorkflowSucceeded`, `SystemErrorFail`). |
| **Hình chữ nhật nét liền** | `Wait`, `Task`, `Pass` | Các bước xử lý tuần tự: tạm dừng chờ, gọi dịch vụ bên ngoài hoặc chuẩn hóa gói tin JSON. |
| **Khung chữ nhật nét đứt** | `Parallel` | Khối chạy song song nhiều nhánh độc lập (`UpdateDatabaseTask` và `NotifyEmployeeTask`). |
| **Hình thoi** | `Choice` | Điểm kiểm tra điều kiện và rẽ nhánh dựa trên quyết định phê duyệt (`APPROVED` hoặc `REJECTED`). |
| **Đường nối nét liền (Đen / Đỏ)** | `Next` (Luồng chuyển tiếp) | Chuyển tiếp trạng thái bình thường khi thực thi xong bước hiện tại (màu đen cho luồng chính, màu đỏ từ `MarkErrorStatus` sang `SystemErrorFail`). |
| **Đường nối nét đứt (Cam)** | `Catch` (`States.Timeout`) | Bắt ngoại lệ khi hết thời gian chờ phản hồi từ quản lý, chuyển sang nhánh `PrepareOverdue`. |
| **Đường nối nét đứt (Đỏ)** | `Catch` (`States.ALL`), `Default` | Chuyển hướng về nhánh xử lý lỗi (`MarkErrorStatus` → `SystemErrorFail`) khi gặp lỗi kỹ thuật hoặc dữ liệu không khớp điều kiện. |


Chi tiết cấu hình và điều hướng của từng khối trạng thái được đặc tả trong bảng sau:

| STT | Tên State | Loại State (ASL) | Thành phần tương tác | Chức năng và điều hướng tiếp theo |
| :--- | :--- | :--- | :--- | :--- |
| **1** | `WaitBeforeNotify` | `Wait` | Bộ đếm Step Functions | Tạm dừng 5s (`Seconds: 5`) sau khi tiếp nhận đơn, tạo khoảng nghỉ ngắn trước khi gửi email phê duyệt cho quản lý → Chuyển sang `SendApprovalEmail`. |
| **2** | `SendApprovalEmail` | `Task` (`.waitForTaskToken`, `TimeoutSecondsPath`, `Retry`, `Catch`) | `SendApprovalEmailFunction` → SNS `ManagerApprovalTopic` | Truyền `$$.Task.Token` và thông tin đơn sang Lambda để lưu token và gửi email cho quản lý, sau đó tạm dừng tiến trình với thời gian chờ đọc từ `$.timeoutSeconds` (`300s` demo duyệt/từ chối; `60s` demo quá hạn; `86400s` thiết kế thực tế):<br>• **Retry:** Tối đa 3 lần với các lỗi tạm thời của Lambda (`Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException`, `Lambda.TooManyRequestsException` — không áp dụng cho `States.Timeout`).<br>• **Phản hồi hợp lệ:** Nhận `SendTaskSuccess` (lưu vào `$.approvalResult`) → Sang `CheckDecision`.<br>• **Catch #1 (`States.Timeout`):** Bắt riêng lỗi quá hạn duyệt, lưu vào `$.errorInfo` → Sang `PrepareOverdue`.<br>• **Catch #2 (`States.ALL`):** Bắt mọi lỗi hệ thống/hạ tầng còn lại sau khi `Retry` thất bại, lưu vào `$.errorInfo` → Sang `MarkErrorStatus`. |
| **3** | `CheckDecision` | `Choice` | Dữ liệu `$.approvalResult.decision` | Kiểm tra quyết định phê duyệt:<br>• `== "APPROVED"` → Sang `PrepareApproved`.<br>• `== "REJECTED"` → Sang `PrepareRejected`.<br>• `Default` (giá trị không hợp lệ) → Sang `MarkErrorStatus`. |
| **4a** | `PrepareApproved` | `Pass` | Dữ liệu JSON nội bộ | Chuẩn hóa gói tin đầu ra với `status = "APPROVED"`, giữ nguyên `reviewerNote` và `updatedAt` từ `$.approvalResult` → Sang `FinalizeRequest`. |
| **4b** | `PrepareRejected` | `Pass` | Dữ liệu JSON nội bộ | Chuẩn hóa gói tin đầu ra với `status = "REJECTED"`, giữ nguyên `reviewerNote` và `updatedAt` từ `$.approvalResult` → Sang `FinalizeRequest`. |
| **4c** | `PrepareOverdue` | `Pass` | Dữ liệu JSON nội bộ | Chuẩn hóa gói tin đầu ra với `status = "OVERDUE"`, gán `reviewerNote = "Don nghi phep qua han phe duyet theo quy dinh"` và `updatedAt = $$.State.EnteredTime` → Sang `FinalizeRequest`. |
| **5** | `FinalizeRequest` | `Parallel` (`Retry`, `Catch`) | `UpdateLeaveStatusFunction` & SNS `EmployeeNotificationTopic` | Chạy đồng thời 2 nhánh độc lập:<br>• Nhánh 1 (`UpdateDatabaseTask`): Gọi `UpdateLeaveStatusFunction` cập nhật `status`, `reviewerNote`, `updatedAt`, xóa rỗng `taskToken`.<br>• Nhánh 2 (`NotifyEmployeeTask`): Gọi `sns:publish` gửi kết quả tới `EmployeeNotificationTopic` (quyền `LabRole`).<br>• Hoàn tất cả 2 nhánh → Sang `WorkflowSucceeded`.<br>• Lỗi `States.ALL` (sau khi `Retry` tối đa 3 lần) → Sang `MarkErrorStatus`. |
| **6** | `WorkflowSucceeded` | `Succeed` | State Machine nội bộ | Đánh dấu phiên thực thi hoàn tất thành công. |
| **7** | `MarkErrorStatus` | `Task` (`Catch`) | `UpdateLeaveStatusFunction` → DynamoDB `LeaveRequests` | Gọi `UpdateLeaveStatusFunction` đặt `status = ERROR`, xóa rỗng `taskToken`, ghi `reviewerNote` (chỉ cập nhật khi đơn còn `PENDING`, không gửi email) → Sang `SystemErrorFail`.<br>• Nếu chính bước này gặp lỗi (`Catch States.ALL`) → Chuyển thẳng sang `SystemErrorFail`. |
| **8** | `SystemErrorFail` | `Fail` | State Machine nội bộ | Dừng phiên thực thi và ghi nhận thất bại (`Error`, `Cause`) sau khi trạng thái `ERROR` đã được cập nhật. |

---
### 2.2. Kịch bản luân chuyển chi tiết (3 kịch bản)

Mọi phiên thực thi đều đi qua `WaitBeforeNotify` (tạm dừng 5s) → `SendApprovalEmail` (lưu `$$.Task.Token`, gửi email quản lý và chờ phản hồi), sau đó rẽ nhánh theo 1 trong 3 kịch bản chính dưới đây (nếu phát sinh lỗi kỹ thuật sẽ chuyển sang `MarkErrorStatus` → `SystemErrorFail`):

1. **Kịch bản 1 — Phê duyệt thành công (`Approve`):**

**Điều kiện kích hoạt:** Trong thời hạn chờ cấu hình tại `$.timeoutSeconds`, quản lý bấm liên kết Approve trên email, API Gateway gọi `ProcessApprovalCallbackFunction` và gửi `SendTaskSuccess` kèm `{ "decision": "APPROVED", "reviewerNote": "...", "updatedAt": "..." }` về Step Functions.

**Luồng đi qua các State:** `SendApprovalEmail` (lưu kết quả vào `$.approvalResult`) → `CheckDecision` (khớp nhánh `== "APPROVED"`) → `PrepareApproved` (chuẩn hóa `status = "APPROVED"`) → `FinalizeRequest` (chạy song song `UpdateDatabaseTask` cập nhật DynamoDB + xóa rỗng `taskToken`, và `NotifyEmployeeTask` gửi SNS báo kết quả) → `WorkflowSucceeded`.

2. **Kịch bản 2 — Từ chối đơn (`Reject`):**

**Điều kiện kích hoạt:** Trong thời hạn chờ cấu hình tại `$.timeoutSeconds`, quản lý bấm liên kết Reject trên email, hệ thống gửi `SendTaskSuccess` kèm `{ "decision": "REJECTED", "reviewerNote": "...", "updatedAt": "..." }` về Step Functions.

**Luồng đi qua các State:** `SendApprovalEmail` (lưu kết quả vào `$.approvalResult`) → `CheckDecision` (khớp nhánh `== "REJECTED"`) → `PrepareRejected` (chuẩn hóa `status = "REJECTED"`) → `FinalizeRequest` (cập nhật DynamoDB + xóa rỗng `taskToken` và gửi SNS thông báo từ chối) → `WorkflowSucceeded`.

3. **Kịch bản 3 — Quá hạn phê duyệt (`Overdue`):**

**Điều kiện kích hoạt:** Hết thời gian chờ đọc từ `$.timeoutSeconds` (cấu hình qua `TimeoutSecondsPath` trên `SendApprovalEmail`) nhưng quản lý chưa phản hồi, Step Functions tự động phát sinh ngoại lệ `States.Timeout`.

**Luồng đi qua các State:** `SendApprovalEmail` (khối `Catch` bắt `States.Timeout` ở vị trí ưu tiên đầu tiên, lưu chi tiết vào `$.errorInfo`) → `PrepareOverdue` (gán `status = "OVERDUE"`, `reviewerNote = "Don nghi phep qua han phe duyet theo quy dinh"`, `updatedAt = $$.State.EnteredTime`) → `FinalizeRequest` (cập nhật trạng thái quá hạn lên DynamoDB + xóa rỗng `taskToken` và gửi SNS thông báo cho nhân viên) → `WorkflowSucceeded`.

---

### 2.3. Chính sách xử lý lỗi (`Retry` và `Catch`)

#### 2.3.1. Cấu hình `Retry`

Áp dụng tại `SendApprovalEmail` (lỗi `Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException`, `Lambda.TooManyRequestsException`) và tại `FinalizeRequest` (các lỗi trên cùng `States.TaskFailed`) với cấu hình thử lại tối đa 3 lần (`MaxAttempts: 3`), giãn cách tăng dần (`IntervalSeconds: 2`, `BackoffRate: 2.0`). Tuyệt đối không đưa `States.Timeout` vào khối `Retry` của `SendApprovalEmail` để tránh gửi lặp email nhắc duyệt sau khi đơn đã hết hạn. Khi `FinalizeRequest` được thử lại, cả hai nhánh song song chạy lại; vì vậy `UpdateLeaveStatusFunction` phải ghi lặp an toàn, và nhóm chấp nhận khả năng nhân viên nhận email thông báo trùng.

**Chống duyệt trùng:** `ProcessApprovalCallbackFunction` dùng `ConditionExpression` (`status = PENDING AND taskToken = :token`) ngay tại `UpdateItem` để khóa đơn ngay lần bấm đầu tiên, lượt bấm sau nhận mã `409` (xem bảng mã HTTP ở mục 1.2).

#### 2.3.2. Cấu hình `Catch`

Tại `SendApprovalEmail`, mảng `Catch` sắp xếp theo thứ tự ưu tiên: 

1. `States.Timeout` → lưu `$.errorInfo`, chuyển sang `PrepareOverdue`.
2. `States.ALL` → lưu `$.errorInfo`, chuyển sang `MarkErrorStatus`. 

Tại `FinalizeRequest`, `Catch States.ALL` chuyển sang `MarkErrorStatus` khi một trong hai nhánh song song lỗi không thể phục hồi sau `Retry`. Tại `MarkErrorStatus`, `Catch States.ALL` chuyển thẳng sang `SystemErrorFail`.

**Quyết định thiết kế:** Nhánh lỗi hệ thống chỉ cập nhật `status = ERROR` trên DynamoDB (khi đơn còn `PENDING`) để tránh đơn kẹt ở `PENDING`, không gửi email thông báo kết quả cho nhân viên.

#### 2.3.3. Lưu ý quyền thực thi (`LabRole`)

Nhánh 2 (`NotifyEmployeeTask`) trong khối `Parallel` gọi trực tiếp API `arn:aws:states:::sns:publish` bằng quyền của `LabRole`. Nhóm cần kiểm tra xác nhận `LabRole` có sẵn quyền `sns:Publish` trên IAM Console trước khi triển khai.

## 3. Thiết kế dịch vụ thông báo (Amazon SNS)

Dựa trên phân tích lựa chọn Standard Topic (giao thức `Email` — luồng A2P) của nhóm tại mục 2.2.3 trong [1-services-research.md](./1-services-research.md), hệ thống triển khai cụ thể hai kênh thông báo trên vùng `us-east-1` nhằm tách biệt luồng yêu cầu phê duyệt và luồng thông báo kết quả.

### 3.1. Danh sách SNS Topics

| Tên Topic | Loại Topic | Mô hình và Giao thức | Bên phát tin (Publisher) | Bên nhận tin (Subscriber) | Mục đích sử dụng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ManagerApprovalTopic` | Standard | A2P (`Email`) | `SendApprovalEmailFunction` (AWS Lambda) | Quản lý (Manager) | Gửi thông tin chi tiết đơn nghỉ phép kèm liên kết phê duyệt gắn `taskToken`. |
| `EmployeeNotificationTopic` | Standard | A2P (`Email`) | `LeaveApprovalWorkflow` (Step Functions — nhánh `NotifyEmployeeTask`) | Nhân viên (Employee) | Thông báo trạng thái xử lý cuối cùng của đơn (`APPROVED`, `REJECTED` hoặc `OVERDUE`). |

### 3.2. Mẫu nội dung thông điệp

Tham số `Subject` và `Message` khi gọi `sns:Publish` được chuẩn hóa theo hai mẫu văn bản thuần dưới đây, đồng bộ trực tiếp với các trường dữ liệu trong Gói JSON 3 , 5 tại mục 4.3 và 4.5 ở [docs/data-schema.md](../../docs/data-schema.md):

**1. Email yêu cầu phê duyệt (`ManagerApprovalTopic`)**

**Subject:** `[Leave Approval] Yeu cau duyet don nghi phep - <requestId>`

**Message:**
  ```text
  Xin chao Quan ly,

  Ban co mot yeu cau nghi phep moi can phe duyet:
  - Ma don: <requestId>
  - Nhan vien: <employeeName>
  - Loai nghi phep: <leaveType>
  - Thoi gian nghi: Tu <startDate> den <endDate>
  - Ly do: <reason>

  Vui long chon mot trong hai lien ket ben duoi de xu ly (hieu luc trong thoi han quy dinh):
  - PHE DUYET (Approve): https://<api-id>.execute-api.us-east-1.amazonaws.com/prod/decision?requestId=<requestId>&decision=APPROVED&taskToken=<urlEncodedTaskToken>
  - TU CHOI (Reject): https://<api-id>.execute-api.us-east-1.amazonaws.com/prod/decision?requestId=<requestId>&decision=REJECTED&taskToken=<urlEncodedTaskToken>
  ```

---

**2. Email thông báo kết quả (`EmployeeNotificationTopic`)**

**Subject:** `[Leave Result] Ket qua don nghi phep <requestId>: <status>`

**Message:**
  ```text
  Xin chao <employeeName>,

  Don nghi phep cua ban da duoc cap nhat trang thai:
  - Ma don: <requestId>
  - Trang thai cuoi cung: <status>
  - Ghi chu: <reviewerNote>
  - Thoi gian cap nhat: <updatedAt>
  ```

### 3.3. Cơ chế tích hợp kỹ thuật và lưu ý vận hành

**Tích hợp từ Lambda (`ManagerApprovalTopic`):** Hàm `SendApprovalEmailFunction` (Python `boto3`) lưu `taskToken` vào bảng DynamoDB `LeaveRequests`, mã hóa URL (`urllib.parse.quote`) cho `taskToken` rồi gắn vào hai đường dẫn duyệt đơn trước khi gọi `sns:Publish`.

**Tích hợp trực tiếp từ Step Functions (`EmployeeNotificationTopic`):** Tại nhánh `NotifyEmployeeTask` trong khối `Parallel` (`FinalizeRequest`), State Machine gọi trực tiếp dịch vụ thông qua `arn:aws:states:::sns:publish` mà không cần thêm hàm Lambda trung gian.

**Phân quyền IAM (`LabRole`):** Cả `SendApprovalEmailFunction` và `LeaveApprovalWorkflow` đều sử dụng chung vai trò `LabRole` có cấp quyền `sns:Publish` tới ARN của hai Topic trên.

**Xác nhận đăng ký (Subscription Confirmation):** Khi đăng ký địa chỉ email của Quản lý và Nhân viên vào Topic, người nhận cần mở hộp thư và bấm vào liên kết xác nhận từ AWS để chuyển trạng thái từ Pending confirmation sang Confirmed trước khi hệ thống có thể gửi thông báo.

---

## 4. Phụ lục: Đặc tả mã định nghĩa State Machine (ASL)

Dưới đây là cấu trúc định nghĩa trạng thái chuẩn Amazon States Language (`.asl.json`) được thiết kế đồng bộ với sơ đồ luồng `LeaveApprovalWorkflow` (các giá trị placeholder `<..._ARN>` sẽ được gắn ARN thực tế và kiểm thử triển khai ở Tuần 2 tại thư mục [`week_2/`](../../week_2/)):

```json
{
  "Comment": "Leave Request Approval Workflow - ASL Specification",
  "StartAt": "WaitBeforeNotify",
  "States": {
    "WaitBeforeNotify": {
      "Type": "Wait",
      "Seconds": 5,
      "Next": "SendApprovalEmail"
    },
    "SendApprovalEmail": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke.waitForTaskToken",
      "TimeoutSecondsPath": "$.timeoutSeconds",
      "Parameters": {
        "FunctionName": "<SendApprovalEmailFunction_ARN>",
        "Payload": {
          "requestId.$": "$.requestId",
          "employeeName.$": "$.employeeName",
          "leaveType.$": "$.leaveType",
          "startDate.$": "$.startDate",
          "endDate.$": "$.endDate",
          "reason.$": "$.reason",
          "managerEmail.$": "$.managerEmail",
          "taskToken.$": "$$.Task.Token"
        }
      },
      "ResultPath": "$.approvalResult",
      "Retry": [
        {
          "ErrorEquals": [
            "Lambda.ServiceException",
            "Lambda.AWSLambdaException",
            "Lambda.SdkClientException",
            "Lambda.TooManyRequestsException"
          ],
          "IntervalSeconds": 2,
          "MaxAttempts": 3,
          "BackoffRate": 2
        }
      ],
      "Catch": [
        {
          "ErrorEquals": [
            "States.Timeout"
          ],
          "ResultPath": "$.errorInfo",
          "Next": "PrepareOverdue"
        },
        {
          "ErrorEquals": [
            "States.ALL"
          ],
          "ResultPath": "$.errorInfo",
          "Next": "MarkErrorStatus"
        }
      ],
      "Next": "CheckDecision"
    },
    "CheckDecision": {
      "Type": "Choice",
      "Choices": [
        {
          "Variable": "$.approvalResult.decision",
          "StringEquals": "APPROVED",
          "Next": "PrepareApproved"
        },
        {
          "Variable": "$.approvalResult.decision",
          "StringEquals": "REJECTED",
          "Next": "PrepareRejected"
        }
      ],
      "Default": "MarkErrorStatus"
    },
    "PrepareApproved": {
      "Type": "Pass",
      "Parameters": {
        "requestId.$": "$.requestId",
        "employeeId.$": "$.employeeId",
        "employeeName.$": "$.employeeName",
        "employeeEmail.$": "$.employeeEmail",
        "status": "APPROVED",
        "reviewerNote.$": "$.approvalResult.reviewerNote",
        "updatedAt.$": "$.approvalResult.updatedAt"
      },
      "Next": "FinalizeRequest"
    },
    "PrepareRejected": {
      "Type": "Pass",
      "Parameters": {
        "requestId.$": "$.requestId",
        "employeeId.$": "$.employeeId",
        "employeeName.$": "$.employeeName",
        "employeeEmail.$": "$.employeeEmail",
        "status": "REJECTED",
        "reviewerNote.$": "$.approvalResult.reviewerNote",
        "updatedAt.$": "$.approvalResult.updatedAt"
      },
      "Next": "FinalizeRequest"
    },
    "PrepareOverdue": {
      "Type": "Pass",
      "Parameters": {
        "requestId.$": "$.requestId",
        "employeeId.$": "$.employeeId",
        "employeeName.$": "$.employeeName",
        "employeeEmail.$": "$.employeeEmail",
        "status": "OVERDUE",
        "reviewerNote": "Don nghi phep qua han phe duyet theo quy dinh",
        "updatedAt.$": "$$.State.EnteredTime"
      },
      "Next": "FinalizeRequest"
    },
    "FinalizeRequest": {
      "Type": "Parallel",
      "Branches": [
        {
          "StartAt": "UpdateDatabaseTask",
          "States": {
            "UpdateDatabaseTask": {
              "Type": "Task",
              "Resource": "arn:aws:states:::lambda:invoke",
              "Parameters": {
                "FunctionName": "<UpdateLeaveStatusFunction_ARN>",
                "Payload.$": "$"
              },
              "ResultPath": null,
              "End": true
            }
          }
        },
        {
          "StartAt": "NotifyEmployeeTask",
          "States": {
            "NotifyEmployeeTask": {
              "Type": "Task",
              "Resource": "arn:aws:states:::sns:publish",
              "Parameters": {
                "TopicArn": "<EmployeeNotificationTopic_ARN>",
                "Subject.$": "States.Format('[Leave Result] Ket qua don nghi phep {}: {}', $.requestId, $.status)",
                "Message.$": "States.Format('Xin chao {},\n\nDon nghi phep cua ban da duoc cap nhat trang thai:\n- Ma don: {}\n- Trang thai cuoi cung: {}\n- Ghi chu: {}\n- Thoi gian cap nhat: {}', $.employeeName, $.requestId, $.status, $.reviewerNote, $.updatedAt)"
              },
              "ResultPath": null,
              "End": true
            }
          }
        }
      ],
      "Retry": [
        {
          "ErrorEquals": [
            "Lambda.ServiceException",
            "Lambda.AWSLambdaException",
            "Lambda.SdkClientException",
            "Lambda.TooManyRequestsException",
            "States.TaskFailed"
          ],
          "IntervalSeconds": 2,
          "MaxAttempts": 3,
          "BackoffRate": 2
        }
      ],
      "Catch": [
        {
          "ErrorEquals": [
            "States.ALL"
          ],
          "ResultPath": "$.errorInfo",
          "Next": "MarkErrorStatus"
        }
      ],
      "Next": "WorkflowSucceeded"
    },
    "MarkErrorStatus": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": {
        "FunctionName": "<UpdateLeaveStatusFunction_ARN>",
        "Payload": {
          "requestId.$": "$.requestId",
          "status": "ERROR",
          "reviewerNote": "He thong gap su co ky thuat khi xu ly don",
          "updatedAt.$": "$$.State.EnteredTime"
        }
      },
      "ResultPath": null,
      "Catch": [
        {
          "ErrorEquals": [
            "States.ALL"
          ],
          "Next": "SystemErrorFail"
        }
      ],
      "Next": "SystemErrorFail"
    },
    "WorkflowSucceeded": {
      "Type": "Succeed"
    },
    "SystemErrorFail": {
      "Type": "Fail",
      "Error": "SystemExecutionError",
      "Cause": "Unrecoverable error during leave approval workflow"
    }
  }
}
```

**Ghi chú phụ lục:**

1. **Dữ liệu đầu vào:** State Machine tiếp nhận đầu vào là Gói JSON 2 (bao gồm trường `timeoutSeconds` phục vụ cấu hình `TimeoutSecondsPath` tại trạng thái `SendApprovalEmail`).
2. **Định dạng thông điệp SNS:** Trường Message trong nhánh NotifyEmployeeTask sử dụng hàm dựng sẵn States.Format kèm ký tự xuống dòng (\n). Trường hợp trình nhận email không hiển thị đúng định dạng xuống dòng khi triển khai thực tế, hệ thống sẽ chuyển sang tuần tự hóa trực tiếp gói tin bằng States.JsonToString($) (và cập nhật tương ứng mẫu thông điệp ở Mục 3.2).
3. **Phân tách trách nhiệm cập nhật lỗi:** Tại trạng thái `MarkErrorStatus`, ràng buộc nghiệp vụ "chỉ cập nhật trạng thái `ERROR` khi bản ghi hiện tại đang ở trạng thái `PENDING`" được thực thi thông qua điều kiện cập nhật trong mã nguồn của `UpdateLeaveStatusFunction` (DynamoDB `ConditionExpression`), không cấu hình trực tiếp trong định nghĩa ASL.
