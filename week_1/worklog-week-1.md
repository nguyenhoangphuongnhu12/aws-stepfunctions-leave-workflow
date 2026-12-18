# Phân công và nhật ký công việc - Tuần 1

**Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

**Thành viên nhóm:**
- Huỳnh Trương Tuyết Như - MSSV: `24110041` 
- Nguyễn Hoàng Phương Như - MSSV: `24110042` 

**Thời gian thực hiện:** 06/12/2026 - 10/12/2026 (Múi giờ Việt Nam `UTC+07:00`).  
**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (US East, N. Virginia).  
**Thẻ quản lý (Tags):** `Project = LeaveWorkflow` | `Owner = 24110041_24110042`.

---

## 1. Phân công nhiệm vụ Tuần 1

| Nhóm công việc | Người phụ trách | Nội dung thực hiện & xác nhận | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Nghiên cứu dịch vụ tiếp nhận, lưu trữ & phân quyền** | Huỳnh Trương Tuyết Như (`24110041`) | Phân tích lý thuyết và thông số áp dụng cho DynamoDB (`On-demand`), Lambda, API Gateway (`REST API`) và IAM (`LabRole`). | [Nghiên cứu dịch vụ — Mục 1](./docs/1-services-research.md) |
| **Nghiên cứu dịch vụ điều phối & thông báo** | Nguyễn Hoàng Phương Như (`24110042`) | Phân tích cơ chế Step Functions (`Standard Workflow`, `.waitForTaskToken`, `Choice`, `Wait`, `Parallel`, `Retry/Catch`) và Amazon SNS (`Standard Topic`). | [Nghiên cứu dịch vụ — Mục 2](./docs/1-services-research.md) |
| **Thiết kế kiến trúc, lược đồ dữ liệu & vẽ sơ đồ** | Cả nhóm (`24110041` & `24110042`) | Thống nhất quy ước `us-east-1`, Tags; Tuyết Như thiết kế lược đồ `LeaveRequests`, API/JSON ([`docs/data-schema.md`](../docs/data-schema.md)) và vẽ [`architecture-diagram.png`](./diagrams/architecture-diagram.png); Phương Như đặc tả luồng ASL, 2 kênh SNS và vẽ [`workflow-diagram.png`](./diagrams/workflow-diagram.png). | [Kiến trúc & dữ liệu](./docs/2-architecture-and-data.md), [Lược đồ dữ liệu](../docs/data-schema.md), [Architecture Diagram](./diagrams/architecture-diagram.png), [Workflow Diagram](./diagrams/workflow-diagram.png) |
| **Khởi tạo cơ sở dữ liệu DynamoDB & xác minh CloudShell** | Huỳnh Trương Tuyết Như (`24110041`) | Tạo bảng DynamoDB `LeaveRequests` (`requestId` String, `On-demand`), gắn đủ 2 thẻ quản lý và chạy lệnh AWS CLI trên CloudShell xác minh tài khoản `590183819064`, vùng `us-east-1` và cấu hình bảng. | [DynamoDB Overview](./evidence/dynamodb-leaverequests-overview.png), [DynamoDB Tags](./evidence/dynamodb-leaverequests-tags.png), [CloudShell Verification](./evidence/cloudshell-verification.png) |
| **Khảo sát IAM `LabRole` & khởi tạo Amazon SNS** | Nguyễn Hoàng Phương Như (`24110042`) | Kiểm tra quyền `LabRole` trên tài khoản `170159391325`, tạo 2 SNS Standard Topic (`ManagerApprovalTopic`, `EmployeeNotificationTopic`), gắn thẻ và xác nhận trạng thái `Confirmed` cho 2 email thật của nhóm. | [IAM LabRole](./evidence/iam-labrole.png), [SNS Topics](./evidence/sns-topics.png), [Tag Manager Topic](./evidence/manager-approval-topics-tags.png), [Tag Employee Topic](./evidence/employee-notification-topic-tags.png), [Subscriptions Confirmed](./evidence/sns-subscriptions-confirmed.png) |
| **Chuẩn hóa tài liệu, Git & báo cáo Tuần 1** | Cả nhóm (`24110041` & `24110042`) | Thiết lập cấu trúc repository, đẩy toàn bộ sơ đồ, 8 ảnh minh chứng, hoàn thiện bộ 3 tệp báo cáo Tuần 1 ([`docs/`](./docs/)), trang tổng quan [`README.md`](./README.md) và kế hoạch Tuần 2. | [Báo cáo Tuần 1 ([`docs/`](./docs/))](./docs/), [Tổng quan Tuần 1](./README.md), [Kế hoạch Tuần 2](../week_2/0-plan.md) |

---

## 2. Nhật ký chi tiết xây dựng nền tảng AWS (đối chiếu từ ảnh minh chứng ngày 09/12/2026)

Toàn bộ mốc thời gian dưới đây được ghi nhận chính xác theo **đồng hồ hệ thống (`UTC+07:00`)** và **mốc cập nhật/UTC trên AWS Console** hiển thị trực tiếp trong từng ảnh chụp tại [`week_1/evidence/`](./evidence/):

