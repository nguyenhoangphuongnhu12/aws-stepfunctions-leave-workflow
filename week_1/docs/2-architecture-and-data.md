# Thiết kế kiến trúc hệ thống và Dữ liệu

**Ngày chuẩn bị:** 08/12/2026. Tài liệu này trình bày kiến trúc tổng thể, giao diện API, mô hình dữ liệu và đặc tả chi tiết luồng trạng thái bằng ngôn ngữ Amazon States Language (ASL) cho hệ thống phê duyệt đơn nghỉ phép tự động trên nền tảng AWS Serverless (`us-east-1`, `LabRole`). Toàn bộ tên tài nguyên, biến môi trường và cấu trúc gói tin JSON đều tuân thủ quy ước thống nhất tại [docs/data-schema.md](../../docs/data-schema.md).

**Nhóm thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`

---

## 1. Kiến trúc hệ thống, API và Mô hình dữ liệu
*(Phụ trách: Huỳnh Trương Tuyết Như — 24110041)*


## 2. Thiết kế đặc tả chi tiết luồng trạng thái ASL (`LeaveApprovalWorkflow`)

### 2.1. Tổng quan State Machine và bảng các trạng thái (States)

Trong mục 2.1.3 tại [1-services-research.md](./1-services-research.md), nhóm đã lựa chọn áp dụng `Standard Workflow` cho State Machine `LeaveApprovalWorkflow`, bao gồm các khối trạng thái chính sau:

| STT | Tên State | Loại khối ASL | Thành phần tương tác | Chức năng và điều hướng tiếp theo |
| :--- | :--- | :--- | :--- | :--- |
| **1** | `WaitBeforeNotify` | `Wait` | Bộ đếm Step Functions | Tạm dừng 5s (`Seconds: 5`) để đảm bảo bản ghi `PENDING` do `SubmitLeaveFunction` ghi vào DynamoDB đã nhất quán → Chuyển sang `SendApprovalEmail`. |
| **2** | `SendApprovalEmail` | `Task` (`.waitForTaskToken` + `TimeoutSeconds`, `Retry`, `Catch`) | `SendApprovalEmailFunction` → SNS `ManagerApprovalTopic` | Truyền `$$.Task.Token` và thông tin đơn sang Lambda để lưu token và gửi email cho quản lý, sau đó tạm dừng tiến trình:<br>• **Retry:** Chỉ thử lại với lỗi tạm thời của Lambda (không áp dụng cho `States.Timeout`).<br>• Nhận `SendTaskSuccess` (lưu vào `$.approvalResult`) → Sang `CheckDecision`.<br>• Quá hạn (`States.Timeout`) → `Catch` bắt lỗi đầu tiên, lưu vào `$.errorInfo` → Sang `PrepareOverdue`.<br>• Lỗi kỹ thuật khác (`States.ALL`) → `Catch` bắt lỗi cuối cùng → Sang `SystemErrorFail`. |
| **3** | `CheckDecision` | `Choice` | Biến `$.approvalResult.decision` | Kiểm tra quyết định của quản lý:<br>• Nếu `== "APPROVED"` → Sang `PrepareApproved`.<br>• Nếu `== "REJECTED"` → Sang `PrepareRejected`.<br>• Giá trị khác → Sang `SystemErrorFail`. |
| **4a** | `PrepareApproved` | `Pass` | Dữ liệu JSON nội bộ | Chuẩn hóa gói tin đầu ra với `status = "APPROVED"`, giữ nguyên `reviewerNote` và `updatedAt` từ `$.approvalResult` → Sang `FinalizeRequest`. |
| **4b** | `PrepareRejected` | `Pass` | Dữ liệu JSON nội bộ | Chuẩn hóa gói tin đầu ra với `status = "REJECTED"`, giữ nguyên `reviewerNote` và `updatedAt` từ `$.approvalResult` → Sang `FinalizeRequest`. |
| **4c** | `PrepareOverdue` | `Pass` | Dữ liệu JSON nội bộ | Chuẩn hóa gói tin đầu ra với `status = "OVERDUE"`, gán `reviewerNote = "Don nghi phep qua han phe duyet theo quy dinh"` và `updatedAt = $$.State.EnteredTime` → Sang `FinalizeRequest`. |
| **5** | `FinalizeRequest` | `Parallel` (kèm `Retry`, `Catch`) | • **Nhánh 1:** `UpdateLeaveStatusFunction`<br>• **Nhánh 2:** SNS `sns:publish` (sử dụng quyền từ `LabRole`) → `EmployeeNotificationTopic` | Chạy song song 2 nhánh độc lập:<br>• **Nhánh 1 (`UpdateDatabaseTask`):** Cập nhật `status`, `reviewerNote`, `updatedAt` lên bảng `LeaveRequests` và xóa rỗng `taskToken = ""`.<br>• **Nhánh 2 (`NotifyEmployeeTask`):** Phát thông báo kết quả cuối cùng tới `EmployeeNotificationTopic`.<br>• Hoàn tất cả 2 nhánh → Sang `WorkflowSucceeded`.<br>• Gặp lỗi (`States.ALL`) → Sang `SystemErrorFail`. |
| **6** | `WorkflowSucceeded` | `Succeed` | — | Đánh dấu phiên thực thi hoàn thành thành công. |
| **7** | `SystemErrorFail` | `Fail` | — | Dừng phiên thực thi và ghi nhận thất bại khi xảy ra lỗi hệ thống sau khi đã thử lại (`Retry`). |

---
### 2.2. Kịch bản luân chuyển chi tiết (3 kịch bản bắt buộc)

Mọi phiên thực thi đều bắt đầu từ bước `WaitBeforeNotify` (chờ 5 giây để đảm bảo nhất quán dữ liệu trên DynamoDB) → `SendApprovalEmail` (lưu `$$.Task.Token`, gửi email cho quản lý và tạm dừng chờ phản hồi). Tùy theo hành động của quản lý, gói tin JSON sẽ rẽ nhánh theo 1 trong 3 kịch bản sau:

1. **Kịch bản 1 — Phê duyệt thành công (`Approve`):**
   * **Điều kiện kích hoạt:** Trong thời hạn `TimeoutSeconds`, quản lý bấm liên kết Approve trên email; API Gateway gọi `ProcessApprovalFunction` và gửi `SendTaskSuccess` kèm `{ "decision": "APPROVED", "reviewerNote": "...", "updatedAt": "..." }` về Step Functions.
   * **Luồng đi qua các State:** `SendApprovalEmail` (lưu kết quả vào `$.approvalResult`) → `CheckDecision` (khớp nhánh `== "APPROVED"`)* → `PrepareApproved` *(chuẩn hóa `status = "APPROVED"`) → `FinalizeRequest` (chạy song song `UpdateDatabaseTask` cập nhật DynamoDB + xóa rỗng `taskToken`, và `NotifyEmployeeTask` gửi SNS báo kết quả) → `WorkflowSucceeded`.

2. **Kịch bản 2 — Từ chối đơn (`Reject`):**
   * **Điều kiện kích hoạt:** Trong thời hạn `TimeoutSeconds`, quản lý bấm liên kết Reject trên email; hệ thống gửi `SendTaskSuccess` kèm `{ "decision": "REJECTED", "reviewerNote": "...", "updatedAt": "..." }` về Step Functions.
   * **Luồng đi qua các State:** `SendApprovalEmail` (lưu kết quả vào `$.approvalResult`) → `CheckDecision` (khớp nhánh `== "REJECTED"`) → `PrepareRejected` (chuẩn hóa `status = "REJECTED"`) → `FinalizeRequest` (cập nhật DynamoDB + xóa `taskToken` và gửi SNS thông báo từ chối) → `WorkflowSucceeded`.

3. **Kịch bản 3 — Quá hạn phê duyệt (`Overdue`):**
   * **Điều kiện kích hoạt:** Hết thời gian `TimeoutSeconds` cấu hình trên `SendApprovalEmail` nhưng quản lý chưa phản hồi; Step Functions tự động phát sinh ngoại lệ `States.Timeout`.
   * **Luồng đi qua các State:** `SendApprovalEmail` (khối `Catch` bắt `States.Timeout` ở vị trí ưu tiên đầu tiên, lưu chi tiết vào `$.errorInfo`) → `PrepareOverdue` (gán `status = "OVERDUE"`, `reviewerNote = "Don nghi phep qua han phe duyet theo quy dinh"`, `updatedAt = $$.State.EnteredTime`) → `FinalizeRequest` (cập nhật trạng thái quá hạn lên DynamoDB + vô hiệu hóa `taskToken` và gửi SNS thông báo cho nhân viên) → `WorkflowSucceeded`.

---

### 2.3. Chính sách xử lý lỗi (`Retry` và `Catch`)

* **Cấu hình `Retry` (Thử lại tự động):** Áp dụng tại `SendApprovalEmail` (với các lỗi hạ tầng `Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException`) và tại `FinalizeRequest` (bao gồm thêm `States.TaskFailed`) với cấu hình thử lại tối đa 3 lần (`MaxAttempts: 3`), giãn cách tăng dần (`IntervalSeconds: 2`, `BackoffRate: 2.0`). Tuyệt đối không đưa `States.Timeout` vào khối `Retry` của `SendApprovalEmail` để tránh gửi lặp email nhắc duyệt sau khi đơn đã hết hạn.
* **Thứ tự bắt lỗi trong `Catch`:**
  * Tại state `SendApprovalEmail`, mảng `Catch` được sắp xếp theo thứ tự ưu tiên từ trên xuống dưới:
    1. Bắt `States.Timeout` ở vị trí đầu tiên → lưu thông tin vào `$.errorInfo` và chuyển hướng sang `PrepareOverdue`.
    2. Bắt `States.ALL` ở vị trí cuối cùng → lưu thông tin vào `$.errorInfo` và chuyển hướng sang `SystemErrorFail` đối với mọi lỗi kỹ thuật khác.
  * Tại state `FinalizeRequest`, khối `Catch` bắt `States.ALL` để chuyển hướng sang `SystemErrorFail` nếu một trong hai nhánh song song gặp lỗi không thể phục hồi sau khi đã `Retry`.
* **Lưu ý quyền thực thi (`LabRole`):** Nhánh 2 (`NotifyEmployeeTask`) trong khối `Parallel` gọi trực tiếp API `arn:aws:states:::sns:publish` bằng quyền của `LabRole`. Nhóm cần kiểm tra xác nhận `LabRole` có sẵn quyền `sns:Publish` trên IAM Console trước khi triển khai.

