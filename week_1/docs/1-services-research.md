# Tuần 1 - Nghiên cứu các dịch vụ DynamoDB, Lambda, API Gateway, Step Functions, SNS và IAM

**Ngày chuẩn bị:** 07/12/2026. Tài liệu tổng hợp cơ sở lý thuyết, nguyên lý hoạt động và các thông số kỹ thuật quan trọng của những dịch vụ AWS được sử dụng trong kiến trúc Serverless.

**Ngày hoàn thành:** 09/12/2026 - 21:33 PM

**Nhóm thực hiện:**
- Huỳnh Trương Tuyết Như - 24110041 (dự kiến 10h/tuần)
- Nguyễn Hoàng Phương Như - 24110042 (dự kiến 10h/tuần)

**Môi trường áp dụng:** AWS Academy Learner Lab

**Cấu hình dự án:** Vùng triển khai `us-east-1`, sử dụng `LabRole`, gắn thẻ `Project: LeaveWorkflow` và `Owner: 24110041_24110042`

## 1. Nhóm dịch vụ tiếp nhận, xử lý và lưu trữ

### 1.1. Amazon DynamoDB

#### 1.1.1. Tổng quan
Amazon DynamoDB là dịch vụ cơ sở dữ liệu NoSQL Serverless được quản lý hoàn toàn bởi AWS, hỗ trợ dạng Key-Value và tài liệu với tốc độ truy xuất ổn định ở mức mili-giây.

#### 1.1.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Cấu trúc dữ liệu (`Table`, `Item`, `Attribute`)** | Dữ liệu được lưu thành bảng (`Table`), mỗi bảng gồm nhiều bản ghi (`Item`) với các thuộc tính (`Attribute`). DynamoDB hỗ trợ mô hình phi lược đồ Schemaless, cho phép các bản ghi trong cùng một bảng không bắt buộc phải có số lượng thuộc tính giống nhau. |
| **Khóa chính (`Primary Key`)** | • **`Partition Key`:** Khóa chính là khóa đơn chỉ chứa một thuộc tính. Khi tìm kiếm một `Item`, DynamoDB sẽ băm giá trị khóa chính để xác định vị trí lưu trữ vật lý và truy xuất trực tiếp bản ghi mà không phải duyệt toàn bộ bảng.<br>• **`Composite Primary Key`:** Là Key được kết hợp bởi Partition Key và Sort Key, sử dụng khi cần lưu nhiều bản ghi có cùng khóa phân vùng và truy vấn theo thứ tự. |
| **Chế độ phân bổ tài nguyên (`Capacity Modes`)** | • **`Provisioned Mode`:** Cài đặt trước số đơn vị đọc (`RCU`) và ghi (`WCU`) mỗi giây, phù hợp với hệ thống có lưu lượng ổn định và dễ dự đoán.<br>• **`On-demand Mode`:** Tự động tăng hoặc giảm tài nguyên dựa trên lưu lượng thực tế, tính phí theo từng lượt đọc/ghi phát sinh. Tối ưu cho những hệ thống có lưu lượng thất thường hoặc đang trong giai đoạn thử nghiệm. |
| **Nhóm thao tác API cơ bản** | • **`PutItem`:** Thêm mới bản ghi hoặc ghi đè lên bản ghi cũ nếu trùng khóa chính.<br>• **`GetItem`:** Lấy một bản ghi cụ thể dựa trên khóa chính của nó.<br>• **`UpdateItem`:** Cập nhật một hoặc nhiều thuộc tính của bản ghi, nếu bản ghi chưa tồn tại thì sẽ tạo mới. Sử dụng thêm điều kiện (`ConditionExpression`) nếu chỉ muốn cho phép cập nhật bản ghi đã tồn tại.<br>• **`Query` & `Scan`:** `Query` tìm kiếm hiệu quả theo khóa chính, `Scan` phải duyệt qua toàn bộ bảng nên sẽ tốn nhiều tài nguyên và chi phí hơn. |

