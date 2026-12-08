# Quy ước chung và Lược đồ dữ liệu

Tài liệu quy định các thông số hạ tầng, quy tắc đặt tên tài nguyên dùng chung xuyên suốt 4 tuần triển khai, lược đồ bảng cơ sở dữ liệu Amazon DynamoDB và định dạng gói tin JSON luân chuyển giữa Amazon API Gateway, AWS Step Functions và các hàm AWS Lambda.

## 1. Thông tin nhóm và quy ước môi trường

### 1.1. Thành viên thực hiện 

1. **Huỳnh Trương Tuyết Như** — MSSV: `24110041`
2. **Nguyễn Hoàng Phương Như** — MSSV: `24110042`

### 1.2. Thông số môi trường, phân quyền và gắn thẻ (Tags)

Toàn bộ tài nguyên của đồ án được khởi tạo thống nhất trên môi trường thực hành AWS Academy Learner Lab theo bộ quy ước dưới đây:

| Hạng mục | Giá trị quy ước | Phạm vi và nguyên tắc áp dụng |
| :--- | :--- | :--- |
| **Môi trường triển khai** | AWS Academy Learner Lab | Tài khoản thực hành học phần Điện toán đám mây (`CLCO332779`) |
| **Vùng triển khai (Region)** | `us-east-1` (N. Virginia) | Bắt buộc đồng nhất trên tất cả dịch vụ để tránh lỗi gọi chéo vùng |
| **Vai trò thực thi (IAM Role)** | `LabRole` | Dùng chung cho toàn bộ hàm Lambda và Step Functions, không tự tạo Role mới |
| **Thẻ quản lý (Tags)** | `Project = LeaveWorkflow`<br>`Owner = 24110041_24110042` | Gắn bắt buộc cho mọi tài nguyên khởi tạo (DynamoDB, SNS, Lambda, Step Functions) |

## 2. Quy ước đặt tên tài nguyên và biến môi trường (Tuần 1 – Tuần 4)

### 2.1. Danh sách tên tài nguyên chuẩn trên AWS

| Dịch vụ AWS | Tên tài nguyên chuẩn | Trạng thái | Chức năng chính |
| :--- | :--- | :---: | :--- |
| **Amazon DynamoDB** | `LeaveRequests` | Triển khai Tuần 1 | Bảng lưu trữ thông tin và trạng thái đơn nghỉ phép |
| **Amazon SNS** | `ManagerApprovalTopic` | Triển khai Tuần 1 | Kênh gửi email yêu cầu phê duyệt kèm liên kết chứa `taskToken` |
| **Amazon SNS** | `EmployeeNotificationTopic` | Triển khai Tuần 1 | Kênh gửi email thông báo kết quả (`APPROVED` / `REJECTED` / `OVERDUE`) |
| **AWS Step Functions** | `LeaveApprovalWorkflow` | Kế hoạch Tuần 2 | State Machine (`Standard Workflow`) điều phối toàn bộ quy trình |
| **AWS Lambda** | `SubmitLeaveFunction` | Kế hoạch Tuần 2 | Nhận đơn từ API Gateway, lưu DynamoDB (`PENDING`) và gọi `StartExecution` |
| **AWS Lambda** | `SendApprovalEmailFunction` | Kế hoạch Tuần 2 | Lưu tạm `taskToken` vào DynamoDB và phát thông báo tới quản lý qua SNS |
| **AWS Lambda** | `ProcessApprovalCallbackFunction` | Kế hoạch Tuần 2 | Kiểm tra hợp lệ phản hồi từ quản lý và gọi `SendTaskSuccess` |
| **AWS Lambda** | `UpdateLeaveStatusFunction` | Kế hoạch Tuần 2 | Cập nhật trạng thái cuối cùng lên DynamoDB và xóa `taskToken` |
| **Amazon API Gateway** | `LeaveApprovalAPI` | Kế hoạch Tuần 2 | REST API mở 2 tuyến giao tiếp: `POST /leaves` và `GET /decision` |

### 2.2. Quy ước biến môi trường (Environment Variables) cho AWS Lambda

Khi triển khai mã nguồn Python (`boto3`) ở Tuần 2, các hàm Lambda đọc cấu hình thông qua tên biến môi trường thống nhất dưới đây thay vì gán cứng chuỗi ARN trong mã nguồn:

| Tên biến môi trường | Giá trị cấu hình (khi triển khai Tuần 2) | Thành phần sử dụng |
| :--- | :--- | :--- |
| `TABLE_NAME` | `LeaveRequests` | Tất cả 4 hàm Lambda |
| `MANAGER_TOPIC_ARN` | ARN của `ManagerApprovalTopic` *(tạo ở Tuần 1)* | `SendApprovalEmailFunction` |
| `EMPLOYEE_TOPIC_ARN` | ARN của `EmployeeNotificationTopic` *(tạo ở Tuần 1)* | Step Functions (`sns:publish`) |
| `STATE_MACHINE_ARN` | ARN của `LeaveApprovalWorkflow` *(tạo ở Tuần 2)* | `SubmitLeaveFunction` |
| `API_BASE_URL` | Invoke URL của `LeaveApprovalAPI` stage `prod` *(tạo ở Tuần 2)* | `SendApprovalEmailFunction` |

## 3. Lược đồ bảng Amazon DynamoDB (`LeaveRequests`)

