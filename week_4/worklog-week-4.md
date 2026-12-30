# Phân công và nhật ký công việc - Tuần 4

**Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)

**Thành viên nhóm:**
- Huỳnh Trương Tuyết Như - MSSV: `24110041`
- Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Thời gian thực hiện:** 26/12/2026 - 31/12/2026 (Múi giờ Việt Nam `UTC+07:00`).  
**Môi trường triển khai:** AWS Academy Learner Lab - Region `us-east-1` (US East, N. Virginia), 2 tài khoản `590183819064` (Tuyết Như) và `170159391325` (Phương Như).  
**Thẻ quản lý (Tags):** `Project = LeaveWorkflow` | `Owner = 24110041_24110042`.

---

## 1. Phân công nhiệm vụ Tuần 4

| Nhóm công việc | Người phụ trách | Nội dung thực hiện & xác nhận | Sản phẩm đối chiếu |
| :--- | :--- | :--- | :--- |
| **Đồng bộ cấu hình Tuần 3** | Huỳnh Trương Tuyết Như (`24110041`) | (đang cập nhật) | (đang cập nhật) |
| **Đồng bộ cấu hình Tuần 3** | Nguyễn Hoàng Phương Như (`24110042`) | Trên `170159391325`: tạo Model `LeaveRequestModel`, bật Request Validator cho `POST /leaves` và `GET /decision`, deploy mã Lambda Tuần 3 cho `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction`, deploy lại stage `prod`, đặt log role `LabRole`, bật access logs, đặt retention `1 week`, kiểm tra Alarm `Api5XX` và Dashboard `LeaveWorkflowDashboard` | 14 ảnh từ [apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png) đến [cloudwatch-dashboard-leaveworkflowdashboard-pn.png](./evidence/cloudwatch-dashboard-leaveworkflowdashboard-pn.png) |
| **Kiểm tra tổng thể** | Huỳnh Trương Tuyết Như (`24110041`) | (đang cập nhật) | (đang cập nhật) |
| **Kiểm tra tổng thể** | Nguyễn Hoàng Phương Như (`24110042`) | (đang cập nhật) | (đang cập nhật) |
| **Chi phí, báo cáo, video demo** | Huỳnh Trương Tuyết Như (`24110041`) | (đang cập nhật) | (đang cập nhật) |
| **Chi phí, báo cáo, video demo** | Nguyễn Hoàng Phương Như (`24110042`) | (đang cập nhật) | (đang cập nhật) |
| **Dọn dẹp tài nguyên và nộp bài** | Cả nhóm | (đang cập nhật) | (đang cập nhật) |

## 2. Nhật ký chi tiết triển khai trên AWS (đối chiếu từ ảnh minh chứng)

Mốc giờ trong bảng đọc từ đồng hồ hệ thống trên từng ảnh.

### 2.1. Huỳnh Trương Tuyết Như - Account `590183819064` (đang cập nhật)

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| (đang cập nhật) | | | |

### 2.2. Nguyễn Hoàng Phương Như - Account `170159391325` (14 ảnh, đang cập nhật)

