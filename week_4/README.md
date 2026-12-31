# Tuần 4 - Kiểm tra tổng thể, tối ưu chi phí, dọn dẹp tài nguyên và báo cáo cuối

**Thời gian thực hiện:** 26/12/2026 - 31/12/2026

**Nhóm thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`

**Môi trường triển khai:** AWS Academy Learner Lab (2 tài khoản `590183819064` và `170159391325`)

**Region:** `us-east-1`

**Tags:** `Project: LeaveWorkflow` | `Owner: 24110041_24110042`

## 1. Mục tiêu Tuần 4

- Đồng bộ cấu hình Tuần 3 trên cả hai tài khoản để mỗi tài khoản có đủ cấu hình của Tuần 2 và Tuần 3.
- Kiểm thử lại toàn bộ hệ thống: `POST /leaves` (`201`, `400`, `409`), đủ 3 kịch bản `APPROVED`, `REJECTED`, `OVERDUE`, nhánh lỗi `ERROR` và lượt bấm Approve/Reject cùng lúc.
- Ghi chi phí đã dùng của 2 tài khoản, lập bảng chi phí theo dịch vụ và đề xuất tối ưu.
- Quay video demo tối đa 10 phút, viết báo cáo cuối và cập nhật sơ đồ kiến trúc.
- Dọn dẹp tài nguyên trên cả hai tài khoản sau khi đã hoàn tất video demo, báo cáo cuối và chụp đủ minh chứng, vì 2 tài khoản Learner Lab sẽ hết hạn sau kỳ học.

## 2. Danh sách tài nguyên kiểm tra và dọn dẹp

| Dịch vụ | Tên tài nguyên | Nội dung Tuần 4 | Người phụ trách chính |
| :--- | :--- | :--- | :--- |
| **Amazon API Gateway** | `LeaveApprovalAPI`, stage `prod` | Đồng bộ Throttling (Tuyết Như). Đồng bộ Request Validator, access logs và log role `LabRole` (Phương Như). Kiểm thử `POST /leaves` `201`, `400`, `409` | Tuyết Như, Phương Như |
| **AWS Lambda** | `SubmitLeaveFunction`, `SendApprovalEmailFunction`, `ProcessApprovalCallbackFunction`, `UpdateLeaveStatusFunction` | Đồng bộ mã Tuần 3 có lệnh `print` cho `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction` (Phương Như) | Phương Như (`24110042`) |
| **AWS Step Functions** | `LeaveApprovalWorkflow` | Đồng bộ Logging mức `ERROR` (Tuyết Như). Kiểm thử E2E `APPROVED`, `OVERDUE` (Tuyết Như), `REJECTED`, `ERROR` và bấm cùng lúc (Phương Như) | Tuyết Như, Phương Như |
| **Amazon DynamoDB** | `LeaveRequests` | Đồng bộ *Point-in-time recovery* (Tuyết Như). Đối chiếu trạng thái đơn sau mỗi kịch bản | Tuyết Như, Phương Như |
| **Amazon SNS** | `ManagerApprovalTopic`, `EmployeeNotificationTopic`, `LeaveWorkflowAlertTopic` | Đồng bộ `LeaveWorkflowAlertTopic` có subscription `Confirmed` (Tuyết Như). Kiểm tra email trong các kịch bản | Tuyết Như, Phương Như |
| **Amazon CloudWatch Logs** | Log group của 4 hàm Lambda, `/aws/apigateway/LeaveApprovalAPI-prod`, `/aws/vendedlogs/states/LeaveApprovalWorkflow` | Đồng bộ retention `1 week` trên cả 2 tài khoản | Tuyết Như, Phương Như |
| **Amazon CloudWatch** | `LeaveWorkflow-Api5XX`, `LeaveWorkflow-SfnExecutionsFailed`, `LeaveWorkflow-LambdaErrors` | Đồng bộ 2 Alarm `SfnExecutionsFailed`, `LambdaErrors` (Tuyết Như) và `Api5XX` (Phương Như). Kiểm tra cả 3 Alarm `OK` | Tuyết Như, Phương Như |
| **Amazon CloudWatch** | `LeaveWorkflowDashboard` | Đồng bộ Dashboard trên `170159391325` (Phương Như). Kiểm tra biểu đồ có số liệu (Tuyết Như) | Tuyết Như, Phương Như |

Mỗi người kiểm tra, chụp minh chứng và dọn dẹp trên tài khoản của mình: Tuyết Như trên `590183819064`, Phương Như trên `170159391325`. Tài nguyên tạo thêm trong Tuần 4 đều gắn đủ 2 Tags, riêng Dashboard không hỗ trợ Tags. Sau khi dọn dẹp, mỗi tài khoản chỉ còn tài nguyên mặc định của Learner Lab.

## 3. Mã nguồn

Tuần 4 không viết thêm mã mới. Nhóm dùng lại mã nguồn và cấu hình của Tuần 2 và Tuần 3:

| Tệp | Nội dung |
| :--- | :--- |
| [`week_2/src/lambda/`](../week_2/src/lambda/) | Mã 4 hàm Lambda bản Tuần 2 |
| [`week_2/src/step_functions/leave-approval-workflow.asl.json`](../week_2/src/step_functions/leave-approval-workflow.asl.json) | Định nghĩa State Machine `LeaveApprovalWorkflow` (dùng placeholder ARN) |
| [`week_3/src/lambda/`](../week_3/src/lambda/) | `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction` bản Tuần 3 (thêm dòng log trạng thái) |
| [`week_3/src/api_gateway/`](../week_3/src/api_gateway/) | Schema của Model `LeaveRequestModel` và định dạng access log |
| [`week_3/src/cloudwatch/`](../week_3/src/cloudwatch/) | Thông số 3 Alarm, mã JSON của Dashboard, 2 truy vấn Logs Insights |

## 4. Kết quả hoàn thành & Minh chứng

Ảnh minh chứng lưu tại [`evidence/`](./evidence/). Tổng số ảnh của cả nhóm (đang cập nhật) sẽ ghi thống nhất ở README này, [`worklog-week-4.md`](./worklog-week-4.md) và báo cáo cuối.

**Đồng bộ cấu hình Tuần 3**
- [ ] Tài khoản `590183819064`: Throttling, PITR, Logging của State Machine, retention `1 week`, `LeaveWorkflowAlertTopic`, 2 Alarm `SfnExecutionsFailed` và `LambdaErrors`.
- [x] Tài khoản `170159391325`: Request Validator 2 tuyến, mã Lambda Tuần 3, access logs, retention `1 week`, Alarm `Api5XX`, Dashboard `LeaveWorkflowDashboard` ([model](./evidence/apigateway-leaveapprovalapi-model-leaverequestmodel-pn.png), [POST /leaves](./evidence/apigateway-leaveapprovalapi-validator-post-leaves-pn.png), [GET /decision](./evidence/apigateway-leaveapprovalapi-validator-get-decision-pn.png), [deploy](./evidence/apigateway-leaveapprovalapi-deploy-prod-pn.png), [mã SubmitLeave](./evidence/lambda-submitleavefunction-week3-code-pn.png), [mã Callback](./evidence/lambda-processapprovalcallback-week3-code-pn.png), [log role](./evidence/apigateway-settings-cloudwatch-log-role-pn.png), [Tags log group](./evidence/cloudwatch-loggroup-apigateway-prod-tags-pn.png), [access logs](./evidence/apigateway-prod-access-logs-pn.png), [dòng access log](./evidence/cloudwatch-apigateway-access-logs-events-pn.png), [retention](./evidence/cloudwatch-loggroups-retention-pn.png), [Api5XX](./evidence/cloudwatch-alarm-api5xx-pn.png), [Tags Api5XX](./evidence/cloudwatch-alarm-api5xx-tags-pn.png), [Dashboard](./evidence/cloudwatch-dashboard-leaveworkflowdashboard-pn.png)).

**Kiểm thử lại**
- [ ] `POST /leaves`: `201`, `400`, `409`.
- [ ] E2E `APPROVED`.
- [x] E2E `REJECTED` trên `170159391325`, đơn `REQ-20261231-C59K` ([email duyệt](./evidence/email-manager-final-rejected.png), [trả 200](./evidence/apigateway-decision-200-final-rejected.png), [execution](./evidence/stepfunctions-leaveapprovalworkflow-final-rejected.png), [bản ghi](./evidence/dynamodb-leaverequests-final-rejected.png), [email kết quả](./evidence/email-employee-final-rejected.png)).
- [ ] E2E `OVERDUE`.
- [x] Nhánh lỗi `ERROR` trên `170159391325`, đơn `REQ-20261231-5PKM` ([ARN sai](./evidence/lambda-sendapprovalemail-env-wrong-arn-final.png), [execution Failed](./evidence/stepfunctions-leaveapprovalworkflow-final-error.png), [bản ghi ERROR](./evidence/dynamodb-leaverequests-final-error.png), [khôi phục ARN](./evidence/lambda-sendapprovalemail-env-restored-final.png)).
- [x] Bấm Approve và Reject cùng lúc: 1 lượt `200`, 1 lượt `409`, đơn `REQ-20261231-CFXV` ([CMD](./evidence/apigateway-decision-concurrent-final.png), [bản ghi](./evidence/dynamodb-leaverequests-concurrent-final.png)).
- [ ] Dashboard `LeaveWorkflowDashboard` có số liệu, 3 Alarm đang `OK` trên cả 2 tài khoản.

**Chi phí**
- [ ] Ghi chi phí trước khi dọn của 2 tài khoản.
- [ ] Bảng chi phí theo dịch vụ và đề xuất tối ưu.
- [ ] Ghi chi phí sau khi dọn của 2 tài khoản.

| Tài khoản | Trước khi dọn | Sau khi dọn | Nguồn số liệu |
| :--- | :--- | :--- | :--- |
| `590183819064` | (đang cập nhật) | (đang cập nhật) | Trang Learner Lab |
| `170159391325` | `$0.1` trên `$50` (31/12 `22:40`) | (đang cập nhật) | [Trang Learner Lab](./evidence/learnerlab-budget-before-cleanup-pn.png) |

Bảng chi phí theo dịch vụ và đề xuất tối ưu ghi trong [`docs/2-cost-and-cleanup.md`](./docs/2-cost-and-cleanup.md).

**Video demo và báo cáo cuối**
- [ ] Video demo tối đa 10 phút, đủ 3 kịch bản.
- [ ] Báo cáo cuối và sơ đồ kiến trúc cập nhật.

**Dọn dẹp tài nguyên**
- [ ] Đã xóa tài nguyên trên `590183819064` theo thứ tự ở mục 2 của kế hoạch.
- [ ] Đã xóa tài nguyên trên `170159391325` theo thứ tự ở mục 2 của kế hoạch.

## 5. Tài liệu Tuần 4

| Tài liệu | Nội dung |
| :--- | :--- |
| [`0-plan.md`](./0-plan.md) | Kế hoạch và bảng phân công Tuần 4 |
| [`docs/1-final-report.md`](./docs/1-final-report.md) | Báo cáo cuối: kiến trúc, luồng xử lý, bảo mật, giám sát, kết quả kiểm thử (đang cập nhật) |
| [`docs/2-cost-and-cleanup.md`](./docs/2-cost-and-cleanup.md) | Bảng chi phí, đề xuất tối ưu, so sánh `Standard` và `Express`, kết quả dọn dẹp (đang cập nhật) |

## 6. Phân công và nhật ký công việc - Tuần 4

Tổng hợp phân công của hai thành viên, nhật ký chi tiết theo mốc thời gian trên từng ảnh minh chứng, tổng thời lượng làm việc và phần ghi nhận công cụ AI hỗ trợ. Xem chi tiết tại [Phân công và nhật ký công việc Tuần 4](./worklog-week-4.md).

## 7. Video demo

Link video demo sẽ được cập nhật tại đây sau khi nhóm quay và ghép xong.

---

[Trở về trang chủ repository](../README.md)
