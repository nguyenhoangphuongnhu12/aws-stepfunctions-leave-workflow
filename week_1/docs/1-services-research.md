# Tuần 1 - Nghiên cứu các dịch vụ DynamoDB, Lambda, API Gateway, Step Functions, SNS

**Ngày chuẩn bị:** 07/12/2026. Tài liệu tổng hợp cơ sở lý thuyết, nguyên lý hoạt động và các thông số kỹ thuật quan trọng của những dịch vụ AWS được sử dụng trong kiến trúc Serverless.

**Nhóm thực hiện:**
- Huỳnh Trương Tuyết Như - 24110041 (tối thiểu 8h/tuần)
- Nguyễn Hoàng Phương Như - 24110042 (tối thiểu 8h/tuần)

**Môi trường áp dụng:** AWS Academy Learner Lab

**Cấu hình dự án:** Vùng triển khai `us-east-1`, sử dụng `LabRole`, gắn thẻ `Project = LeaveWorkflow` và `Owner = 24110041_24110042`

## 1. Nhóm dịch vụ tiếp nhận, xử lý và lưu trữ

### 1.1. Amazon DynamoDB

#### 1.1.1. Tổng quan
Amazon DynamoDB là dịch vụ cơ sở dữ liệu NoSQL phi máy chủ (Serverless) dạng Key-Value và tài liệu, được quản lý hoàn toàn bởi AWS với hiệu năng truy xuất ổn định ở mức mili-giây.

#### 1.1.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Cấu trúc dữ liệu (`Table`, `Item`, `Attribute`)** | Dữ liệu được tổ chức theo bảng (`Table`), bản ghi (`Item`) và thuộc tính (`Attribute`). DynamoDB hỗ trợ mô hình phi lược đồ Schemaless, cho phép các bản ghi trong cùng một bảng không bắt buộc phải có số lượng thuộc tính giống nhau. |
| **Khóa chính (`Primary Key`)** | • **`Partition Key` (Khóa phân vùng):** Khóa chính đơn gồm một thuộc tính, DynamoDB đưa giá trị khóa qua hàm băm nội bộ để xác định phân vùng lưu trữ vật lý và truy xuất trực tiếp bản ghi mà không cần quét toàn bảng.<br>• **`Composite Primary Key`:** Kết hợp Partition Key và Sort Key, dùng khi cần lưu nhiều bản ghi chung khóa phân vùng và truy vấn theo thứ tự. |
| **Chế độ cấp phát năng lực (`Capacity Modes`)** | • **`Provisioned Mode`:** Cấu hình trước số đơn vị đọc (`RCU`) và ghi (`WCU`) mỗi giây, phù hợp hệ thống có lưu lượng ổn định, dự đoán được.<br>• **`On-demand Mode`:** Tự động mở rộng hoặc thu hẹp theo lưu lượng thực tế và tính phí theo từng lượt đọc/ghi phát sinh, tối ưu cho lưu lượng rời rạc hoặc thử nghiệm. |
| **Nhóm thao tác API cơ bản** | • **`PutItem`:** Thêm mới một bản ghi (hoặc ghi đè toàn bộ nếu trùng khóa chính).<br>• **`GetItem`:** Đọc chính xác một bản ghi dựa trên khóa chính.<br>• **`UpdateItem`:** Cập nhật một hoặc nhiều thuộc tính của bản ghi; nếu khóa chưa tồn tại, thao tác có thể tạo bản ghi mới. Có thể dùng điều kiện (`ConditionExpression`) để chỉ cho phép cập nhật bản ghi đã tồn tại.<br>• **`Query` & `Scan`:** `Query` tìm kiếm hiệu quả theo khóa chính, `Scan` duyệt toàn bộ bảng (tốn nhiều tài nguyên và chi phí hơn). |

#### 1.1.3. Lựa chọn áp dụng
- **Khóa chính đơn (`Partition Key` là `requestId`):** Mỗi đơn nghỉ phép được định danh duy nhất bằng `requestId`, giúp truy xuất và cập nhật trực tiếp từng bản ghi qua `GetItem` và `UpdateItem` ở mức mili-giây mà không cần dùng thao tác `Scan`.
- **Chế độ `On-demand Mode`:** Hệ thống duyệt đơn nội bộ có lưu lượng phát sinh rời rạc theo từng lượt nộp hoặc duyệt đơn; chế độ này giúp đáp ứng tức thời mà không tốn chi phí duy trì `RCU`/`WCU` khi nhàn rỗi.
- **Mô hình `Schemaless` & `UpdateItem`:** Cho phép bổ sung linh hoạt các thuộc tính phát sinh theo từng bước xử lý (như `taskToken`, `decision`, `updatedAt`) mà không cần thay đổi cấu trúc bảng.