#### 1.1.3. Lựa chọn áp dụng
- **Khóa chính đơn (`Partition Key` là `requestId`):** Mỗi đơn xin nghỉ phép chỉ có duy nhất một mã định danh là `requestId`, giúp tìm kiếm và cập nhật trực tiếp từng bản ghi qua `GetItem` hoặc `UpdateItem` ở mức mili-giây mà không cần `Scan`.
- **Chế độ `On-demand Mode`:** Hệ thống duyệt đơn nội bộ có lưu lượng phát sinh rời rạc theo từng lượt nộp hoặc duyệt đơn, giúp đáp ứng tức thời mà không tốn chi phí duy trì `RCU`/`WCU` khi không có truy cập.
- **Mô hình `Schemaless` & `UpdateItem`:** Cho phép thêm và sửa đổi các thuộc tính phát sinh theo từng bước xử lý như `taskToken`, `status`, `reviewerNote`, `updatedAt` mà không cần thay đổi cấu trúc của bảng.

---

### 1.2. AWS Lambda

#### 1.2.1. Tổng quan

AWS Lambda là dịch vụ điện toán serverless hướng sự kiện của AWS, cho phép thực thi mã nguồn mà không cần cài đặt hay bảo trì máy chủ ảo (EC2).

#### 1.2.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Lambda Function & Trigger** | Mã nguồn được đóng gói thành các Lambda Function độc lập. Hàm chỉ được thực thi khi nhận tín hiệu kích hoạt (Trigger/Event) từ một dịch vụ khác, ví dụ như HTTP request từ API Gateway hoặc một bước trong Step Functions. AWS Lambda tự quản lý môi trường thực thi, có thể được tái sử dụng giữa các lần gọi để giảm thời gian khởi tạo. |
| **Runtime & AWS SDK** | Lambda hỗ trợ nhiều ngôn ngữ lập trình phổ biến như Python, Node.js, Java, hoặc C#. Ngoài ra còn kèm bộ thư viện AWS SDK (ví dụ: `boto3` trên Python) để gọi API và tương tác trực tiếp với các dịch vụ AWS khác. |
| **Execution Role (IAM Role)** | Vai trò cấp quyền cho phép hàm Lambda đọc và ghi dữ liệu sang các dịch vụ đích như DynamoDB, SNS hoặc Step Functions mà không cần  lưu trữ các thông tin bảo mật trong mã nguồn. |
| **Environment Variables, Timeout & Memory** | • **`Environment Variables`:** Các cặp Key-Value được truyền vào môi trường chạy của hàm, giúp tách thông tin cấu hình như tên bảng, ARN khỏi mã nguồn.<br>• **`Timeout & Memory`:** Thời gian chạy tối đa cho mỗi lần gọi hàm Lambda là 15 phút và dung lượng bộ nhớ được cấp phát từ 128 MB đến 10.240 MB. |

#### 1.2.3. Lựa chọn áp dụng
- **Tách hàm theo nguyên tắc đơn nhiệm (Single Responsibility):** Mỗi tác vụ nghiệp vụ như tiếp nhận đơn mới, gửi email thông báo kèm `TaskToken`, nhận quyết định duyệt đơn từ quản lý hay cập nhật kết quả được tách thành một Lambda Function riêng để dễ kiểm thử và bảo trì.
- **Runtime Python cùng thư viện `boto3`:** Sử dụng Python vì nó có cú pháp gọn nhẹ, thời gian chạy nhanh và được tích hợp sẵn bộ SDK `boto3` để gọi các API `put_item`, `update_item`, `sns.publish` và `send_task_success`.
- **Cấu hình qua `Environment Variables`:** Lưu trữ tên bảng DynamoDB và ARN của SNS Topic, State Machine trong biến môi trường để tách biệt cấu hình khỏi mã nguồn.
- **Giới hạn thực thi đồng thời (`Concurrent executions`):** Trong AWS Academy Learner Lab, số lượng hàm Lamb thực thi đồng thời bị giới hạn khoảng `400` lượt theo Service Quotas của tài khoản. Hàm `SendApprovalEmailFunction` chỉ chạy vài trăm mili-giây để lưu trữ `taskToken` và gửi email rồi kết thúc ngay. Trong suốt thời gian Step Functions chờ quản lý phản hồi, hàm không còn chạy nên không chiếm dụng `concurrency` của Lambda.

---

### 1.3. Amazon API Gateway

#### 1.3.1. Tổng quan
Amazon API Gateway là dịch vụ quản lý cổng giao tiếp API, đóng vai trò là điểm tiếp nhận tập trung để kết nối các ứng dụng bên ngoài (Client/Frontend) với hệ thống xử lý bên trong AWS.