| Thời gian (`UTC+07:00`) | Thành viên & Account ID | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận trên AWS Console | Ảnh minh chứng |
| :--- | :--- | :--- | :--- | :--- |
| **09/12/2026**<br>`20:57 – 20:58` | Tuyết Như (`24110041`)<br>Account: `590183819064` | **Amazon DynamoDB**<br>`LeaveRequests` | Khởi tạo bảng `LeaveRequests` tại `us-east-1` (`Last updated: 20:57 UTC+07:00`, ảnh chụp lúc `20:58`): Partition key `requestId (String)`, Capacity mode `On-demand`, trạng thái `Active`, ARN `arn:aws:dynamodb:us-east-1:590183819064:table/LeaveRequests`. | [dynamodb-leaverequests-overview.png](./evidence/dynamodb-leaverequests-overview.png) |
| **09/12/2026**<br>`20:57 – 21:00` | Tuyết Như (`24110041`)<br>Account: `590183819064` | **Amazon DynamoDB**<br>`LeaveRequests` (Tags) | Kiểm tra tab cấu hình và xác nhận gắn đủ 2 thẻ (`Tags (2)`, `Last updated: 20:57`, ảnh chụp lúc `21:00`): `Project = LeaveWorkflow` và `Owner = 24110041_24110042`; Encryption mặc định `AWS-owned key`. | [dynamodb-leaverequests-tags.png](./evidence/dynamodb-leaverequests-tags.png) |
| **09/12/2026**<br>`21:02 – 21:03` | Tuyết Như (`24110041`)<br>Account: `590183819064` | **AWS CloudShell**<br>CLI Verification | Chạy bộ lệnh kiểm chứng lúc `14:02:09 UTC` (`21:02:09 UTC+07:00`, ảnh chụp lúc `21:03`): `date -u`, `aws sts get-caller-identity` (`Account: 590183819064`), `echo $AWS_REGION` (`us-east-1`), `aws dynamodb describe-table` (`ACTIVE`, `PAY_PER_REQUEST`, khóa `requestId` kiểu `HASH`). | [cloudshell-verification.png](./evidence/cloudshell-verification.png) |
| **09/12/2026**<br>`21:43` | Phương Như (`24110042`)<br>Account: `170159391325` | **AWS IAM**<br>`LabRole` | Kiểm tra vai trò có sẵn `LabRole` (`Creation date: 19:53 UTC+07:00`, ảnh chụp lúc `21:43`), xác nhận ARN `arn:aws:iam::170159391325:role/LabRole` và danh sách `Permissions policies (7)` (không tự tạo Role mới). | [iam-labrole.png](./evidence/iam-labrole.png) |
| **09/12/2026**<br>`21:52` | Phương Như (`24110042`)<br>Account: `170159391325` | **Amazon SNS**<br>Danh sách Topics | Khởi tạo thành công 2 kênh thông báo loại `Standard` tại `us-east-1` (ảnh chụp lúc `21:52`): `ManagerApprovalTopic` và `EmployeeNotificationTopic`. | [sns-topics.png](./evidence/sns-topics.png) |
| **09/12/2026**<br>`21:52` | Phương Như (`24110042`)<br>Account: `170159391325` | **Amazon SNS**<br>`ManagerApprovalTopic` (Tags) | Xác nhận thông số ARN `arn:aws:sns:us-east-1:170159391325:ManagerApprovalTopic` và tab `Tags (2)` (ảnh chụp bổ sung lúc `21:20` - 10/12/20206). | [manager-approval-topics-tags.png](./evidence/manager-approval-topics-tags.png) |
| **09/12/2026**<br>`21:52` | Phương Như (`24110042`)<br>Account: `170159391325` | **Amazon SNS**<br>`EmployeeNotificationTopic` (Tags) | Xác nhận thông số ARN `arn:aws:sns:us-east-1:170159391325:EmployeeNotificationTopic` và tab `Tags (2)`: `Project = LeaveWorkflow`, `Owner = 24110041_24110042` (ảnh chụp lúc `21:52`). | [employee-notification-topic-tags.png](./evidence/employee-notification-topic-tags.png) |
| **09/12/2026**<br>`22:10` | Phương Như (`24110042`)<br>Account: `170159391325` | **Amazon SNS**<br>Subscriptions | Hoàn tất đăng ký giao thức `EMAIL` cho cả 2 địa chỉ email thật của nhóm vào `ManagerApprovalTopic` và `EmployeeNotificationTopic`, xác nhận liên kết kích hoạt chuyển trạng thái `Confirmed` (ảnh chụp lúc `22:10`). | [sns-subscriptions-confirmed.png](./evidence/sns-subscriptions-confirmed.png) |

---

## 3. Các mốc tiến độ tổng thể trong Tuần 1

