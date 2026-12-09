# Phân công và nhật ký công việc — Tuần 1

**Đề tài:** Hệ thống phê duyệt đơn nghỉ phép tự động theo kiến trúc Serverless trên AWS (`LeaveWorkflow`)  
**Thành viên nhóm:**
- **Huỳnh Trương Tuyết Như** — MSSV: `24110041`
- **Nguyễn Hoàng Phương Như** — MSSV: `24110042`

**Thời gian thực hiện:** 07/12/2026 – 09/12/2026 (Múi giờ Việt Nam `UTC+07:00`).  
Tài liệu tổng hợp phân công nhiệm vụ, các mốc thực hiện thực tế trên AWS/Git và thời lượng nhóm đã ghi nhận trong Tuần 1.

---

## 1. Phân công nhiệm vụ

| Nhóm việc | Người phụ trách | Nội dung thực hiện và xác nhận | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Nghiên cứu dịch vụ tiếp nhận, lưu trữ & phân quyền** | Huỳnh Trương Tuyết Như (`24110041`) | Đọc tài liệu AWS; phân tích đặc tính kỹ thuật và thông số áp dụng cho **DynamoDB, Lambda, API Gateway, IAM**. | [Nghiên cứu dịch vụ — Mục 1](./docs/1-services-research.md) |
| **Nghiên cứu dịch vụ điều phối & thông báo** | Nguyễn Hoàng Phương Như (`24110042`) | Tìm hiểu cơ chế hoạt động của **Step Functions** (`.waitForTaskToken`) và **Amazon SNS** (`Standard Topic`, A2P Email). | [Nghiên cứu dịch vụ — Mục 2](./docs/1-services-research.md) |
| **Thiết kế kiến trúc tổng thể & mô hình dữ liệu** | Nguyễn Hoàng Phương Như (`24110042`) | Xây dựng luồng xử lý phê duyệt/từ chối/quá hạn, định nghĩa trạng thái đơn và thiết kế lược đồ bảng DynamoDB. | [Thiết kế kiến trúc & dữ liệu](./docs/2-architecture-and-data.md) |
| **Khảo sát môi trường Lab & IAM `LabRole`** | Huỳnh Trương Tuyết Như (`24110041`) | Kiểm tra quyền hạn vai trò chuẩn `LabRole` trên AWS Academy Learner Lab, lưu trữ ARN và kiểm tra hạn mức Lambda (`400` concurrent executions). | [Ảnh kiểm tra LabRole](./evidence/01-iam-labrole.png) |
| **Khởi tạo hạ tầng thông báo Amazon SNS** | Cả nhóm (`24110041` & `24110042`) | Tạo 2 SNS Standard Topic (`ManagerApprovalTopic`, `EmployeeNotificationTopic`), gắn thẻ `Project`/`Owner` và xác nhận đăng ký 2 email thật của nhóm. | [Danh sách SNS Topics](./evidence/02-sns-topics.png), [Tag Topic Quản lý](./evidence/03-sns-manager-topic-tags.png), [Tag Topic Nhân viên](./evidence/04-sns-employee-topic-tags.png), [Subscriptions Confirmed](./evidence/05-sns-subscriptions-confirmed.png) |
| **Rà soát tài liệu & chuẩn hóa báo cáo Tuần 1** | Huỳnh Trương Tuyết Như (`24110041`) | Kiểm tra chéo nội dung tài liệu kỹ thuật, đối chiếu ảnh minh chứng, chuẩn hóa cấu trúc thư mục và hoàn thiện báo cáo tuần. | [Báo cáo tổng hợp Tuần 1](./README.md) |

---

## 2. Các mốc triển khai và lưu trữ tài liệu

Các mốc dưới đây được ghi nhận theo ngày thực hiện thực tế trên AWS Console (`us-east-1`) và lịch sử lưu trữ trên GitHub:

| Ngày | Hạng mục ghi nhận | Chi tiết thực hiện & nguồn đối chiếu |
| :--- | :--- | :--- |
| **07/12/2026** | Nghiên cứu lý thuyết 6 dịch vụ AWS | Hoàn thiện phân tích dịch vụ và chốt phương án chọn `Standard Workflow`, `Standard Topic`, `On-demand` trong [docs/1-services-research.md](./docs/1-services-research.md). |
| **08/12/2026** | Thiết kế kiến trúc & khảo sát tài khoản Lab | Chốt sơ đồ luồng xử lý và bảng dữ liệu trong [docs/2-architecture-and-data.md](./docs/2-architecture-and-data.md); kiểm tra `LabRole` và Service Quotas trên Learner Lab. |
| **09/12/2026** | Khởi tạo SNS Topics, gắn thẻ & xác nhận Email | Tạo thành công 2 Topic trên vùng `us-east-1` (Account `170159391325`), gắn đủ 2 cặp thẻ `Project: LeaveWorkflow` và `Owner: 24110041_24110042`; hoàn tất xác nhận trạng thái `Confirmed` cho cả 2 địa chỉ email của nhóm. |
| **09/12/2026** | Hoàn thiện hồ sơ & đẩy mã nguồn Tuần 1 lên Git | Rà soát toàn bộ ảnh chụp minh chứng trong thư mục `week_1/evidence/`, cập nhật [README.md](./README.md) và đẩy lên repository nhóm. |

---

## 3. Tổng hợp thời lượng thực hiện

| Thành viên | Tổng thời lượng Tuần 1 | Ghi chú phân bổ |
| :--- | :---: | :--- |
| **Huỳnh Trương Tuyết Như** — `24110041` | `10 giờ` | Không tách giờ chi tiết từng đầu việc nhỏ; tổng hợp theo thời gian làm việc thực tế trong tuần. |
| **Nguyễn Hoàng Phương Như** — `24110042` | `10 giờ` | Không tách giờ chi tiết từng đầu việc nhỏ; tổng hợp theo thời gian làm việc thực tế trong tuần. |

---

## 4. Phần có LLM/AI hỗ trợ

Trong quá trình thực hiện Tuần 1, nhóm có sử dụng công cụ AI (Gemini) để hỗ trợ tra cứu nhanh đặc tính kỹ thuật dịch vụ AWS, gợi ý cấu trúc tài liệu kiến trúc và rà soát định dạng Markdown cho báo cáo. Toàn bộ các thao tác khởi tạo tài nguyên trên AWS Console (`IAM`, `Amazon SNS`), gắn thẻ, xác nhận email đăng ký, chụp ảnh minh chứng và kiểm tra đối chiếu thông số thực tế đều do hai thành viên trong nhóm trực tiếp thực hiện và kiểm chứng.

---

## 5. Kế hoạch dự kiến cho Tuần 2

- Khởi tạo bảng **Amazon DynamoDB** (`LeaveRequests`) với khóa chính `requestId` ở chế độ `On-demand`.
- Triển khai bộ hàm **AWS Lambda** (Python `boto3`) xử lý tạo đơn, gửi email kèm `TaskToken`, tiếp nhận phản hồi duyệt và cập nhật trạng thái đơn.
- Xây dựng State Machine trên **AWS Step Functions** (ASL JSON) tích hợp `.waitForTaskToken` và nhánh xử lý quá hạn (`States.Timeout`).
- Cấu hình cổng **Amazon API Gateway** (`REST API` với `Lambda Proxy Integration`) và kiểm thử luồng hoạt động đầu-cuối (End-to-End).

---

[Trở về báo cáo Tuần 1](./README.md)