#### 1.3.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Phân loại API** | • **`HTTP API`:** Tối ưu cho kiến trúc Serverless hiện đại cần độ trễ thấp, chi phí rẻ và tích hợp trực tiếp với AWS Lambda.<br>• **`REST API`:** Cung cấp đầy đủ tính năng quản trị nâng cao như chuyển đổi dữ liệu, giới hạn lưu lượng, API Keys và bộ nhớ đệm. |
| **Lambda Proxy Integration** | Đóng gói toàn bộ thông tin của HTTP request từ người dùng (Method, Headers, Path, Query String, Request Body) thành một đối tượng JSON (`event`) và chuyển cho hàm Lambda xử lý. |
| **Tiếp nhận Request Body & Query Parameters** | • **`Request Body`:** Tiếp nhận dữ liệu đầu vào ở dạng chuỗi JSON đối với các yêu cầu gửi dữ liệu như phương thức `POST`.<br>• **`queryStringParameters`:** Tự động phân tích các tham số truyền trực tiếp trên đường dẫn URL sau dấu `?` (ví dụ: `?key1=value1&key2=value2`) thành từ điển trong đối tượng `event`. |

#### 1.3.3. Lựa chọn áp dụng
- **Chọn `REST API` kết hợp hai phương thức `POST` và `GET`:** Sử dụng `REST API` tương thích với AWS Academy Learner Lab để mở hai endpoint: phương thức `POST` (đọc `Request Body`) nhận dữ liệu tạo đơn mới và phương thức `GET` (đọc `queryStringParameters`) xử lý liên kết `Approve` / `Reject` gắn sẵn `taskToken` từ email.
- **Bật chế độ `Lambda Proxy Integration`:** Giúp hàm Lambda nhận đầy đủ đối tượng `event` và chủ động trả về mã trạng thái HTTP (`201`, `200`, `400`, `409`) kèm thông báo phản hồi trực tiếp cho người dùng mà không cần cấu hình lớp ánh xạ trung gian.

---

### 1.4. Dịch vụ quản lý phân quyền (AWS IAM)

AWS Identity and Access Management (IAM) quản lý định danh và kiểm soát quyền truy cập giữa các dịch vụ AWS. Thay vì lưu khóa truy cập tĩnh (`Access Key`) trong mã nguồn, các dịch vụ tính toán và điều phối (`Lambda`, `Step Functions`) xác thực và gọi tới `DynamoDB`, `SNS` thông qua cơ chế IAM Role tạm thời. 

Trong thiết kế thực tế, mỗi thành phần sẽ có một Role riêng theo nguyên tắc đặc quyền tối thiểu (Least Privilege). Tuy nhiên, do môi trường AWS Academy Learner Lab hạn chế quyền tạo mới hoặc chỉnh sửa IAM Role/Policy, nhóm sử dụng chung vai trò chuẩn được cấp sẵn là `LabRole` (đảm bảo bao gồm các quyền tương tác với `DynamoDB`, `Lambda`, `SNS` và `CloudWatch Logs`).

## 2. Nhóm dịch vụ điều phối và thông báo

### 2.1. AWS Step Functions

#### 2.1.1. Tổng quan về AWS Step Functions

AWS Step Functions là dịch vụ điều phối quy trình làm việc Serverless. Thay vì tự viết code điều hướng phức tạp để gọi nối tiếp các hàm, bắt lỗi hay chờ phản hồi từ hệ thống khác, Step Functions giúp người dùng kết nối và sắp xếp thứ tự hoạt động của nhiều dịch vụ AWS khác nhau thành một quy trình hoàn chỉnh. Toàn bộ quy trình được định nghĩa bằng ngôn ngữ Amazon States Language (ASL) dưới định dạng JSON, giúp trực quan hóa luồng thực thi và theo dõi trạng thái xử lý theo thời gian thực.

#### 2.1.2. Thành phần và cơ chế cốt lõi

