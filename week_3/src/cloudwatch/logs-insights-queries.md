# Truy vấn CloudWatch Logs Insights (Tuần 3)

## Truy vấn 1: đếm yêu cầu lỗi theo mã trạng thái

Log group: `/aws/apigateway/LeaveApprovalAPI-prod`

Truy vấn này đọc access log của stage `prod`, lọc các yêu cầu có mã `4XX` hoặc `5XX` và đếm số lượt theo mã, phương thức và đường dẫn.

```
fields @timestamp, status, httpMethod, resourcePath
| filter status like /^[45][0-9][0-9]$/
| stats count(*) as soLuot by status, httpMethod, resourcePath
| sort status asc
```

## Truy vấn 2: tìm các lượt 409 theo mã đơn

Log group: `/aws/lambda/SubmitLeaveFunction` và `/aws/lambda/ProcessApprovalCallbackFunction`

Truy vấn này đọc log của 2 hàm Lambda, tìm các dòng `status=409` do lệnh `print` ghi ra và đếm số lượt `409` của từng mã đơn. Truy vấn chạy trên log Lambda vì `requestId` trong access log là mã yêu cầu của API Gateway, không phải mã đơn.

```
fields @timestamp, @log, @message
| filter @message like /status=409/
| parse @message /(?<leaveRequestId>REQ-[0-9]{8}-[A-Z0-9]{4})/
| filter ispresent(leaveRequestId)
| stats count(*) as soLuot409, latest(@timestamp) as lanCuoi by leaveRequestId
```

Bộ lọc `status=409` khớp đúng định dạng `print` ở T3, nên không bắt nhầm dòng `REPORT` có `Duration: 409.xx ms`.