* **Tên bảng:** `LeaveRequests`
* **Chế độ cấp phát năng lực (Capacity Mode):** `On-demand` (tự động co giãn tải đọc/ghi, tối ưu chi phí cho đồ án)
* **Khóa chính (Partition Key):** `requestId` (kiểu `String`) — không sử dụng Sort Key hay Global Secondary Index (GSI) để giữ thiết kế gọn nhẹ, truy vấn trực tiếp theo mã đơn qua `GetItem` và `UpdateItem`.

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
| `status` | `String` | Có | Trạng thái xử lý của đơn: `PENDING` (chờ duyệt), `APPROVED` (đã duyệt), `REJECTED` (từ chối), `OVERDUE` (quá hạn duyệt). |
| `taskToken` | `String` | Không | Mã token tạm thời do Step Functions cấp ở bước `.waitForTaskToken`. Được xóa rỗng (`""`) ngay sau khi đơn kết thúc để chống duyệt trùng. |
| `executionArn` | `String` | Có | ARN phiên thực thi của Step Functions để đối soát nhật ký chạy *(dữ liệu thực tế sinh ra khi chạy ở Tuần 2)*. |
| `reviewerNote` | `String` | Không | Ghi chú phản hồi của quản lý hoặc lý do quá hạn do hệ thống tự động điền. |
| `createdAt` | `String` | Có | Thời điểm khởi tạo đơn theo chuẩn ISO 8601 UTC (ví dụ: `2026-12-08T08:00:00Z`). |
| `updatedAt` | `String` | Có | Thời điểm cập nhật trạng thái gần nhất theo chuẩn ISO 8601 UTC. |

## 4. Cấu trúc gói tin JSON luân chuyển giữa các thành phần

### 4.1. Gửi đơn mới: Client → API Gateway (`POST /leaves`) → `SubmitLeaveFunction`

Phần `body` từ yêu cầu HTTP `POST` của nhân viên gửi lên hệ thống:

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

Hàm `SubmitLeaveFunction` kiểm tra dữ liệu hợp lệ, sinh `requestId`, gọi `StartExecution` trên `LeaveApprovalWorkflow` để lấy `executionArn`, sau đó ghi bản ghi trạng thái `PENDING` vào DynamoDB với cấu trúc dữ liệu truyền vào State Machine:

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
  "createdAt": "2026-12-08T08:00:00Z"
}
```

### 4.3. Gửi yêu cầu duyệt: Step Functions (`.waitForTaskToken`) → `SendApprovalEmailFunction`

Step Functions tạm dừng tiến trình (đặt `TimeoutSeconds` kiểm soát thời hạn duyệt) và truyền kèm mã `taskToken` sinh tự động sang hàm Lambda để lưu token vào DynamoDB và gửi email qua `ManagerApprovalTopic`:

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

Khi quản lý (**Nguyễn Hoàng Phương Như**) bấm vào liên kết `Approve` hoặc `Reject` trong email, API Gateway trích xuất tham số từ `queryStringParameters`:

```json
{
  "requestId": "REQ-20261208-A1B2",
  "decision": "APPROVED",
  "taskToken": "AAAAKgAAAAIAAAAAAAAAAbCdEfGhIjKlMnOpQrStUvWxYz..."
}
```

Hàm `ProcessApprovalCallbackFunction` kiểm tra đơn trong DynamoDB vẫn đang ở trạng thái `PENDING` và khớp `taskToken`, sau đó gọi API `SendTaskSuccess` trả kết quả về Step Functions (kết hợp `ResultPath: "$.approvalResult"` để giữ nguyên thông tin đơn gốc):

```json
{
  "decision": "APPROVED",
  "reviewerNote": "Nguyen Hoang Phuong Nhu da phe duyet qua email",
  "updatedAt": "2026-12-08T09:15:00Z"
}
```

### 4.5. Cập nhật trạng thái cuối: Step Functions (`Parallel`) → `UpdateLeaveStatusFunction` & SNS

* **Trường hợp `APPROVED` hoặc `REJECTED`:** Khối `Choice` định tuyến tới nhánh xử lý tương ứng, kích hoạt nhánh song song `Parallel` để gọi đồng thời `UpdateLeaveStatusFunction` (cập nhật DynamoDB và xóa `taskToken`) và gửi thông báo qua `EmployeeNotificationTopic`:

```json
{
  "requestId": "REQ-20261208-A1B2",
  "employeeName": "Huynh Truong Tuyet Nhu",
  "employeeEmail": "tuyetnhu.employee@example.com",
  "status": "APPROVED",
  "reviewerNote": "Nguyen Hoang Phuong Nhu da phe duyet qua email",
  "updatedAt": "2026-12-08T09:15:00Z"
}
```

* **Trường hợp quá hạn `OVERDUE` (`States.Timeout`):** Khi hết thời gian chờ ở bước `.waitForTaskToken`, khối `Catch` giữ lại dữ liệu gốc (qua `"ResultPath": "$.errorInfo"`) và chuyển sang trạng thái cập nhật trạng thái `OVERDUE` cùng lý do quá hạn *(ví dụ minh họa với đơn của thành viên Nguyễn Hoàng Phương Như)*:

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

## 5. Quy tắc minh chứng và bảo mật kho lưu trữ

* **Tiêu chuẩn ảnh minh chứng (`evidence/`):** Mọi ảnh chụp màn hình từ AWS Console phải hiển thị rõ **Account ID**, **Region (`us-east-1`)**, **đồng hồ ngày giờ trên thanh công cụ máy tính** và **tab Tags** đã gắn đủ 2 thẻ `Project = LeaveWorkflow` và `Owner = 24110041_24110042`.
* **Bảo mật thông tin:** Tuyệt đối không đưa khóa truy cập (`aws_access_key_id`, `aws_secret_access_key`, `aws_session_token`), mã `taskToken` thật hoặc thông tin đăng nhập lên GitHub; che mờ địa chỉ email cá nhân trên các ảnh chụp SNS công khai.
