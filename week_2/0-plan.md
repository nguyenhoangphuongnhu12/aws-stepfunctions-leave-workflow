# Kế hoạch & Phân công công việc Tuần 2

* **Sinh viên thực hiện:**
  * **Huỳnh Trương Tuyết Như** — MSSV: `24110041`
  * **Nguyễn Hoàng Phương Như** — MSSV: `24110042`
* **Chủ đề:** Triển khai các tính năng cốt lõi trên AWS & Kiểm tra từng thành phần
* **Thời gian thực hiện:** 12/12/2026 – 17/12/2026 (Tổng: **10 giờ/sinh viên**, đáp ứng yêu cầu tối thiểu 8 giờ/tuần)
* **Quy chuẩn hạ tầng:** Vùng `us-east-1` (N. Virginia), sử dụng vai trò thực thi `LabRole`, gắn đủ 2 thẻ quản lý (`Project = LeaveWorkflow`, `Owner = 24110041_24110042`) cho mọi tài nguyên mới khởi tạo.

---

## 1. Bảng phân công chi tiết

| Giai đoạn & Nhiệm vụ | Huỳnh Trương Tuyết Như (`24110041`)<br>*(Data & API Gateway)* | Nguyễn Hoàng Phương Như (`24110042`)<br>*(Step Functions & Thông báo)* |
| :--- | :--- | :--- |
| **1. Lập trình & Deploy các hàm Lambda (Python `boto3`)**<br>*(4h/người: 12–13/12)* | Viết mã nguồn và triển khai 2 hàm Lambda (gắn `LabRole`, Tags và biến môi trường theo `docs/data-schema.md`, tạm điền `TEMP` cho `STATE_MACHINE_ARN`):<br>1. `SubmitLeaveFunction`: Kiểm tra dữ liệu đầu vào, sinh mã `requestId`, lưu trạng thái `PENDING` vào `LeaveRequests` (`PutItem` chống trùng mã) và gọi `StartExecution` kèm trường số nguyên `timeoutSeconds`.<br>2. `ProcessApprovalCallbackFunction`: Nhận `requestId`, `decision`, `taskToken` từ `GET /decision`, đối chiếu trạng thái `PENDING` và `taskToken` hợp lệ trong DynamoDB rồi gọi `SendTaskSuccess`. | Viết mã nguồn và triển khai 2 hàm Lambda (gắn `LabRole`, Tags và biến môi trường theo `docs/data-schema.md`, tạm điền `TEMP` cho `API_BASE_URL`):<br>1. `SendApprovalEmailFunction`: Nhận `taskToken` từ `.waitForTaskToken`, lưu tạm `taskToken` vào `LeaveRequests`, mã hóa URL (`urllib.parse.quote`) ghép liên kết duyệt từ `API_BASE_URL` và gửi qua SNS `ManagerApprovalTopic` (`MANAGER_TOPIC_ARN`).<br>2. `UpdateLeaveStatusFunction`: Cập nhật trạng thái cuối (`APPROVED` / `REJECTED` / `OVERDUE`), `reviewerNote`, `updatedAt` lên DynamoDB và xóa rỗng `taskToken` (`""`). |
| **2. Dựng API Gateway, Step Functions & Nối biến môi trường**<br>*(3h/người: 14–15/12)* | - Khởi tạo Amazon API Gateway (`REST API`, gắn Tags) mở 2 tuyến giao tiếp:<br>&nbsp;&nbsp;• `POST /leaves`: Tiếp nhận đơn mới và kết nối tới `SubmitLeaveFunction`.<br>&nbsp;&nbsp;• `GET /decision`: Tiếp nhận phản hồi phê duyệt từ email và kết nối tới `ProcessApprovalCallbackFunction`.<br>- Deploy API lấy `API_BASE_URL` thật cập nhật vào biến môi trường cho `SendApprovalEmailFunction`. | - Khởi tạo Step Functions State Machine (`LeaveApprovalWorkflow`, `Standard Workflow`, gắn `LabRole` & Tags) với định nghĩa ASL gồm: `WaitBeforeNotify` (`Wait` 5 giây), `SendApprovalEmail` (`.waitForTaskToken` + `"TimeoutSecondsPath": "$.timeoutSeconds"`), `CheckDecision` (`Choice`), `PrepareApproved`/`PrepareRejected`/`PrepareOverdue`, `FinalizeRequest` (`Parallel` gồm `UpdateLeaveStatusFunction` và `NotifyEmployeeTask` gọi trực tiếp `sns:publish` tới `EmployeeNotificationTopic`), cùng `Retry/Catch` bắt `States.Timeout`.<br>- Lấy `STATE_MACHINE_ARN` thật cập nhật vào biến môi trường cho `SubmitLeaveFunction`. |
| **3. Kiểm thử (Unit & E2E), Đẩy Git & Minh chứng**<br>*(3h/người: 16–17/12)* | - Kiểm thử độc lập 2 hàm Lambda và 2 tuyến API (`POST /leaves`, `GET /decision`) bằng Postman / curl.<br>- Phối hợp chạy kiểm thử tích hợp đầu-cuối (End-to-End) trên hộp thư thật.<br>- Cập nhật tên tài nguyên chính thức vào bảng 2.1 và biến môi trường vào bảng 2.2 của `docs/data-schema.md`.<br>- Đẩy mã nguồn 2 hàm Lambda lên Git, chụp ảnh minh chứng và cập nhật `worklog-week-2.md`. | - Kiểm thử độc lập 2 hàm Lambda và chạy thử khung State Machine `LeaveApprovalWorkflow` cho 3 kịch bản (`APPROVED`, `REJECTED`, `OVERDUE`).<br>- Phối hợp chạy kiểm thử tích hợp đầu-cuối (End-to-End) cho cả 3 kịch bản.<br>- Đẩy mã nguồn 2 hàm Lambda và file định nghĩa ASL (`.asl.json`) lên Git.<br>- Chụp ảnh minh chứng và cập nhật `worklog-week-2.md`. |