---

### 1.2. AWS Lambda

#### 1.2.1. Tổng quan

AWS Lambda là dịch vụ điện toán hướng sự kiện cho phép thực thi mã nguồn trực tiếp mà không cần khởi tạo, cấu hình hay bảo trì máy chủ ảo (EC2).

#### 1.2.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Lambda Function & Trigger** | Mã nguồn được đóng gói thành các Lambda Function độc lập. Hàm chỉ khởi chạy khi nhận tín hiệu kích hoạt (Trigger/Event) từ dịch vụ khác (như HTTP request từ API Gateway hoặc một bước từ Step Functions). AWS Lambda tự quản lý môi trường thực thi; môi trường này có thể được tái sử dụng giữa các lần gọi để giảm thời gian khởi tạo. |
| **Runtime & AWS SDK** | Hỗ trợ nhiều ngôn ngữ lập trình phổ biến (Python, Node.js, Java, C#) kèm bộ thư viện **AWS SDK** (ví dụ: `boto3` trên Python) để gọi API tương tác trực tiếp với các dịch vụ AWS khác. |
| **Execution Role (IAM Role)** | Vai trò cấp quyền cho phép hàm Lambda đọc/ghi dữ liệu sang các dịch vụ đích như DynamoDB, SNS hoặc Step Functions mà không cần lưu khóa bí mật trong mã nguồn. |
| **Environment Variables, Timeout & Memory** | • **`Environment Variables`:** Cặp khóa–giá trị truyền vào môi trường chạy của hàm, giúp tách biệt thông tin cấu hình (tên bảng, ARN) khỏi mã nguồn.<br>• **`Timeout & Memory`:** Thời gian chạy tối đa cho mỗi lần gọi hàm (tối đa 15 phút) và dung lượng bộ nhớ cấp phát (từ 128 MB đến 10.240 MB). |

#### 1.2.3. Lựa chọn áp dụng
- **Tách hàm theo nguyên tắc đơn nhiệm (*Single Responsibility*):** Mỗi tác vụ nghiệp vụ (tiếp nhận đơn mới, gửi thông báo kèm `TaskToken`, nhận phản hồi duyệt từ quản lý, cập nhật kết quả) được tách thành một Lambda Function riêng để dễ kiểm thử và bảo trì.
- **Runtime Python cùng thư viện `boto3`:** Tận dụng cú pháp gọn nhẹ, thời gian khởi chạy nhanh và bộ SDK `boto3` tích hợp sẵn để gọi các API `put_item`, `update_item`, `sns.publish`, `send_task_success` và `send_task_failure`.
- **Cấu hình qua `Environment Variables`:** Lưu trữ tên bảng DynamoDB và ARN của SNS Topic, State Machine trong biến môi trường để tách biệt cấu hình khỏi mã nguồn.

---

### 1.3. Amazon API Gateway

#### 1.3.1. Tổng quan
Amazon API Gateway là dịch vụ quản lý cổng giao tiếp API, đóng vai trò điểm tiếp nhận tập trung để kết nối các ứng dụng bên ngoài (Client/Frontend) với hệ thống xử lý phía sau trên AWS.

#### 1.3.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Phân loại API** | • **`HTTP API`:** Tối ưu cho kiến trúc Serverless hiện đại cần độ trễ thấp, chi phí rẻ và tích hợp trực tiếp với AWS Lambda.<br>• **`REST API`:** Cung cấp đầy đủ tính năng quản trị nâng cao như chuyển đổi dữ liệu, giới hạn lưu lượng, API Keys và bộ nhớ đệm. |
| **Lambda Proxy Integration** | Đóng gói toàn bộ thông tin của yêu cầu HTTP từ người dùng (Method, Headers, Path, Query String, Request Body) thành một đối tượng JSON chuẩn (`event`) và chuyển thẳng sang hàm Lambda xử lý. |
| **Tiếp nhận Request Body & Query Parameters** | • **`Request Body`:** Tiếp nhận dữ liệu đầu vào ở dạng chuỗi JSON đối với các yêu cầu gửi dữ liệu như phương thức `POST`.<br>• **`queryStringParameters`:** Tự động phân tích các tham số truyền trực tiếp trên đường dẫn URL sau dấu `?` (ví dụ: `?key1=value1&key2=value2`) thành từ điển bên trong đối tượng `event`. |

#### 1.3.3. Lựa chọn áp dụng
- **Chọn `REST API` kết hợp hai phương thức `POST` và `GET`:** Sử dụng `REST API` (tương thích hoàn toàn với AWS Academy Learner Lab) để mở hai điểm cuối tách biệt: phương thức `POST` (đọc `Request Body`) nhận dữ liệu tạo đơn mới và phương thức `GET` (đọc `queryStringParameters`) xử lý liên kết `Approve` / `Reject` gắn sẵn `taskToken` từ email.
- **Bật chế độ `Lambda Proxy Integration`:** Giúp hàm Lambda nhận trọn vẹn đối tượng `event` và chủ động trả về mã trạng thái HTTP (`200`, `400`) kèm thông báo phản hồi trực tiếp cho người dùng mà không cần cấu hình lớp ánh xạ trung gian.

---

### 1.4. Dịch vụ quản lý phân quyền (AWS IAM)

AWS Identity and Access Management (IAM) quản lý định danh và phân quyền truy cập giữa các dịch vụ AWS theo nguyên tắc đặc quyền tối thiểu (*Least Privilege*). Thay vì lưu khóa truy cập tĩnh (Access Key) trong mã nguồn, các dịch vụ như Lambda và Step Functions giao tiếp với DynamoDB và SNS thông qua IAM Role. Trong môi trường AWS Academy Learner Lab, nhóm sử dụng vai trò chuẩn được cấp sẵn là `LabRole`.

---

### 1.5. Amazon S3

#### 1.5.1. Tổng quan
Amazon Simple Storage Service (Amazon S3) là dịch vụ lưu trữ đối tượng (Object Storage) trên AWS. Dữ liệu được lưu dưới dạng các đối tượng (Object) bên trong thùng chứa (Bucket); mỗi Object bao gồm dữ liệu gốc, khóa định danh (Key) và có thể đi kèm siêu dữ liệu (Metadata). S3 phù hợp để lưu trữ tệp tin và tài liệu, không thay thế cơ sở dữ liệu dùng để truy vấn trạng thái nghiệp vụ.

#### 1.5.2. Thành phần và cơ chế cốt lõi

| Thành phần | Nguyên lý hoạt động |
| :--- | :--- |
| **Bucket và Object** | Bucket là vùng chứa cấp cao nhất; Object là tệp dữ liệu được lưu kèm một khóa định danh duy nhất bên trong Bucket. Tên Bucket phải tuân theo quy tắc đặt tên duy nhất trên toàn cầu của S3. |
| **Key và Metadata** | Key là tên hoặc đường dẫn định danh Object trong Bucket; Metadata lưu thông tin mô tả đi kèm. Cấu trúc thư mục hiển thị trên giao diện thực chất được mô phỏng thông qua tiền tố (Prefix) của Key. |
| **Quyền truy cập** | Quyền truy xuất được kiểm soát thông qua IAM Policy, Bucket Policy và cấu hình chặn truy cập công khai (`Block all public access`). Hệ thống nên tắt hoàn toàn truy cập công khai nếu bài toán không yêu cầu chia sẻ tệp ra bên ngoài. |
| **Versioning và Mã hóa** | S3 hỗ trợ bật Versioning để lưu giữ nhiều phiên bản của cùng một Object và tự động mã hóa dữ liệu khi lưu trữ (*Server-Side Encryption*). Việc kích hoạt các tùy chọn này cần cân nhắc dựa trên yêu cầu bảo mật và ngân sách dự án. |

#### 1.5.3. Lựa chọn áp dụng cho đồ án
* **Lưu trữ gói triển khai và tài liệu dự án:** Nhóm khởi tạo bucket riêng tư `leave-approval-artifacts-24110041-24110042` tại vùng `us-east-1` (gắn thẻ `Project = LeaveWorkflow` và `Owner = 24110041_24110042`) theo kế hoạch Tuần 1 để lưu trữ gói mã nguồn Lambda và các tệp cấu hình hệ thống.
* **Phân tách vai trò với DynamoDB:** DynamoDB đảm nhận lưu trữ dữ liệu có cấu trúc phục vụ truy vấn trạng thái đơn nghỉ phép (`requestId`, `employeeId`, `status`, `taskToken`), còn S3 lưu các tệp tin nhị phân hoặc tài liệu tĩnh. Vì quy trình duyệt đơn hiện tại không yêu cầu nhân viên tải lên tệp đính kèm, S3 không nằm trong luồng xử lý giao dịch chính.
* **Kiểm soát bảo mật và chi phí:** Giữ Bucket ở chế độ riêng tư (`Block all public access`), chỉ cấp quyền truy cập thông qua `LabRole` và không tải lên các ảnh chụp chứa thông tin nhạy cảm.

## 2. Nhóm dịch vụ điều phối và thông báo

### 2.1. AWS Step Functions

#### 2.1.1. Tổng quan về AWS Step Functions

AWS Step Functions là dịch vụ điều phối quy trình làm việc phi máy chủ. Thay vì tự viết code điều hướng phức tạp để gọi nối tiếp các hàm, bắt lỗi hay chờ phản hồi từ hệ thống khác, Step Functions giúp người dùng kết nối và sắp xếp thứ tự hoạt động của nhiều dịch vụ AWS khác nhau thành một quy trình hoàn chỉnh. Toàn bộ quy trình được định nghĩa bằng ngôn ngữ Amazon States Language (ASL) dưới định dạng JSON, giúp trực quan hóa luồng thực thi và theo dõi trạng thái xử lý theo thời gian thực.

#### 2.1.2. Thành phần và cơ chế cốt lõi

| Thành phần | Chức năng |
|:---|:---|
| **Nhóm trạng thái (`States`)** | Điều khiển từng bước di chuyển của dữ liệu JSON trong luồng:<br>• **`Task`:** Gọi hàm Lambda hoặc API dịch vụ AWS để xử lý tác vụ.<br>• **`Choice`:** Rẽ nhánh luồng dựa trên điều kiện của biến đầu vào.<br>• **`Succeed`:** Dừng toàn bộ luồng thực thi và đánh dấu tiến trình hoàn thành thành công.<br>• **`Fail`:** Dừng toàn bộ luồng thực thi và đánh dấu tiến trình thất bại (kèm mã lỗi `Error` và nguyên nhân `Cause`).<br>• **`Pass`:** Chuyển tiếp đầu vào thành đầu ra (hoặc chèn thêm dữ liệu JSON tĩnh) mà không gọi dịch vụ bên ngoài.<br>• **`Wait`:** Tạm dừng thực thi theo khoảng thời gian hoặc mốc thời gian định sẵn.<br>• **`Parallel` & `Map`:** Chạy đồng thời nhiều nhánh độc lập (`Parallel`) hoặc lặp qua từng phần tử của mảng (`Map`) rồi gộp kết quả. |
| **Xử lý lỗi (`Retry` & `Catch`)** | Đảm bảo hệ thống tự phục hồi hoặc chuyển hướng an toàn khi gặp sự cố:<br>• **`Retry`:** Tự động gọi lại bước bị lỗi với thời gian giãn cách tăng dần khi gặp lỗi tạm thời.<br>• **`Catch`:** Bắt các lỗi không thể phục hồi hoặc quá thời gian chờ (`States.Timeout`) để điều hướng sang nhánh xử lý dự phòng. |
| **Cơ chế Callback (`.waitForTaskToken`)** | Cho phép tạm dừng tiến trình (tối đa 1 năm) để chờ tác vụ bên ngoài hoặc sự phê duyệt của con người xử lý xong. Step Functions sinh một mã `TaskToken` duy nhất, truyền ra bên ngoài rồi tạm dừng (không tốn phí chờ) cho đến khi nhận lại đúng token này qua API `SendTaskSuccess` hoặc `SendTaskFailure`. |
| **Phân loại Workflow** | • **`Standard Workflow`:** Chạy tối đa **1 năm**, đảm bảo thực thi chính xác một lần, hỗ trợ `.waitForTaskToken` và tính phí theo số lần chuyển trạng thái.<br>• **`Express Workflow`:** Tối ưu cho tác vụ tốc độ cao dưới **5 phút**, thực thi ít nhất một lần, không hỗ trợ `.waitForTaskToken`. |

#### 2.1.3. Phân tích và lựa chọn áp dụng cho đồ án

Từ đặc thù nghiệp vụ phê duyệt đơn nghỉ phép và giới hạn của môi trường AWS Academy Learner Lab, nhóm phân tích và lựa chọn `Standard Workflow` vì:
- **Thời gian thực thi dài (lên tới 1 năm):** Quy trình duyệt đơn phụ thuộc vào thời gian phản hồi thực tế của quản lý (có thể kéo dài nhiều giờ hoặc qua ngày), vượt quá giới hạn tối đa **5 phút** của `Express Workflow`.
- **Hỗ trợ cơ chế chờ phản hồi từ con người (`.waitForTaskToken`):** Cho phép State Machine tạm dừng mà không tốn phí trong lúc chờ quản lý bấm liên kết duyệt qua email, đồng thời kết hợp với `Catch` (`States.Timeout`) để tự động chuyển hướng sang nhánh xử lý đơn quá hạn (**Overdue**) — tính năng mà `Express Workflow` không hỗ trợ.
- **Hỗ trợ điều phối quy trình có lịch sử thực thi rõ ràng:** `Standard Workflow` đảm bảo thực thi trạng thái chính xác một lần ở tầng điều phối (khác với cơ chế *At-least-once* của `Express Workflow`). Tuy nhiên, để hạn chế cập nhật dữ liệu hoặc gửi thông báo trùng do các tác động bên ngoài khi thử lại (retry), hệ thống cần kết hợp kiểm tra trạng thái đơn trên DynamoDB, cập nhật có điều kiện và thiết kế xử lý lặp an toàn.
- **Theo dõi lịch sử trực quan:** Lưu lại toàn bộ lịch sử chuyển trạng thái qua các nhánh (`Choice`, `Parallel`) giúp dễ dàng kiểm thử và gỡ lỗi.

---
### 2.2. Amazon SNS

#### 2.2.1. Tổng quan về Amazon SNS

Amazon SNS là dịch vụ truyền tin phi máy chủ hoạt động theo mô hình Publish/Subscribe (Pub/Sub), giúp phân tách sự phụ thuộc chặt chẽ giữa các thành phần hệ thống bằng cách phân phối thông điệp đồng thời từ một nguồn phát tới nhiều điểm nhận với độ trễ thấp. Dịch vụ hỗ trợ hai luồng giao tiếp chính: 
- A2A (Application-to-Application — đẩy dữ liệu tới Lambda, SQS, HTTP/HTTPS)
- A2P (Application-to-Person — gửi thông báo trực tiếp tới người dùng qua Email, SMS hoặc Mobile Push).

---
#### 2.2.2. Thành phần và cơ chế cốt lõi

| Thành phần | Chức năng |
|:---|:---|
| **Topic & Subscription** | • **`Topic`:** Kênh giao tiếp trung gian tiếp nhận thông điệp từ nguồn phát (Publisher).<br>• **`Subscription`:** Điểm đích (Subscriber) đăng ký lắng nghe Topic để nhận bản sao thông điệp ngay khi có sự kiện mới (với giao thức Email, người nhận cần xác nhận liên kết để chuyển sang trạng thái `Confirmed`). |
| **Phân loại Topic** | • **`Standard Topic`:** Thông lượng gần như không giới hạn, đảm bảo gửi tin ít nhất một lần theo thứ tự tương đối.<br>• **`FIFO Topic`:** Đảm bảo thứ tự tuyệt đối (First-In-First-Out) và chống trùng lặp dữ liệu, chỉ hỗ trợ điểm đích là Amazon SQS. |
| **Message Filtering** | Thiết lập bộ lọc trên từng Subscription dựa theo thuộc tính tin nhắn, giúp mỗi điểm nhận chỉ tiếp nhận đúng các sự kiện liên quan thay vì phải xử lý toàn bộ tin từ Topic. |
| **Retry Policy & DLQ** | SNS có cơ chế thử lại khi việc phân phối thông điệp gặp lỗi theo chính sách áp dụng cho từng loại điểm nhận. Có thể cấu hình Dead-Letter Queue (DLQ — thường dùng Amazon SQS) để lưu các thông điệp không phân phối thành công, nếu mô hình tích hợp hỗ trợ. |

#### 2.2.3. Phân tích và lựa chọn áp dụng cho đồ án
Từ đặc thù nghiệp vụ thông báo phê duyệt đơn nghỉ phép, nhóm phân tích và lựa chọn `Standard Topic` (giao thức Email — luồng A2P) vì:
- **Phù hợp với giao thức Email:** `FIFO Topic` chỉ hỗ trợ kết nối với hàng đợi SQS, trong khi đồ án cần gửi thông báo trực tiếp tới hộp thư của quản lý và nhân viên nên bắt buộc sử dụng `Standard Topic`.
- **Tối ưu cho nội dung thông báo gọn nhẹ:** Kích thước email thông báo kèm liên kết phê duyệt (`Approve` / `Reject` gắn `taskToken`) rất nhỏ, nằm gọn trong giới hạn tối đa 256 KB/thông điệp của SNS.
- **Tích hợp bất đồng bộ với Step Functions:** Khi kết hợp cùng cơ chế `.waitForTaskToken`, SNS đóng vai trò cầu nối chuyển tiếp mã `TaskToken` từ luồng điều phối sang email quản lý, tách rời hoàn toàn bước gửi thông báo khỏi logic xử lý nghiệp vụ.