| Thời gian (`UTC+07:00`) | Dịch vụ / Tài nguyên | Chi tiết thao tác & thông số xác nhận | Ảnh minh chứng |
| :--- | :--- | :--- | :--- |
| **30/12** `23:34` | API Gateway (Model) | Tạo `LeaveRequestModel` (`application/json`), API có 3 Model `Empty`, `Error`, `LeaveRequestModel`. | [apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png) |
| **30/12** `23:42` | Lambda `SubmitLeaveFunction` | Deploy mã Tuần 3: `request_id = "-"` ở đầu `lambda_handler`, có lệnh `print(f"status=... requestId=...")` trước các lệnh `return`. | [lambda-submitleavefunction-week3-code-pn.png](./evidence/lambda-submitleavefunction-week3-code-pn.png) |
| **30/12** `23:46` | API `POST /leaves` | Request validator `Validate body`, request body `application/json` gắn `LeaveRequestModel`. | [apigateway-leaveapprovalapi-validator-post-leaves-pn.png](./evidence/apigateway-leaveapprovalapi-validator-post-leaves-pn.png) |
| **30/12** `23:48` | API `GET /decision` | Request validator `Validate query string parameters and headers`, 3 query string `decision`, `requestId`, `taskToken` đều `Required = True`. | [apigateway-leaveapprovalapi-validator-get-decision-pn.png](./evidence/apigateway-leaveapprovalapi-validator-get-decision-pn.png) |
| **30/12** `23:53` | API Gateway (Stage `prod`) | Deploy `rsowyw` lúc `23:49` và `tlc520` lúc `23:50`, bản `tlc520` đang `Active`. Stage vẫn giữ `Rate 10`, `Burst 20`. | [apigateway-leaveapprovalapi-deploy-prod-pn.png](./evidence/apigateway-leaveapprovalapi-deploy-prod-pn.png) |
| **30/12** `23:57` | Lambda `ProcessApprovalCallbackFunction` | Deploy mã Tuần 3: `request_id = "-"` ở đầu `lambda_handler`, có lệnh `print` cho nhánh `500` và `400`. | [lambda-processapprovalcallback-week3-code-pn.png](./evidence/lambda-processapprovalcallback-week3-code-pn.png) |
| **31/12** `00:00` | API Gateway (Settings) | CloudWatch log role ARN cập nhật thành `arn:aws:iam::170159391325:role/LabRole`. | [apigateway-settings-cloudwatch-log-role-pn.png](./evidence/apigateway-settings-cloudwatch-log-role-pn.png) |
| **31/12** `00:02` | CloudWatch Logs | Tạo log group `/aws/apigateway/LeaveApprovalAPI-prod`, gắn 2 Tags `Project = LeaveWorkflow`, `Owner = 24110041_24110042`. | [cloudwatch-loggroup-apigateway-prod-tags-pn.png](./evidence/cloudwatch-loggroup-apigateway-prod-tags-pn.png) |
| **31/12** `00:06` | API Gateway (Stage `prod`) | Access logging `Active`, đích là log group `/aws/apigateway/LeaveApprovalAPI-prod`, định dạng JSON 7 trường theo `week_3/src/api_gateway/access-log-format.json`. | [apigateway-prod-access-logs-pn.png](./evidence/apigateway-prod-access-logs-pn.png) |
| **31/12** `00:12` | CloudWatch Logs (Retention) | Đặt `1 week` cho `/aws/apigateway/LeaveApprovalAPI-prod`, `/aws/lambda/ProcessApprovalCallbackFunction`, `/aws/lambda/SubmitLeaveFunction`. Các log group của dự án đều đang `1 week`. | [cloudwatch-loggroups-retention-pn.png](./evidence/cloudwatch-loggroups-retention-pn.png) |
| **31/12** `00:26` | CloudWatch Logs (Access log) | Lượt `POST /leaves` lúc `00:24:11` ghi 1 dòng access log `"status":"201"`, `responseLatency` `1420` ms. | [cloudwatch-apigateway-access-logs-events-pn.png](./evidence/cloudwatch-apigateway-access-logs-events-pn.png) |
| **31/12** `00:30` | CloudWatch Alarm `LeaveWorkflow-Api5XX` | Metric `5XXError` của `LeaveApprovalAPI`, `Sum`, Period 1 phút, ngưỡng `>= 1` trong 1/1 datapoint, missing data tính là good, đang `OK`. | [cloudwatch-alarm-api5xx-pn.png](./evidence/cloudwatch-alarm-api5xx-pn.png) |
| **31/12** `00:30` | CloudWatch Alarm `LeaveWorkflow-Api5XX` (Tags) | Alarm có đủ 2 Tags `Owner = 24110041_24110042`, `Project = LeaveWorkflow`. | [cloudwatch-alarm-api5xx-tags-pn.png](./evidence/cloudwatch-alarm-api5xx-tags-pn.png) |
| **31/12** `00:34` | CloudWatch Dashboard | `LeaveWorkflowDashboard` đủ 5 widget (4 biểu đồ Step Functions, Lambda Errors, Lambda Duration, API Gateway và 1 widget trạng thái 3 Alarm), cả 3 Alarm đang `OK`. | [cloudwatch-dashboard-leaveworkflowdashboard-pn.png](./evidence/cloudwatch-dashboard-leaveworkflowdashboard-pn.png) |

## 3. Các mốc tiến độ tổng thể trong Tuần 4

| Ngày | Hạng mục công việc | Kết quả ghi nhận |
| :--- | :--- | :--- |
| **30/12/2026 (khuya) - 31/12/2026 (rạng sáng)** | Đồng bộ cấu hình Tuần 3 trên tài khoản Phương Như | Phương Như bật Request Validator, deploy mã Lambda Tuần 3 và deploy `prod` (`23:34 – 23:57`), bật access logs và đặt retention (`00:00 – 00:12`), xác nhận access log ghi được (`00:26`), kiểm tra Alarm `Api5XX` và Dashboard (`00:30 – 00:34`). |
| (đang cập nhật) | | |

## 4. Tổng hợp thời lượng thực hiện

Thời lượng phân bổ theo [kế hoạch Tuần 4](./0-plan.md), mốc thực hiện thực tế đối chiếu ở mục 2 và 3.

| Giai đoạn công việc | Huỳnh Trương Tuyết Như (`24110041`) | Nguyễn Hoàng Phương Như (`24110042`) |
| :--- | :---: | :---: |
| 0. Đồng bộ cấu hình Tuần 3 trên cả hai tài khoản | `1 giờ` | `1 giờ` |
| 1. Kiểm tra tổng thể | `2.5 giờ` | `2.5 giờ` |
| 2. Chi phí, báo cáo cuối & video demo | `4 giờ` | `4 giờ` |
| 3. Dọn dẹp tài nguyên & nộp bài | `2.5 giờ` | `2.5 giờ` |
| **Tổng thời lượng Tuần 4** *(yêu cầu ≥ 8 giờ/người)* | `10 giờ` | `10 giờ` |

---

## 5. Ghi chú phối hợp môi trường & Phần có LLM/AI hỗ trợ

* **Phối hợp 2 tài khoản Learner Lab:** Mỗi thành viên đồng bộ cấu hình, kiểm thử, chụp minh chứng và dọn dẹp trên tài khoản của mình theo phần phụ trách. Video demo và báo cáo cuối hoàn tất trước khi dọn dẹp vì 2 tài khoản sẽ hết hạn sau kỳ học.
* **Vấn đề còn tồn đọng:** (đang cập nhật)
* **Phạm vi LLM/AI hỗ trợ:** (đang cập nhật)

---

## 6. Video demo

Link video demo: (đang cập nhật)

---

[Trở về báo cáo Tuần 4](./README.md)
