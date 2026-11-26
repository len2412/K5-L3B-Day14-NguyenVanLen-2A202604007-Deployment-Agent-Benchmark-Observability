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
1. **Base image** là `python:3.11`, cung cấp môi trường Python 3.11 cho image develop.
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

**So sánh kích thước đo được.** `my-agent:develop` là 426 MB và `my-agent:advanced` là 57,4 MB. Image advanced giảm 368,6 MB, tương đương khoảng **86,53%** so với image develop (`(426 − 57,4) / 426 × 100`).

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

### Exercise 3.2: Deploy trên Render

Chọn Render để triển khai agent trong `06-lab-complete/`. Blueprint khai báo web service Docker gói Free và dùng lại dịch vụ Key Value cùng workspace, cùng region. Render tạo `AGENT_API_KEY` và `REDIS_URL` được nhập trên Render bằng Internal URL của Key Value. [Blueprint](06-lab-complete/render.yaml) · [Hướng dẫn kết nối Render Key Value](https://render.com/docs/key-value#connect-to-your-key-value-instance)

URL public của agent Part 6 là `https://k5-day14-l3b-agent.onrender.com`. Sau khi cấu hình Redis, kiểm tra trên Render ghi nhận `/health` trả `200`, `/ready` trả `200` với `{"ready":true}`, `/ask` thiếu khóa trả `401`, và `/ask` có khóa hợp lệ trả `200`. [URL public](https://k5-day14-l3b-agent.onrender.com) · [Kết quả và lệnh kiểm tra](DEPLOYMENT.md)

**So sánh `railway.toml` và `render.yaml`**

| Tiêu chí | Railway | Render |
|---|---|---|
| Đóng gói agent Part 6 | `railway.toml` cấu hình từng service bằng các mục `[build]` và `[deploy]`. Theo yêu cầu lab, `builder = "DOCKERFILE"` dùng Dockerfile của agent. | `render.yaml` khai báo một Blueprint với danh sách `services`. Web service dùng `runtime: docker` và `rootDir: 06-lab-complete` để build Dockerfile của agent. |
| Redis và API key | Thêm Redis vào project Railway, rồi đặt `REDIS_URL` và `AGENT_API_KEY` trong biến của service agent. | Blueprint dùng `sync: false` cho `REDIS_URL` để nhập URL nội bộ của Key Value trên Render, và sinh `AGENT_API_KEY` bằng `generateValue: true`. |
| Kiểm tra trạng thái | Đặt `healthcheckPath = "/health"` trong `[deploy]`. | Đặt `healthCheckPath: /health` trong định nghĩa web service. Cả hai gọi cùng endpoint để kiểm tra agent phản hồi. |

[Yêu cầu cấu hình Part 6](06-lab-complete/README.md#script-chấm-dựa-vào-những-tiêu-chí-dưới-đây) · [Render Blueprint YAML Reference](https://render.com/docs/blueprint-spec)

### Exercise 3.3: Pipeline Cloud Run

1. Bước `test` trong `cloudbuild.yaml` cài thư viện và chạy `pytest` trước khi build.
2. Bước `build` đóng gói Docker image với tag theo commit và tag `latest`, rồi bước `push` đưa cả hai tag lên registry.
3. Bước `deploy` dùng `gcloud run deploy` để đưa image theo commit lên Cloud Run tại `asia-southeast1` và tham chiếu secret qua Secret Manager.
4. `service.yaml` là định nghĩa dịch vụ riêng, mô tả cổng `8000`, tài nguyên, giới hạn scale từ 1 đến 10 instance, probe liveness `/health` và probe startup `/ready`.

[Cloud Build](03-cloud-deployment/production-cloud-run/cloudbuild.yaml) · [Cloud Run service](03-cloud-deployment/production-cloud-run/service.yaml)

## Part 4: API Security (CP3)

### Exercise 4.1: Xác thực bằng API key

`verify_api_key()` đọc `X-API-Key` và được gắn vào `POST /ask` qua `Depends()`. API key lấy từ biến `AGENT_API_KEY`. Để xoay vòng key, cập nhật biến môi trường, khởi động lại hoặc redeploy service, rồi cập nhật key phía client. [Mã nguồn develop](04-api-gateway/develop/app.py#L31-L69)

**Kết quả `curl -i` trên bản develop**

Thiếu header `X-API-Key`.

```http
HTTP/1.1 401 Unauthorized
server: uvicorn
content-type: application/json

{"detail":"Missing API key. Include header: X-API-Key: <your-key>"}
```

Gửi `X-API-Key` đúng.

```http
HTTP/1.1 200 OK
server: uvicorn
content-type: application/json

{"question":"Hello","answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé."}
```

Gửi key sai thì bản develop trả `403 Forbidden` với `{"detail":"Invalid API key."}`.

### Exercise 4.2: Xác thực bằng JWT

Gọi `POST /auth/token` bằng tài khoản demo `student`. Server kiểm tra thông tin đăng nhập và ký JWT bằng HS256. Token có `sub`, `role`, thời điểm cấp và thời điểm hết hạn. Client gửi token qua `Authorization: Bearer <JWT>`. Khi xử lý `/ask`, server xác minh chữ ký và thời hạn rồi lấy danh tính, vai trò từ token. [Luồng JWT](04-api-gateway/production/auth.py#L35-L75)

**Kết quả thực tế.** `/auth/token` trả `200 OK`, `token_type=bearer` và `expires_in_minutes=60`. Lần gọi `POST /ask` với câu hỏi `Explain JWT` và bearer token trả `200 OK`, còn 9 lượt trong cửa sổ rate limit.

### Exercise 4.3: Rate limiting

`RateLimiter` dùng cửa sổ trượt 60 giây. Với mỗi username, nó lưu timestamp trong `deque`, bỏ các timestamp đã cũ và từ chối yêu cầu khi đủ số lượt trong cửa sổ. Vai trò `user` có 10 lượt/phút. Vai trò `admin` dùng limiter riêng với 100 lượt/phút. [Rate limiter](04-api-gateway/production/rate_limiter.py#L17-L87) · [Chọn giới hạn theo vai trò](04-api-gateway/production/app.py#L137-L145)

Sau lần gọi JWT ở Exercise 4.2, chạy vòng lặp 20 lệnh `curl` với cùng bearer token. Chín lượt đầu trong vòng lặp trả `200`. Lượt thứ 10 của vòng lặp là yêu cầu `/ask` thứ 11 trong cửa sổ và trả `429`, cùng 10 lượt tiếp theo.

```http
HTTP/1.1 429 Too Many Requests
server: uvicorn
x-ratelimit-limit: 10
x-ratelimit-remaining: 0
retry-after: 59
content-type: application/json

{"detail":{"error":"Rate limit exceeded","limit":10,"window_seconds":60,"retry_after_seconds":59}}
```

### Exercise 4.4: Cost guard

Ví dụ hiện tại kiểm tra ngân sách trước khi gọi mock LLM và ghi chi phí dựa trên số token đầu vào, đầu ra sau khi có câu trả lời. Nó cấu hình 1 USD/ngày cho mỗi người dùng và 10 USD/ngày cho toàn dịch vụ. Khi chạm ngưỡng cá nhân, server trả `402`. Khi chạm ngưỡng toàn dịch vụ, server trả `503`. Bản ví dụ lưu số liệu trong RAM. [Cost guard](04-api-gateway/production/cost_guard.py#L39-L128)

Với yêu cầu 10 USD/người/tháng của Exercise 4.4, có thể dùng Redis lưu chi phí theo khóa `budget:<user_id>:<YYYY-MM>` và đặt hạn hết hiệu lực sau khi tháng kết thúc. Trước khi gọi LLM, kiểm tra tổng đã chi cộng chi phí ước tính. Nếu vượt 10 USD thì trả `402`. Nếu còn ngân sách, ghi nhận phần dự trù bằng một thao tác Redis nguyên tử rồi đối soát theo số token thực tế sau khi có kết quả. Cách này giúp các replica dùng chung ngân sách và tránh hai yêu cầu đồng thời cùng sử dụng phần ngân sách còn lại.

Rate limit giới hạn tần suất gọi. Cost guard giới hạn tiền đã chi, kể cả khi người dùng gọi ít nhưng mỗi yêu cầu tốn nhiều token.

## Part 5: Scaling & Reliability (CP4)

### Exercise 5.1: Health checks

Chạy agent mẫu trong `05-scaling-reliability/develop/` và kiểm tra hai endpoint trên cổng `8000`.

```bash
curl -i http://localhost:8000/health
curl -i http://localhost:8000/ready
```

**`GET /health` — Liveness**

```http
HTTP/1.1 200 OK
date: Thu, 26 Nov 2026 09:18:00 GMT
server: uvicorn
content-length: 186
content-type: application/json

{"status":"ok","uptime_seconds":34.9,"version":"1.0.0","environment":"development","timestamp":"2026-11-26T09:18:01.990845+00:00","checks":{"memory":{"status":"ok","used_percent":11.3}}}
```

Agent đang phản hồi. Kết quả ghi nhận tiến trình đã chạy `34.9` giây và mức sử dụng bộ nhớ là `11.3%`. Nền tảng có thể dùng liveness để phát hiện tiến trình ngừng phản hồi. [Mã nguồn `/health`](05-scaling-reliability/develop/app.py#L104-L144)

**`GET /ready` — Readiness**

```http
HTTP/1.1 200 OK
date: Thu, 26 Nov 2026 09:18:17 GMT
server: uvicorn
content-length: 37
content-type: application/json

{"ready":true,"in_flight_requests":1}
```

`ready: true` cho biết agent đã sẵn sàng nhận lưu lượng. `in_flight_requests` tính cả yêu cầu `/ready` đang được xử lý vì middleware tăng bộ đếm trước khi gọi endpoint. Khi `_is_ready` là `False`, endpoint trả `503` để bộ cân bằng tải biết cần tạm ngừng chuyển yêu cầu đến instance. [Mã nguồn `/ready`](05-scaling-reliability/develop/app.py#L147-L168) · [Middleware đếm yêu cầu](05-scaling-reliability/develop/app.py#L72-L81)

### Exercise 5.2: Graceful shutdown

Codex chạy `python app.py` của bản `develop` trong container Linux tạm. Sau khi `/ready` trả `200`, Codex gửi `POST /ask?question=Long%20task%20about%20Docker`, chờ `0.75` giây rồi gửi `SIGTERM` tới PID của server. Mock LLM mất khoảng 3 giây để trả lời. [Endpoint `/ask`](05-scaling-reliability/develop/app.py#L93-L98) · [Mock LLM](05-scaling-reliability/develop/utils/mock_llm.py#L21-L25)

```text
Sending SIGTERM after sending POST /ask
HTTP 200 OK
{"answer":"Container là cách đóng gói app để chạy ở mọi nơi. Build once, run anywhere!"}
```

Trích log theo thứ tự xuất hiện.

```text
INFO:     Shutting down
INFO:     127.0.0.1:46368 - "POST /ask?question=Long%20task%20about%20Docker HTTP/1.1" 200 OK
INFO:     Waiting for application shutdown.
2026-11-26 09:29:55,204 INFO 🔄 Graceful shutdown initiated...
2026-11-26 09:29:55,204 INFO ✅ Shutdown complete
INFO:     Application shutdown complete.
```

Request đang xử lý vẫn nhận đủ câu trả lời và tiến trình thoát với mã `0`. Uvicorn xử lý tín hiệu, ngừng nhận kết nối mới và cho các task đang chạy thời gian hoàn tất (`timeout_graceful_shutdown=30`). Sau đó FastAPI chạy phần dọn dẹp trong `lifespan`, đặt `_is_ready=False` và ghi log khi hoàn tất. [Lifespan](05-scaling-reliability/develop/app.py#L41-L66) · [Xử lý tín hiệu](05-scaling-reliability/develop/app.py#L175-L199)

### Exercise 5.3: Stateless design

Trong bản `production`, `POST /chat` tạo `session_id` cho lượt đầu. Client gửi lại ID này ở các lượt sau. Mỗi replica dùng ID để đọc và ghi cùng một khóa Redis `session:<session_id>`. Agent lưu cả tin nhắn `user` và `assistant`, giữ tối đa 20 tin nhắn và đặt lại TTL 3.600 giây mỗi lần ghi. `GET /chat/{session_id}/history` đọc lịch sử từ khóa đó. [Lưu và đọc session](05-scaling-reliability/production/app.py#L59-L86) · [Xử lý chat và history](05-scaling-reliability/production/app.py#L128-L170)

Nếu mỗi replica lưu lịch sử trong RAM, lượt sau có thể tới replica khác và mất ngữ cảnh. Redis dùng chung giúp mọi replica đọc cùng một lịch sử, kể cả sau khi một replica khởi động lại. Compose cấu hình cùng `REDIS_URL` cho mọi replica. Nếu Redis không truy cập được lúc khởi động, bản mẫu chuyển sang bộ nhớ cục bộ và câu trả lời báo `storage: in-memory`. Kịch bản kiểm tra gửi các lượt tuần tự. Nếu ghi đồng thời vào cùng session, cách đọc rồi ghi lại toàn bộ JSON có thể ghi đè cập nhật của nhau. [Cấu hình Redis trong Compose](05-scaling-reliability/production/docker-compose.yml#L16-L33) · [Chọn bộ lưu trữ](05-scaling-reliability/production/app.py#L34-L44)

### Exercise 5.4: Load balancing

Chạy trong `05-scaling-reliability/production/`. Nginx nhận kết nối ở cổng `8080` và phân phối request tới các replica `agent:8000`. Ba replica kết nối tới cùng Redis. [Compose](05-scaling-reliability/production/docker-compose.yml) · [Nginx](05-scaling-reliability/production/nginx.conf#L5-L25)

```bash
touch .env.local
docker compose -p k5-day14-scaling up -d --build --scale agent=3 --wait
docker compose -p k5-day14-scaling ps
```

Khi cả ba replica đã `healthy`, Codex gửi tuần tự 10 request `POST http://localhost:8080/chat` với JSON `{"question":"Request N"}`. Cả 10 trả `200` và `storage: redis`. Trường `served_by` xác định replica và header `X-Served-By` cho biết địa chỉ upstream của Nginx.

| `served_by` | `X-Served-By` | Request | Tổng |
|---|---|---|---:|
| `instance-3ae80e` | `172.21.0.5:8000` | 1, 4, 7, 10 | 4 |
| `instance-8060b5` | `172.21.0.3:8000` | 2, 5, 8 | 3 |
| `instance-6b6d9f` | `172.21.0.4:8000` | 3, 6, 9 | 3 |

Các request lần lượt đi qua ba instance theo thứ tự lặp lại, đúng với cách phân phối round-robin.

**Thử dừng một replica.** Codex tạo một session riêng, gửi 3 câu qua đủ ba replica rồi chạy `docker stop k5-day14-scaling-agent-1` để dừng `instance-8060b5`. Request đầu tiên sau khi dừng chạm timeout 5 giây của client. Nginx ghi `499` khi client ngắt kết nối.

Ở lượt kiểm tra tiếp theo với timeout client dài hơn, cả 6 request mới trả `200` từ hai replica còn lại. Một request mất `3.22` giây. Log của Nginx báo `Host is unreachable` khi kết nối tới `172.21.0.3:8000`, và header `X-Served-By` ghi `172.21.0.3:8000, 172.21.0.4:8000`, cho thấy Nginx đã thử replica khác và trả lời thành công. Cùng session đó đọc lại được đủ 18 tin nhắn của 9 lượt thành công, gồm cả 3 lượt trước khi dừng replica. [Quy tắc thử lại của Nginx](05-scaling-reliability/production/nginx.conf#L19-L25)

### Exercise 5.5: Test stateless

Khi cả ba replica đang chạy, Codex chạy `python test_stateless.py` trong thư mục `05-scaling-reliability/production/`. Script dùng lại một `session_id` cho 5 câu hỏi và gọi `GET /chat/{session_id}/history`. [Script `test_stateless.py`](05-scaling-reliability/production/test_stateless.py)

```text
Session ID: 02aaa984-b2a7-4d9f-95b9-1bfb0d3e14db
Request 1: [instance-8060b5]
Request 2: [instance-6b6d9f]
Request 3: [instance-3ae80e]
Request 4: [instance-8060b5]
Request 5: [instance-6b6d9f]
Total requests: 5
Total messages: 10
```

Lịch sử có đủ 5 tin nhắn `user` và 5 tin nhắn `assistant` theo thứ tự gửi. Cùng một phiên đi qua cả ba replica vì tên khóa và dữ liệu phiên nằm trong Redis dùng chung. Phép thử dừng replica được thực hiện riêng ở Exercise 5.4.

Sau khi kiểm tra, Codex tắt stack bằng `docker compose -p k5-day14-scaling down` để trả cổng `8080`.

## Part 6: Final Project (CP5)

Codex chạy `python check_production_ready.py` trong `06-lab-complete/` với Python 3.11 trên Ubuntu WSL2 và Docker Desktop. Checker tự khởi động Redis tạm. Image build được đo ở `273 MB`; request đang xử lý vẫn trả `200` khi gửi `SIGTERM`, và `docker stop` hoàn tất sau `0.6s` với exit code `0`.

```text
  📋 Checklist Deliverable
     ✅ Dockerfile (multi-stage, < 500 MB)
     ✅ docker-compose.yml (agent + redis)
     ✅ .dockerignore
     ✅ Health check endpoint (GET /health)
     ✅ Readiness endpoint (GET /ready)
     ✅ API Key authentication
     ✅ Rate limiting
     ✅ Cost guard
     ✅ Config từ environment variables
     ✅ Structured logging
     ✅ Graceful shutdown
     ✅ Public URL ready (Railway / Render config)
----------------------------------------------------------------
  Result: 12/12 tiêu chí đạt · 42/42 checks passed
  🎉 PASS 12/12 — PRODUCTION READY! Deploy nào!
```

## AI log

- **Exercise 1.1** — Đã nhờ Codex đọc hai bản develop và production, giải thích các anti-pattern và dẫn dòng mã tương ứng. Codex đối chiếu bằng cách đọc mã nguồn. Phần tự kiểm tra và chỉnh sửa của học viên sẽ được bổ sung sau khi đối chiếu lại các dòng đã dẫn.
- **Exercise 1.3** — Đã nhờ Codex điền bảng so sánh. Codex đối chiếu `develop/app.py`, `production/app.py` và `production/config.py` để mô tả cấu hình, kiểm tra trạng thái, ghi log và quá trình tắt. Phần tự kiểm tra của học viên sẽ được bổ sung sau khi đối chiếu lại với mã nguồn.
- **Exercise 2.4** — Học viên tự chạy hai lệnh `curl` qua Nginx và cung cấp kết quả thực tế. Codex dựa vào cấu hình Compose và Nginx để vẽ sơ đồ, rồi định dạng lại hai phản hồi trong báo cáo.
- **Part 3** — Học viên chọn Render. Codex đọc yêu cầu lab và tài liệu Render để chuẩn bị Blueprint, so sánh cấu hình hai nền tảng và mô tả pipeline Cloud Run. Phần kiểm tra URL public và ảnh chụp sẽ được bổ sung sau deploy.
- **CP6** — Học viên cung cấp lỗi sync do workspace đã chạm giới hạn Key Value gói Free. Codex đối chiếu tài liệu Render, sửa Blueprint để nhận URL của Key Value sẵn có qua biến môi trường và cập nhật hướng dẫn triển khai. Học viên sẽ kiểm tra lại khi sync Blueprint trên Render.
- **CP6 sau deploy** — Học viên cung cấp Internal URL của Key Value. Codex chạy lại bốn phép thử qua URL public, xác minh đầy đủ kết quả `200 / 200 / 401 / 200` và ghi vào `DEPLOYMENT.md`. Học viên sẽ bổ sung ảnh từ dashboard và ảnh kết quả.
- **CP2 và CP3** — Học viên cung cấp số đo Docker. Codex tính mức giảm kích thước, đọc mã ví dụ CP3 và chạy hai agent trên loopback bằng Python 3.11 trên Windows với hai cổng tạm. Codex thực hiện các yêu cầu bằng `curl`, chạy vòng lặp 20 lần, kiểm tra các mã HTTP và trích kết quả vào báo cáo. JWT và API key được giữ ngoài báo cáo.
- **Exercise 5.1** — Học viên chạy `curl -i` cho `/health` và `/ready` rồi cung cấp kết quả. Codex đối chiếu mã nguồn để giải thích liveness, readiness và bộ đếm yêu cầu, sau đó đưa hai phản hồi vào báo cáo.
- **Exercise 5.2–5.5** — Codex đọc mã mẫu, chạy thử `SIGTERM` trong container Linux, khởi động stack ba replica, gửi request kiểm tra round-robin, chạy `test_stateless.py` và kiểm tra lịch sử Redis sau khi dừng một replica.
- **CP5** — Codex cài thư viện từ `requirements.txt` vào môi trường Python 3.11 tạm trong WSL2, chạy checker đầy đủ với Docker Desktop và đưa nguyên checklist từ lần chạy đạt `PASS 12/12` vào báo cáo. Học viên có thể chạy lại checker trong `06-lab-complete/` để tự đối chiếu.
