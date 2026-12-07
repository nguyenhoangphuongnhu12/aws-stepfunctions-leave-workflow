# Nghiên cứu kỹ thuật các dịch vụ AWS cốt lõi

Tài liệu tổng hợp cơ sở lý thuyết, nguyên lý hoạt động và các thông số kỹ thuật quan trọng của những dịch vụ AWS được sử dụng trong kiến trúc Serverless.

---

## Phần 1: Nhóm dịch vụ tiếp nhận, xử lý và lưu trữ 

### 1. Amazon DynamoDB

Amazon DynamoDB là dịch vụ cơ sở dữ liệu NoSQL phi máy chủ (Serverless) dạng khóa–giá trị (Key-Value) và tài liệu (Document), được quản lý hoàn toàn bởi AWS với hiệu năng truy xuất ổn định ở mức mili-giây.

* **Cấu trúc bảng và Khóa chính (Primary Key):**
  * Dữ liệu trong DynamoDB được tổ chức theo **Table** (bảng), **Item** (bản ghi) và **Attribute** (thuộc tính). Các bản ghi trong cùng một bảng không bắt buộc phải có số lượng thuộc tính giống nhau (Schemaless).
  * **Partition Key (Khóa phân vùng):** Là khóa chính đơn gồm một thuộc tính. DynamoDB dùng giá trị của Partition Key đưa qua hàm băm nội bộ để xác định phân vùng lưu trữ vật lý, giúp truy xuất trực tiếp từng bản ghi theo khóa mà không cần quét toàn bảng.
  * **Composite Primary Key:** Gồm *Partition Key* kết hợp với *Sort Key* (khóa sắp xếp), dùng khi cần lưu nhiều bản ghi có chung khóa phân vùng và truy vấn theo khoảng hoặc thứ tự.
* **Chế độ cấp phát năng lực (Capacity Modes):**
  * **Provisioned Mode:** Người dùng cấu hình trước số đơn vị đọc (`RCU`) và ghi (`WCU`) mỗi giây; phù hợp với hệ thống có lưu lượng ổn định, dự đoán được.
  * **On-demand Mode:** Tự động mở rộng hoặc thu hẹp năng lực đáp ứng theo lưu lượng thực tế và chỉ tính phí trên từng lượt đọc/ghi phát sinh; phù hợp với ứng dụng có lưu lượng rời rạc, đột biến hoặc môi trường thử nghiệm để tránh chi phí duy trì khi nhàn rỗi.
* **Các nhóm thao tác API cơ bản:**
  * `PutItem`: Thêm mới một bản ghi (hoặc ghi đè toàn bộ nếu trùng khóa chính).
  * `GetItem`: Đọc chính xác một bản ghi dựa trên khóa chính.
  * `UpdateItem`: Chỉnh sửa giá trị của một hoặc vài thuộc tính cụ thể trên bản ghi đã tồn tại mà không làm ảnh hưởng các thuộc tính khác.
  * `Query` và `Scan`: `Query` tìm kiếm dữ liệu hiệu quả dựa trên giá trị khóa chính, trong khi `Scan` duyệt toàn bộ bảng (tốn nhiều tài nguyên và chi phí hơn).

---

### 2. AWS Lambda

AWS Lambda là dịch vụ điện toán hướng sự kiện (Event-driven Serverless Compute) cho phép thực thi mã nguồn trực tiếp mà không cần khởi tạo, cấu hình hay bảo trì máy chủ ảo (EC2).

* **Nguyên lý vận hành:**
  * Mã nguồn được đóng gói thành các **Lambda Function**. Hàm chỉ khởi chạy khi nhận được tín hiệu kích hoạt (Trigger/Event) từ một dịch vụ khác (như HTTP request từ API Gateway hoặc một bước thực thi từ Step Functions) và tự động giải phóng tài nguyên ngay khi hoàn tất.
  * Hỗ trợ nhiều ngôn ngữ lập trình phổ biến như Python, Node.js, Java, C# kèm bộ thư viện **AWS SDK** (ví dụ: `boto3` trên Python) để gọi API tương tác với các dịch vụ AWS khác.