| Thành phần | Chức năng |
|:---|:---|
| **Nhóm trạng thái (`States`)** | Điều khiển từng bước di chuyển của dữ liệu JSON trong luồng:<br>• **`Task`:** Gọi hàm Lambda hoặc API dịch vụ AWS để xử lý tác vụ.<br>• **`Choice`:** Rẽ nhánh theo điều kiện của biến đầu vào.<br>• **`Succeed`:** Dừng toàn bộ luồng thực thi và đánh dấu tiến trình hoàn thành thành công.<br>• **`Fail`:** Dừng toàn bộ luồng thực thi và đánh dấu tiến trình thất bại (kèm mã lỗi `Error` và nguyên nhân `Cause`).<br>• **`Pass`:** Chuyển tiếp đầu vào thành đầu ra (hoặc chèn thêm dữ liệu JSON tĩnh) mà không gọi dịch vụ bên ngoài.<br>• **`Wait`:** Tạm dừng thực thi theo khoảng thời gian hoặc mốc thời gian định sẵn.<br>• **`Parallel`:** Chạy đồng thời nhiều nhánh độc lập. |
| **Xử lý lỗi (`Retry` & `Catch`)** | Đảm bảo hệ thống tự phục hồi hoặc chuyển hướng an toàn khi gặp sự cố:<br>• **`Retry`:** Tự động gọi lại bước bị lỗi với thời gian giãn cách tăng dần khi gặp lỗi tạm thời.<br>• **`Catch`:** Bắt các lỗi không thể phục hồi hoặc quá thời gian chờ (`States.Timeout`) để điều hướng sang nhánh xử lý dự phòng. |
| **Cơ chế Callback (`.waitForTaskToken`)** | Cho phép tạm dừng tiến trình (tối đa 1 năm) để chờ tác vụ bên ngoài hoặc sự phê duyệt của con người xử lý xong. Step Functions sinh một mã `TaskToken` duy nhất, truyền ra bên ngoài rồi tạm dừng (không tốn phí chờ) cho đến khi nhận lại đúng token này qua API `SendTaskSuccess` hoặc `SendTaskFailure`. |
| **Phân loại Workflow** | • **`Standard Workflow`:** Chạy tối đa 1 năm, đảm bảo thực thi chính xác một lần, hỗ trợ `.waitForTaskToken` và tính phí theo số lần chuyển trạng thái.<br>• **`Express Workflow`:** Tối ưu cho tác vụ tốc độ cao dưới 5 phút, thực thi ít nhất một lần với loại bất đồng bộ hoặc tối đa một lần với loại đồng bộ. Không hỗ trợ `.waitForTaskToken`. |

#### 2.1.3. Phân tích và lựa chọn áp dụng cho đồ án

Dựa trên nghiệp vụ phê duyệt đơn nghỉ phép và giới hạn của môi trường AWS Academy Learner Lab, nhóm phân tích và lựa chọn `Standard Workflow` vì:
- **Thời gian thực thi dài (lên tới 1 năm):** Quy trình duyệt đơn phụ thuộc vào thời gian phản hồi thực tế của quản lý (có thể kéo dài nhiều giờ hoặc qua ngày), vượt quá giới hạn tối đa 5 phút của `Express Workflow`.
- **Hỗ trợ cơ chế chờ phản hồi từ con người (`.waitForTaskToken`):** Cho phép State Machine tạm dừng mà không tốn phí trong lúc chờ quản lý bấm liên kết duyệt qua email, đồng thời kết hợp với `Catch` (`States.Timeout`) để tự động chuyển hướng sang nhánh xử lý đơn quá hạn (Overdue) — tính năng mà `Express Workflow` không hỗ trợ.
- **Hỗ trợ điều phối quy trình có lịch sử thực thi rõ ràng:** `Standard Workflow` đảm bảo rằng mỗi trạng thái sẽ chỉ thực thi chính xác một lần ở tầng điều phối, khác với cơ chế At-least-once (loại bất đồng bộ) của `Express Workflow`. Tuy nhiên, để tránh việc cập nhật dữ liệu hoặc gửi thông báo bị trùng do các tác động bên ngoài khi retry, hệ thống cần phải kết hợp kiểm tra trạng thái đơn trên DynamoDB, cập nhật dữ liệu có điều kiện và thiết kế các bước xử lý lặp lại sao  an toàn.
- **Theo dõi lịch sử trực quan:** Lưu lại toàn bộ lịch sử chuyển trạng thái của quy trình qua các nhánh (`Choice`, `Parallel`) giúp dễ dàng kiểm thử và tìm lỗi.

---
### 2.2. Amazon SNS

#### 2.2.1. Tổng quan về Amazon SNS

