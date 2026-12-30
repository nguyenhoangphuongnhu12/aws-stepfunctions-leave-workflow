# Kế hoạch & Phân công công việc - Tuần 4

- **Đề tài:** Leave Request Approval Workflow with AWS Step Functions (Group: Serverless)
- **Thời gian thực hiện:** 26/12/2026 - 31/12/2026
- **Sinh viên thực hiện:**
1. Huỳnh Trương Tuyết Như - MSSV: `24110041`
2. Nguyễn Hoàng Phương Như - MSSV: `24110042`
- **Mục tiêu:** Kiểm tra tổng thể, tối ưu hóa chi phí, dọn dẹp tài nguyên, viết báo cáo và bản demo (video tối đa 10 phút)
- **Định mức thời gian:** Tối thiểu 8 giờ / thành viên (Dự kiến phân bổ: 10 giờ / thành viên).

---

## 1. Bảng phân công chi tiết

**Cách triển khai:** Giữ nguyên cách làm của Tuần 2 và Tuần 3. Mỗi thành viên làm trên tài khoản AWS Academy Learner Lab của mình (`590183819064` và `170159391325`). Bảng dưới phân công người phụ trách chính từng phần (kiểm tra, chụp minh chứng và viết tài liệu phần mình phụ trách). Việc dọn dẹp tài nguyên chỉ làm sau khi đã quay xong video demo, chụp đủ minh chứng và hoàn tất báo cáo cuối, vì 2 tài khoản Learner Lab sẽ hết hạn sau kỳ học.

| Giai đoạn & Nhiệm vụ | Huỳnh Trương Tuyết Như (`24110041`)<br>*(API Gateway, bảo mật & giám sát)* | Nguyễn Hoàng Phương Như (`24110042`)<br>*(Step Functions, Lambda, dữ liệu)* |
| :--- | :--- | :--- |
| **0. Đồng bộ cấu hình Tuần 3 trên cả hai tài khoản**<br>*(1h/người: 26/12, trước khi kiểm tra tổng thể)* | Tài khoản `590183819064`: kiểm tra/bổ sung đủ *Throttling* stage `prod` (`Rate = 10`, `Burst = 20`), *Point-in-time recovery* cho bảng `LeaveRequests`, *Logging* mức `ERROR` cho `LeaveApprovalWorkflow` (không bật *Include execution data*) retention `7 ngày` cho log của `SendApprovalEmailFunction`, `UpdateLeaveStatusFunction` và State Machine, Topic `LeaveWorkflowAlertTopic` (subscription `Confirmed`), 2 Alarm `LeaveWorkflow-SfnExecutionsFailed` và `LeaveWorkflow-LambdaErrors` theo cấu hình Tuần 3. | Tài khoản `170159391325`: kiểm tra/bổ sung đủ *Request Validator* cho `POST /leaves` và `GET /decision`, bản mã có lệnh `print` của `SubmitLeaveFunction` và `ProcessApprovalCallbackFunction` (lấy từ [`week_3/src/lambda/`](../week_3/src/lambda/)), *Access logs* cho stage `prod` (log group `/aws/apigateway/LeaveApprovalAPI-prod`) retention `7 ngày` cho log của `SubmitLeaveFunction`, `ProcessApprovalCallbackFunction` và access logs, Alarm `LeaveWorkflow-Api5XX`, Dashboard `LeaveWorkflowDashboard` dựng từ [`leave-workflow-dashboard.json`](../week_3/src/cloudwatch/leave-workflow-dashboard.json) (đổi Account ID trong các ARN) theo cấu hình Tuần 3. |
| **1. Kiểm tra tổng thể**<br>*(2.5h/người: 26-27/12)* | **Kiểm thử lại trên `590183819064`:**<br>- `POST /leaves`: đơn hợp lệ → `201`, thiếu trường → `400`, trùng `requestId` → `409`.<br>- E2E `APPROVED` và `OVERDUE`.<br>- Dashboard `LeaveWorkflowDashboard` có số liệu, cả 3 Alarm đang `OK`. | **Kiểm thử lại trên `170159391325`:**<br>- E2E `REJECTED` và nhánh lỗi `ERROR`.<br>- Bấm Approve và Reject gần như cùng lúc → 1 lượt `200`, 1 lượt `409`.<br>- Cả 3 Alarm đang `OK`. |
| **2. Tối ưu chi phí, Báo cáo & Video demo**<br>*(4h/người: 28-30/12)* | - Ghi lại chi phí đã dùng của tài khoản `590183819064` trên trang Learner Lab.<br>- Lập bảng chi phí theo dịch vụ (API Gateway, Lambda, DynamoDB, SNS, CloudWatch) dựa trên số lượt gọi thực tế và bảng giá `us-east-1`.<br>- Đề xuất tối ưu phần API và giám sát: retention log ngắn, không bật execution logging của API, giữ 3 Alarm và 1 Dashboard.<br>- Viết phần bảo mật, giám sát và chi phí trong báo cáo cuối. Cập nhật sơ đồ kiến trúc, thêm CloudWatch và `LeaveWorkflowAlertTopic`.<br>- Viết kịch bản video demo. Quay phần gửi đơn qua API, Request Validator chặn yêu cầu sai, Dashboard và Alarm. | - Ghi lại chi phí đã dùng của tài khoản `170159391325` trên trang Learner Lab.<br>- Đề xuất tối ưu phần xử lý: DynamoDB `On-demand`, bộ nhớ và timeout của 4 hàm Lambda, số state transition của `Standard Workflow`. Đối chiếu tài liệu AWS về `Standard` và `Express` để giải thích lựa chọn của nhóm.<br>- Viết phần luồng xử lý, Step Functions và kết quả kiểm thử 3 kịch bản trong báo cáo cuối.<br>- Quay 3 kịch bản `APPROVED`, `REJECTED`, `OVERDUE` trên Step Functions và DynamoDB. Ghép video, kiểm tra tổng thời lượng không quá 10 phút. |
| **3. Dọn dẹp tài nguyên & Nộp bài**<br>*(2.5h/người: 31/12)* | - Xác nhận video demo và báo cáo cuối đã xong (trừ phần kết quả dọn dẹp và chi phí cuối).<br>- Dọn dẹp tài nguyên trên `590183819064` theo thứ tự ở mục 2, chụp danh sách từng dịch vụ sau khi xóa.<br>- Chụp trang Learner Lab sau khi dọn để ghi chi phí cuối cùng.<br>- Tải ảnh minh chứng lên `week_4/evidence/`, viết `week_4/README.md`, cập nhật [`README.md`](../README.md) của repository. | - Xác nhận video demo đã tải lên và báo cáo cuối đã xong (trừ phần kết quả dọn dẹp và chi phí cuối).<br>- Dọn dẹp tài nguyên trên `170159391325` theo thứ tự ở mục 2, chụp danh sách từng dịch vụ sau khi xóa.<br>- Chụp trang Learner Lab sau khi dọn để ghi chi phí cuối cùng.<br>- Tải ảnh minh chứng lên `week_4/evidence/`, viết `week_4/worklog-week-4.md` (vai trò, số giờ của từng người và phần công cụ AI hỗ trợ), đưa link video demo vào `week_4/README.md`. |