* **Các thành phần cấu hình quan trọng:**
  * **Execution Role (IAM Role):** Vai trò cấp quyền cho phép hàm Lambda được phép đọc/ghi dữ liệu sang các dịch vụ đích như DynamoDB, SNS hoặc Step Functions.
  * **Environment Variables (Biến môi trường):** Cặp khóa–giá trị truyền vào môi trường chạy của hàm, giúp tách biệt thông tin cấu hình (tên bảng, ARN của dịch vụ) khỏi mã nguồn.
  * **Timeout & Memory:** Thời gian chạy tối đa cho mỗi lần gọi hàm (tối đa 15 phút) và dung lượng bộ nhớ cấp phát (từ 128 MB đến 10.240 MB).

---

### 3. Amazon API Gateway

Amazon API Gateway là dịch vụ quản lý cổng giao tiếp API, đóng vai trò điểm tiếp nhận tập trung để kết nối các ứng dụng bên ngoài (Client/Frontend) với hệ thống xử lý phía sau trên AWS.

* **Phân loại API phổ biến:**
  * **HTTP API:** Tối ưu cho các kiến trúc Serverless hiện đại cần độ trễ thấp, chi phí rẻ và tích hợp trực tiếp với AWS Lambda.
  * **REST API:** Cung cấp đầy đủ các tính năng quản trị nâng cao như chuyển đổi dữ liệu (Mapping Templates), giới hạn lưu lượng (Throttling), API Keys và bộ nhớ đệm (Caching).
* **Tích hợp Lambda Proxy Integration:**
  * Khi bật chế độ Proxy Integration, API Gateway đóng gói toàn bộ thông tin của yêu cầu HTTP từ người dùng (Method, Headers, Path, Query String, Request Body) thành một đối tượng JSON chuẩn (`event`) và chuyển thẳng sang hàm Lambda xử lý.
* **Tiếp nhận HTTP Request và bóc tách Query Parameters:**
  * Dữ liệu gửi lên qua phương thức `POST` thường nằm trong phần thân yêu cầu (**Request Body** ở dạng chuỗi JSON).
  * Các tham số truyền trực tiếp trên đường dẫn URL sau dấu `?` (ví dụ: `?key1=value1&key2=value2`) được API Gateway tự động phân tích thành từ điển **`queryStringParameters`** bên trong đối tượng `event`, giúp hàm Lambda dễ dàng đọc và xử lý các yêu cầu xác nhận hoặc lọc dữ liệu.

---

### 4. Dịch vụ hỗ trợ nền tảng (AWS IAM & Amazon S3)

* **AWS Identity and Access Management (IAM):** Dịch vụ quản lý định danh và phân quyền truy cập tài nguyên AWS theo nguyên tắc đặc quyền tối thiểu (*Least Privilege*). Thay vì lưu trữ khóa truy cập tĩnh (Access Key) trong mã nguồn, các dịch vụ AWS giao tiếp với nhau thông qua **IAM Role** (trong môi trường AWS Academy Learner Lab sử dụng vai trò chuẩn có sẵn là `LabRole`).
* **Amazon Simple Storage Service (Amazon S3):** Dịch vụ lưu trữ đối tượng (Object Storage) có độ bền dữ liệu cao. Dữ liệu được lưu dưới dạng các tệp (Object) nằm trong các thùng chứa (**Bucket**), hỗ trợ cơ chế chặn truy cập công khai (*Block Public Access*) để bảo vệ mã nguồn triển khai và tài liệu cấu hình nội bộ.

---

## Phần 2: Nhóm dịch vụ điều phối luồng và thông báo 

*(Phần này do Phương Như bổ sung nội dung nghiên cứu lý thuyết về **AWS Step Functions** (Amazon States Language — ASL, các loại State như `Choice`, `Wait`, `Parallel`, cơ chế `Retry/Catch`), mẫu tích hợp **`.waitForTaskToken`** và **Amazon SNS**).*
