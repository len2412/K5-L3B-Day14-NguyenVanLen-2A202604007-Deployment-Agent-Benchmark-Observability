# Day 14 Lab — Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Phát hiện anti-patterns

1. **Ghi cứng thông tin bí mật trong mã nguồn.** [`develop/app.py`, dòng 17–18](01-localhost-vs-production/develop/app.py#L17-L18) chứa khóa API mẫu và chuỗi kết nối mẫu có mật khẩu. Nếu dùng thông tin thật theo cách này, chúng sẽ bị lộ khi đẩy mã lên GitHub và có thể còn trong lịch sử Git. Bản production đọc khóa API từ biến môi trường trong [`production/config.py`, dòng 26–32](01-localhost-vs-production/production/config.py#L26-L32).
2. **Ghi cứng địa chỉ và cổng của máy chủ.** [`develop/app.py`, dòng 49–52](01-localhost-vs-production/develop/app.py#L49-L52) lắng nghe trên `localhost:8000`, nên chỉ nhận kết nối qua loopback. Khi chạy trong container, proxy bên ngoài container sẽ không kết nối được. Bản production dùng `settings.host` và `settings.port` trong [`production/app.py`, dòng 194–198](01-localhost-vs-production/production/app.py#L194-L198). Hai giá trị này đọc từ `HOST` và `PORT`, với mặc định là `0.0.0.0` và `8000`.
3. **Bật tự động tải lại mỗi khi khởi chạy.** [`develop/app.py`, dòng 53](01-localhost-vs-production/develop/app.py#L53) đặt `reload=True`, phù hợp khi sửa code trên máy cá nhân. Khi triển khai, việc theo dõi file tốn tài nguyên và thay đổi file có thể làm tiến trình phục vụ khởi động lại. Bản production điều khiển `reload` qua biến môi trường `DEBUG`, mặc định là `false` trong [`production/config.py`, dòng 19](01-localhost-vs-production/production/config.py#L19).
4. **Dùng `print()` để ghi cả khóa và nội dung yêu cầu.** [`develop/app.py`, dòng 33–38](01-localhost-vs-production/develop/app.py#L33-L38) in câu hỏi, câu trả lời và khóa API. Dữ liệu nhạy cảm có thể đi vào hệ thống thu thập log. Bản production ghi tên sự kiện và độ dài câu hỏi hoặc câu trả lời trong [`production/app.py`, dòng 110–122](01-localhost-vs-production/production/app.py#L110-L122).
5. **Thiếu endpoint kiểm tra trạng thái.** [`develop/app.py`, dòng 25–43](01-localhost-vs-production/develop/app.py#L25-L43) chỉ khai báo `/` và `/ask`. Bản production có [`/health`, dòng 135–149](01-localhost-vs-production/production/app.py#L135-L149) để kiểm tra ứng dụng còn phản hồi và [`/ready`, dòng 152–161](01-localhost-vs-production/production/app.py#L152-L161) để báo ứng dụng đã sẵn sàng nhận lưu lượng. Hai tín hiệu giúp nền tảng quyết định khi nào cần khởi động lại tiến trình và khi nào có thể chuyển yêu cầu đến ứng dụng.
6. **Thiếu logic dọn dẹp ở cấp ứng dụng khi tắt máy chủ.** Bản develop tạo `FastAPI` mà không khai báo `lifespan` tại [`develop/app.py`, dòng 13](01-localhost-vs-production/develop/app.py#L13). Khi triển khai phiên bản mới, ứng dụng cần cho yêu cầu đang xử lý có thời gian hoàn tất và dọn dẹp tài nguyên trước khi thoát. Bản production dựa vào Uvicorn để xử lý graceful shutdown và dùng [`lifespan`, dòng 61–74](01-localhost-vs-production/production/app.py#L61-L74) để cập nhật trạng thái sẵn sàng và ghi log lúc tắt.

### Exercise 1.2: Chạy basic version
**Chạy test**:
```bash
curl http://localhost:8000/ask -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "Hello"}'
  ```
**cho kết quả**:
```bash
{
    "detail":
    [{
        "type":"missing",
        "loc":["query","question"],
        "msg":"Field required",
        "input":null}
    ]}
```
**Kết luận**: basic version không phù hợp cho production.

### Exercise 1.3: So sánh với advanced version
**Chạy test**:
```bash
cd ../production
cp .env.example .env
pip install -r requirements.txt
python app.py
```
**Kết quả**:
```bash
{
    "question":"Hello",
    "answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé.",
    "model":"gpt-4o-mini"
}
```
**Nhiệm vụ:** So sánh 2 files `app.py`. Điền vào bảng:

| Feature | Basic | Advanced | Tại sao quan trọng? |
|---------|-------|----------|---------------------|
| Config | Ghi cứng khóa API mẫu, `localhost`, cổng `8000` và `reload=True` trong mã nguồn. | Đọc khóa API, `HOST`, `PORT` và `DEBUG` từ biến môi trường qua `Settings`. `DEBUG` mặc định là `false`. | Có thể dùng cùng một bản build ở local, staging và production, đổi cấu hình hoặc xoay vòng khóa mà không cần sửa mã nguồn. |
| Health check | Chỉ có hai endpoint `/` và `/ask`. | `GET /health` báo ứng dụng còn phản hồi. `GET /ready` trả `200` khi `is_ready` là `True` và `503` khi là `False`. | Nền tảng có thể kiểm tra tiến trình còn hoạt động, còn bộ cân bằng tải có thể dựa vào readiness để chuyển yêu cầu đến instance đã sẵn sàng. |
| Logging | Dùng `print()` để in câu hỏi, câu trả lời và khóa API mẫu. | Dùng `logging` với mức log theo cấu hình. Sự kiện request và response ghi tên sự kiện cùng độ dài dữ liệu bằng `json.dumps()`. | Dễ lọc log theo mức và sự kiện khi điều tra lỗi, đồng thời giảm nguy cơ đưa nội dung nhạy cảm vào hệ thống thu thập log. |
| Shutdown | Dựa vào cơ chế tắt mặc định của Uvicorn. | Uvicorn xử lý graceful shutdown. Hàm `lifespan` của ứng dụng đặt `is_ready=False` và ghi log khi tắt. | Cho các yêu cầu đang xử lý thời gian hoàn tất, giúp giảm lỗi khi triển khai phiên bản mới hoặc khi dừng một instance. |

## Part 2: Docker Containerization (45 phút)
### Exercise 2.1: Dockerfile cơ bản
1. **Base image**: là Image nền chứa môi trường và các công cụ có sẵn để xây dựng Docker image.
2. **Working directory**: Thư mục làm việc mặc định bên trong container. Ví dụ: WORKDIR /app.
3. **Tại sao COPY requirements.txt trước**: Để tận dụng Docker layer cache, tránh phải cài lại dependencies mỗi khi source code thay đổi.
4. **CMD vs ENTRYPOINT**:
    - CMD: Cung cấp lệnh hoặc tham số mặc định, dễ dàng ghi đè khi docker run.
    - ENTRYPOINT: Xác định lệnh chính của container, chỉ ghi đè bằng --entrypoint

### Exercise 2.2: Build và run

- Image đã build: `my-agent:develop`
- Container chạy trên cổng: `8000`
- Kết quả gọi `POST /ask`:
```bash
{"answer":"Container là cách đóng gói app để chạy ở mọi nơi. Build once, run anywhere!"}
```
- Kích thước image develop: 426MB

### Exercise 2.3: Multi-stage build
1\. **Stage 1 – Builder:** Cài đặt các công cụ phục vụ build (`gcc`, `libpq-dev`) và Python dependencies từ `requirements.txt` vào `/root/.local`.

2\. **Stage 2 – Runtime:** Chỉ copy dependencies đã cài đặt và source code từ builder và build context, tạo non-root user, cấu hình healthcheck và khởi chạy ứng dụng bằng Uvicorn.

3\. **Tại sao image nhỏ hơn?** Sử dụng base image `python:3.11-slim` và loại bỏ các công cụ build không cần thiết. Image cuối cùng chỉ chứa những thành phần cần để chạy ứng dụng size = 57.4MB.

### Exercise 2.4: Docker Compose stack

**Sơ đồ các service**

```mermaid
flowchart LR
    Client -->|HTTP cổng 80| Nginx
    Nginx -->|Proxy qua cổng 8000| Agent[FastAPI agent]
    Agent -.-> Redis
    Agent -.-> Qdrant
```

Client gọi `localhost:80`, Nginx chuyển tiếp yêu cầu đến `agent:8000` qua mạng nội bộ của Compose. Hai đường nét đứt biểu thị phụ thuộc lúc khởi động. Compose đợi Redis (`redis:6379`) và Qdrant (`qdrant:6333`) qua health check trước khi khởi động agent. Endpoint `/ask` trong bài này tạo câu trả lời bằng mock LLM. [Docker Compose](02-docker/production/docker-compose.yml#L20-L40) · [Cấu hình Nginx](02-docker/production/nginx/nginx.conf#L13-L16)

**Lệnh kiểm tra qua Nginx**

```bash
curl -i http://localhost/health
curl -i -X POST http://localhost/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Explain microservices"}'
```

**Kết quả `GET /health`**

```http
HTTP/1.1 200 OK
Server: nginx
Date: Thu, 26 Nov 2026 08:38:27 GMT
Content-Type: application/json
Content-Length: 96
Connection: keep-alive
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block

{"status":"ok","uptime_seconds":17.0,"version":"2.0.0","timestamp":"2026-11-26T08:38:27.642848"}
```

**Kết quả `POST /ask`**

```http
HTTP/1.1 200 OK
Server: nginx
Date: Thu, 26 Nov 2026 08:38:27 GMT
Content-Type: application/json
Content-Length: 95
Connection: keep-alive
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block

{"answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé."}
```

Cả hai yêu cầu qua Nginx đều trả `200 OK`. `/health` báo `status: ok` và `/ask` trả câu trả lời từ mock LLM.

## Part 3: Cloud Deployment (45 phút)


## AI log

- **Exercise 1.1** — Đã nhờ Codex đọc hai bản develop và production, giải thích các anti-pattern và dẫn dòng mã tương ứng. Codex đối chiếu bằng cách đọc mã nguồn. Phần tự kiểm tra và chỉnh sửa của học viên sẽ được bổ sung sau khi đối chiếu lại các dòng đã dẫn.
- **Exercise 1.3** — Đã nhờ Codex điền bảng so sánh. Codex đối chiếu `develop/app.py`, `production/app.py` và `production/config.py` để mô tả cấu hình, kiểm tra trạng thái, ghi log và quá trình tắt. Phần tự kiểm tra của học viên sẽ được bổ sung sau khi đối chiếu lại với mã nguồn.
- **Exercise 2.4** — Học viên tự chạy hai lệnh `curl` qua Nginx và cung cấp kết quả thực tế. Codex dựa vào cấu hình Compose và Nginx để vẽ sơ đồ, rồi định dạng lại hai phản hồi trong báo cáo.