---

## 2. Điều kiện & Lưu ý khi triển khai

- **Cấu hình độc lập theo tài khoản:** Mỗi tài khoản (`590183819064` và `170159391325`) phải có đủ cấu hình của Tuần 2 và Tuần 3 trước khi quay video. Chỉ dùng Region `us-east-1` và `LabRole`, không tạo IAM Role hay Policy mới. Tài nguyên tạo thêm để kiểm thử vẫn gắn Tags `Project = LeaveWorkflow`, `Owner = 24110041_24110042`.
- **Thứ tự thực hiện:** kiểm tra tổng thể → quay video, chụp minh chứng và hoàn tất báo cáo cuối → dọn dẹp tài nguyên → chụp chi phí cuối và bổ sung kết quả dọn dẹp vào báo cáo. Tài nguyên đã xóa thì không quay hay chụp bổ sung được, và 2 tài khoản Learner Lab sẽ hết hạn sau kỳ học nên phải xong video và báo cáo trước khi tài khoản hết hạn.
- **Thứ tự dọn dẹp:**
  1. API Gateway `LeaveApprovalAPI`.
  2. State Machine `LeaveApprovalWorkflow` (kiểm tra không còn execution `Running`).
  3. 4 hàm Lambda.
  4. Bảng DynamoDB `LeaveRequests` (chụp dữ liệu cần dùng cho báo cáo trước khi xóa).
  5. 3 SNS Topic `ManagerApprovalTopic`, `EmployeeNotificationTopic`, `LeaveWorkflowAlertTopic` cùng các subscription.
  6. 3 Alarm và Dashboard `LeaveWorkflowDashboard`.
  7. Log group của 4 hàm, access logs của API và log của State Machine.
  8. Stack CloudFormation (nếu còn).

  Không xóa `LabRole` và các tài nguyên do Learner Lab tạo sẵn (ví dụ Topic `RedshiftSNS`, các hàm Lambda `RedshiftEventSubscription`, `RedshiftOverwatch`, `RoleCreationFunction` và log group của chúng).
- **Video demo:** tối đa 10 phút, có đủ 3 kịch bản `APPROVED`, `REJECTED`, `OVERDUE`. Che `taskToken` trong email và trên thanh địa chỉ trình duyệt khi quay.
- **Chi phí:** ghi chi phí của cả 2 tài khoản ở 2 thời điểm, trước khi dọn và sau khi dọn, kèm nguồn số liệu (trang Learner Lab hoặc bảng giá AWS).
- **Quy tắc minh chứng:** Giữ quy tắc Tuần 2 và Tuần 3. Ảnh chụp hiển thị rõ Account ID, Region `us-east-1` và đồng hồ hệ thống. Tên ảnh theo dạng `<dịch vụ>-<tài nguyên>-<nội dung>.png`. Tổng số ảnh ghi thống nhất ở `README.md`, `worklog-week-4.md` và báo cáo cuối.
- **Vấn đáp:** mỗi thành viên phải giải thích được cấu hình và mã nguồn của cả nhóm. Trước buổi vấn đáp, hai người đọc chéo phần của nhau.
- **Ca kiểm thử chưa thực hiện:** nhánh `500` khi `SendTaskSuccess` gặp lỗi tạm thời vẫn chưa kiểm thử (ghi nhận từ Tuần 3), ghi lại trong báo cáo cuối.
- **Tài liệu đối chiếu:** Tên tài nguyên theo [`docs/data-schema.md`](../docs/data-schema.md). Cấu hình bảo mật và giám sát theo [`week_3/README.md`](../week_3/README.md) và [`week_3/docs/`](../week_3/docs/).

---

Báo cáo cuối, video demo và nhật ký công việc Tuần 4 sẽ được cập nhật tại `week_4` khi nhóm hoàn thành các giai đoạn trên.