| Ngày | Hạng mục công việc | Kết quả ghi nhận |
| :--- | :--- | :--- |
| **06 – 09/12/2026** | Nghiên cứu lý thuyết 6 dịch vụ AWS | Hoàn thiện phân tích dịch vụ và chốt phương án `On-demand`, `REST API`, `Standard Workflow`, `Standard Topic` tại [1-services-research.md](./docs/1-services-research.md). |
| **08 – 09/12/2026** | Thiết kế kiến trúc & lược đồ dữ liệu | Chốt quy ước vùng `us-east-1`, Tags, bảng 15 thuộc tính `LeaveRequests`, 5 gói tin JSON và đặc tả ASL trong [docs/data-schema.md](../docs/data-schema.md) và [2-architecture-and-data.md](./docs/2-architecture-and-data.md). |
| **09/12/2026** | Vẽ sơ đồ kiến trúc & sơ đồ luồng | Hoàn thiện 2 sơ đồ [`architecture-diagram.png`](./diagrams/architecture-diagram.png) và [`workflow-diagram.png`](./diagrams/workflow-diagram.png) lưu tại [`week_1/diagrams/`](./diagrams/). |
| **09/12/2026** | Thiết lập hạ tầng nền tảng trên AWS | Hoàn tất khởi tạo DynamoDB `LeaveRequests` + CloudShell (`20:57 – 21:03`), khảo sát `LabRole` + khởi tạo 2 SNS Topics & xác nhận Subscriptions (`21:43 – 22:10`). |
| **10/12/2026** | Hoàn thiện hồ sơ & đồng bộ GitHub | Đối chiếu đủ 8 ảnh minh chứng, cập nhật [week_1/README.md](./README.md), hoàn thiện [`worklog-week-1.md`](./worklog-week-1.md) và chốt kế hoạch Tuần 2 tại [week_2/0-plan.md](../week_2/0-plan.md). |

---

## 4. Tổng hợp thời lượng thực hiện

| Giai đoạn công việc | Huỳnh Trương Tuyết Như (`24110041`) | Nguyễn Hoàng Phương Như (`24110042`) |
| :--- | :---: | :---: |
| 1. Nghiên cứu dịch vụ AWS (06 – 09/12) | `3 giờ` | `3 giờ` |
| 2. Thiết kế kiến trúc & dữ liệu (08 – 09/12) | `2 giờ` | `2 giờ` |
| 3. Vẽ sơ đồ kiến trúc & luồng xử lý (09/12) | `2 giờ` | `2 giờ` |
| 4. Thiết lập nền tảng AWS & chụp minh chứng (09/12) | `2 giờ` | `2 giờ` |
| 5. Rà soát tài liệu, đẩy Git & hoàn thiện báo cáo (10/12) | `1 giờ` | `1 giờ` |
| **Tổng thời lượng Tuần 1** *(yêu cầu ≥ 8 giờ/người)* | `10 giờ` | `10 giờ` |

---

## 5. Ghi chú phối hợp môi trường & Phần có LLM/AI hỗ trợ

* **Phối hợp 2 tài khoản Learner Lab:** Hai thành viên triển khai song song trên 2 tài khoản Lab cá nhân (`590183819064` và `170159391325`) tại vùng `us-east-1` để cùng nắm vững quy trình và sẵn sàng trình bày độc lập khi vấn đáp; khi sang Tuần 2 ghép nối Lambda/Step Functions sẽ đồng bộ đầy đủ tài nguyên trên cùng một tài khoản tích hợp để tránh lỗi phân quyền chéo tài khoản.
* **Phạm vi LLM/AI hỗ trợ:** Nhóm có sử dụng các công cụ AI gồm Claude Sonnet 5.5, Gemini 4 Hydrogen và Gemini 4 Neon (phiên bản Web) để tra cứu nhanh đặc tính dịch vụ AWS, gợi ý cấu trúc tài liệu và sơ đồ kiến trúc. Toàn bộ thao tác tạo tài nguyên trên AWS Console (`DynamoDB`, `CloudShell`, `IAM`, `SNS`), gắn thẻ, xác nhận email, chụp ảnh minh chứng và kiểm chứng thông số đều do hai thành viên trực tiếp thực hiện.

---

## 6. Kế hoạch triển khai Tuần 2

Chi tiết lộ trình và phân công thực hiện được lưu tại [week_2/0-plan.md](../week_2/0-plan.md), tập trung vào 3 trọng tâm:
- Lập trình và triển khai 4 hàm AWS Lambda (Python `boto3`): `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction`, `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction`.
- Khởi tạo Amazon API Gateway (`POST /leaves`, `GET /decision`) và AWS Step Functions (`LeaveApprovalWorkflow`) tích hợp `.waitForTaskToken`, `Choice`, `Wait`, `Parallel`, `Retry/Catch`.
- Kiểm thử thành phần (Unit Test) và kiểm thử tích hợp đầu-cuối (End-to-End) cho cả 3 kịch bản (`APPROVED`, `REJECTED`, `OVERDUE`).

---

[Trở về báo cáo Tuần 1](./README.md)