Amazon SNS là dịch vụ truyền tin Serverless theo mô hình Publish/Subscribe (Pub/Sub), giúp phân tách các thành phần hệ thống bằng cách phân phối thông điệp đồng thời từ một nguồn phát tới nhiều điểm nhận với độ trễ thấp. Dịch vụ hỗ trợ hai luồng giao tiếp chính: 
- A2A (Application-to-Application — đẩy dữ liệu tới Lambda, SQS, HTTP/HTTPS)
- A2P (Application-to-Person — gửi thông báo trực tiếp tới người dùng qua Email, SMS hoặc Mobile Push).

---
#### 2.2.2. Thành phần và cơ chế cốt lõi

| Thành phần | Chức năng |
|:---|:---|
| **Topic & Subscription** | • **`Topic`:** Kênh giao tiếp trung gian tiếp nhận thông điệp từ nguồn phát (Publisher).<br>• **`Subscription`:** Điểm đích (Subscriber) đăng ký lắng nghe Topic để nhận bản sao thông điệp khi có sự kiện mới (với giao thức Email, người nhận cần xác nhận liên kết để chuyển sang trạng thái `Confirmed`). |
| **Phân loại Topic** | • **`Standard Topic`:** Thông lượng gần như không giới hạn, đảm bảo gửi tin ít nhất một lần theo thứ tự tương đối.<br>• **`FIFO Topic`:** Đảm bảo thứ tự tuyệt đối (First-In-First-Out) và chống trùng lặp dữ liệu, chỉ hỗ trợ đẩy tin tới Amazon SQS (Standard và FIFO), không hỗ trợ giao thức Email hay HTTP/HTTPS. |
| **Message Filtering** | Thiết lập bộ lọc trên từng Subscription dựa theo thuộc tính tin nhắn, đồ án hiện chưa dùng, có thể áp dụng nếu cần phân tuyến email động theo từng người nhận. |

#### 2.2.3. Phân tích và lựa chọn áp dụng cho đồ án
Dựa trên nghiệp vụ thông báo phê duyệt đơn nghỉ phép, nhóm phân tích và lựa chọn `Standard Topic` (giao thức Email — luồng A2P) vì:
- **Phù hợp với giao thức Email:** `FIFO Topic` chỉ hỗ trợ đẩy tin tới Amazon SQS (Standard và FIFO), không hỗ trợ giao thức Email hay HTTP/HTTPS, trong khi đồ án cần gửi thông báo trực tiếp tới hộp thư của quản lý và nhân viên nên bắt buộc sử dụng `Standard Topic`.
- **Tối ưu cho nội dung thông báo gọn nhẹ:** Kích thước email thông báo kèm liên kết phê duyệt (`Approve` / `Reject` gắn `taskToken`) rất nhỏ, nằm gọn trong giới hạn tối đa 256 KB/thông điệp của SNS.
- **Tích hợp bất đồng bộ với Step Functions:** Khi kết hợp cùng cơ chế `.waitForTaskToken`, SNS đóng vai trò cầu nối chuyển tiếp mã `TaskToken` từ luồng điều phối sang email quản lý, tách rời hoàn toàn bước gửi thông báo khỏi logic xử lý nghiệp vụ.

---

## Tài liệu tham khảo

1. **AWS Step Functions — Developer Guide (Welcome):** https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html 
2. **AWS Step Functions — Standard and Express workflows:** https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html
3. **AWS Step Functions — Wait for a Callback with Task Token (`.waitForTaskToken`):** https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html 
4. **AWS Lambda — Developer Guide (Welcome):** https://docs.aws.amazon.com/lambda/latest/dg/welcome.html 
5. **AWS Lambda — Quotas and Concurrent Executions:** https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html 
6. **Amazon API Gateway — Developer Guide (Welcome):** https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html 
7. **Amazon DynamoDB — Developer Guide (Introduction):** https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html 
8. **Amazon DynamoDB — Read/Write Capacity Modes (On-Demand vs. Provisioned):** https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/capacity-mode.html 
9. **Amazon SNS — Developer Guide (Welcome):** https://docs.aws.amazon.com/sns/latest/dg/welcome.html
10. **Amazon SNS — Features and Capabilities (Standard vs. FIFO Topics & A2P):** https://docs.aws.amazon.com/sns/latest/dg/welcome-features.html
11. **Amazon SNS — Message Ordering and Deduplication Using FIFO Topics:** https://docs.aws.amazon.com/sns/latest/dg/sns-fifo-topics.html
12. **AWS IAM — User Guide (What is IAM?):** https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html
