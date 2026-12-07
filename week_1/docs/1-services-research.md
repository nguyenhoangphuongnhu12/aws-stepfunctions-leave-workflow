# Nghiên cứu kỹ thuật các dịch vụ AWS 

Tài liệu trình bày cơ sở lý thuyết, cơ chế vận hành và lựa chọn cấu hình cho nhóm dịch vụ tiếp nhận, xử lý và lưu trữ dữ liệu trong hệ thống **Leave Request Approval Workflow**.

---

## 1. Amazon DynamoDB

Amazon DynamoDB là dịch vụ cơ sở dữ liệu NoSQL dạng khóa-giá trị (Key-Value) và tài liệu (Document) được quản lý hoàn toàn (Fully Managed), đảm bảo độ trễ truy xuất ổn định ở mức mili-giây.

* **Thiết kế khóa phân vùng (Partition Key):**
  * DynamoDB sử dụng giá trị của **Partition Key** làm đầu vào cho hàm băm nội bộ để xác định phân vùng lưu trữ vật lý của từng bản ghi.
  * Trong bảng `LeaveRequests`, nhóm chọn thuộc tính `requestId` (`String`) làm Partition Key duy nhất và không sử dụng Sort Key. Mỗi đơn nghỉ phép có mã định danh riêng biệt nên hệ thống có thể đọc hoặc cập nhật trực tiếp từng đơn mà không cần quét toàn bộ bảng (`Scan`).
* **Chế độ cấp phát năng lực (On-demand Capacity Mode):**
  * Thay vì phải dự toán trước số đơn vị đọc/ghi mỗi giây như chế độ *Provisioned*, chế độ **On-demand** tự động điều chỉnh năng lực đáp ứng theo lưu lượng thực tế và chỉ tính phí trên từng yêu cầu đọc/ghi phát sinh.
  * Lựa chọn này phù hợp với đặc thù gửi đơn nghỉ phép rời rạc và tránh phát sinh chi phí nhàn rỗi trên tài khoản AWS Academy Learner Lab.
* **Các API thao tác dữ liệu sử dụng:**
  * `PutItem`: Tạo bản ghi đơn nghỉ phép mới với trạng thái `PENDING`.
  * `UpdateItem`: Ghi bổ sung `taskToken` khi bước vào trạng thái chờ duyệt và cập nhật trạng thái kết quả (`APPROVED`, `AUTO_APPROVED`, `REJECTED`, `OVERDUE`).
  * `GetItem`: Đọc chi tiết đơn theo `requestId` để tổng hợp nội dung email thông báo.

---

## 2. AWS Lambda

AWS Lambda là dịch vụ điện toán phi máy chủ (Serverless Compute) cho phép chạy mã nguồn theo sự kiện mà không cần khởi tạo hay quản trị máy chủ EC2.

* **Cơ chế thực thi hướng sự kiện (Event-driven):**
  * Hàm Lambda chỉ khởi chạy khi nhận được sự kiện từ API Gateway hoặc từ một bước `Task` của Step Functions, thực thi xong và giải phóng tài nguyên ngay lập tức.
  * Nhóm sử dụng ngôn ngữ **Python** kết hợp thư viện **Boto3 (AWS SDK for Python)** để giao tiếp với DynamoDB, SNS và Step Functions.
* **Phân tách chức năng thành 4 hàm độc lập:**
  1. `SubmitLeaveRequest`: Nhận dữ liệu đơn từ API Gateway, sinh `requestId`, lưu DynamoDB và gọi `StartExecution` kích hoạt Step Functions.
  2. `SendApprovalNotification`: Nhận `taskToken` từ Step Functions, tạo đường dẫn xác nhận (`approve` / `reject`) và gọi SNS gửi email tới quản lý.
  3. `HandleApprovalCallback`: Nhận yêu cầu xác nhận từ quản lý, bóc tách tham số và gọi `SendTaskSuccess` trả kết quả về Step Functions.
  4. `UpdateLeaveStatus`: Cập nhật trạng thái cuối cùng vào bảng `LeaveRequests` và kích hoạt gửi thông báo cho nhân viên.
* **Quản lý cấu hình và phân quyền:**
  * Toàn bộ hàm Lambda sử dụng vai trò thực thi **`LabRole`**, đồng thời lưu tên bảng DynamoDB và Topic ARN trong **Environment Variables** thay vì ghi cứng vào mã nguồn.

---

## 3. Amazon API Gateway

Amazon API Gateway đóng vai trò cổng tiếp nhận duy nhất cho mọi tương tác HTTP từ bên ngoài vào hệ thống Serverless.

* **Tiếp nhận HTTP Request và định tuyến:**
  * Sử dụng cơ chế **Lambda Proxy Integration** để chuyển toàn bộ thông tin yêu cầu HTTP (Header, Body, Query String) thành đối tượng `event` gửi sang Lambda.
  * Hệ thống thiết kế 2 tuyến đường (Routes) chính:
    * `POST /leave-requests`: Nhận JSON thông tin xin nghỉ phép từ Request Body và chuyển cho `SubmitLeaveRequest`.
    * `GET /leave-requests/callback`: Tiếp nhận lượt nhấp chuột xác nhận từ email quản lý và chuyển cho `HandleApprovalCallback`.
* **Bóc tách tham số truy vấn (Query Parameters):**
  * Khi quản lý bấm vào liên kết hành động trong email (ví dụ: `.../callback?action=approve&taskToken=...`), API Gateway tự động tách các tham số sau dấu `?` vào trường `event["queryStringParameters"]`.
  * Nhờ đó, hàm `HandleApprovalCallback` lấy được chính xác giá trị `action` và `taskToken` để phản hồi về Step Functions.

---

## 4. Dịch vụ hỗ trợ nền tảng (IAM `LabRole` & Amazon S3)

* **AWS IAM (`LabRole`):** Tuân thủ quy định của AWS Academy Learner Lab (không tự tạo IAM User/Role mới), toàn bộ dịch vụ thực thi đều gắn vai trò có sẵn `LabRole`.
* **Amazon S3:** Khởi tạo bucket riêng tư `leave-approval-artifacts-24110041` tại `us-east-1` (bật chặn truy cập công khai) để lưu trữ gói mã nguồn triển khai của các hàm Lambda.