---

## 2. Danh sách minh chứng bắt buộc cuối Tuần 2

Mọi ảnh chụp màn hình trên AWS Console phải hiển thị rõ **Account ID**, **Region (`us-east-1`)** và **đồng hồ ngày giờ trên thanh taskbar máy tính** (tuyệt đối **che mờ `taskToken`** thật và địa chỉ email cá nhân nếu xuất hiện):

* Ảnh danh sách **4 hàm AWS Lambda** đã triển khai (hiển thị vai trò `LabRole`, biến môi trường `TABLE_NAME`, `MANAGER_TOPIC_ARN`, `STATE_MACHINE_ARN`, `API_BASE_URL` và tab **Tags**).
* Ảnh kết quả **Unit Test** từng hàm Lambda (trạng thái `Succeeded` kèm gói JSON đầu ra khớp `docs/data-schema.md`).
* Ảnh cấu hình **API Gateway** hiển thị rõ 2 tuyến `POST /leaves`, `GET /decision` và ảnh gọi thử thành công bằng **Postman / curl**.
* Ảnh giao diện **Step Functions `LeaveApprovalWorkflow`** (sơ đồ Workflow Studio, vai trò `LabRole`, tab **Tags**) và ảnh kết quả chạy thử nghiệm 3 kịch bản (`APPROVED`, `REJECTED`, `OVERDUE`).
* Ảnh minh chứng kiểm thử **End-to-End** trên hộp thư thật và bản ghi cập nhật tương ứng trong bảng DynamoDB `LeaveRequests` (đã xóa rỗng `taskToken`).
* Mã nguồn 4 hàm Lambda, file định nghĩa ASL (`.asl.json`), bảng tài nguyên cập nhật trong `docs/data-schema.md` và tệp `worklog-week-2.md` đã đẩy lên GitHub.

---

## 3. Ghi chú sử dụng công cụ AI hỗ trợ

* **Phạm vi hỗ trợ:** Nhóm sử dụng công cụ AI để tham khảo cú pháp Python `boto3` cho các hàm Lambda, cấu trúc JSON của Amazon States Language (ASL) và hỗ trợ gỡ lỗi tích hợp giữa API Gateway với Step Functions.
* **Cam kết triển khai:** Toàn bộ tài nguyên, mã nguồn và kịch bản kiểm thử đều được hai thành viên trực tiếp triển khai, chạy thử trên AWS Academy Learner Lab và nắm vững cơ chế hoạt động để giải thích trong buổi vấn đáp.
