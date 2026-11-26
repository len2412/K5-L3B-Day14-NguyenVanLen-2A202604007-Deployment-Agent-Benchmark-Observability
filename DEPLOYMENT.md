# Thông tin triển khai Day 14

## Nền tảng và URL

- **Nền tảng** Render
- **Agent** `06-lab-complete/`
- **Blueprint Path** `06-lab-complete/render.yaml`
- **URL public** [k5-day14-l3b-agent.onrender.com](https://k5-day14-l3b-agent.onrender.com)

Blueprint khai báo web service Docker gói Free và dùng lại Render Key Value hiện có. Render giới hạn mỗi workspace ở một Key Value gói Free. Khi tạo Blueprint, chọn repo và nhập Blueprint Path ở trên. [Blueprint của lab](06-lab-complete/render.yaml) · [Giới hạn gói Free](https://render.com/docs/free#free-key-value)

1. Mở Key Value hiện có trong cùng workspace trên Render. Xem **Region** và lấy **Internal URL** trong menu **Connect**.
2. Đặt `region` trong `06-lab-complete/render.yaml` theo region của Key Value. Blueprint hiện đặt `singapore`. Push cấu hình lên nhánh mà Blueprint đang theo dõi. [Kết nối nội bộ Render Key Value](https://render.com/docs/key-value#connect-to-your-key-value-instance)
3. Sync lại Blueprint. Nếu Render hỏi `REDIS_URL` khi tạo, nhập Internal URL. Nếu đang sync lại một Blueprint đã tạo, đặt `REDIS_URL` trong tab **Environment** của web service rồi chọn **Save and deploy**. [Biến môi trường Blueprint](https://render.com/docs/blueprint-spec#prompting-for-secret-values) · [Cài đặt biến môi trường Render](https://render.com/docs/configure-environment-variables)

## Biến môi trường trong Blueprint

| Biến | Nguồn |
|---|---|
| `ENVIRONMENT` | `production` |
| `AGENT_API_KEY` | Render sinh ngẫu nhiên qua `generateValue: true` |
| `REDIS_URL` | Internal URL của Render Key Value hiện có, nhập trên Render qua `sync: false` hoặc tab **Environment** |
| `PORT` | Render cấp cho web service, Dockerfile dùng giá trị này khi khởi động Uvicorn |

## Kiểm tra sau triển khai

Chạy trong Bash hoặc WSL. Nhập `AGENT_API_KEY` từ service Render khi được nhắc. Lệnh đọc khóa ở chế độ ẩn và mỗi lệnh `curl` chỉ in mã HTTP.

```bash
BASE=https://k5-day14-l3b-agent.onrender.com
read -rsp 'AGENT_API_KEY: ' AGENT_API_KEY
printf '\n'

curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/health"
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/ready"
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -H "X-API-Key: $AGENT_API_KEY" \
  -d '{"question":"Hello"}'
unset AGENT_API_KEY
```

| Yêu cầu | Mã HTTP mong đợi | Kết quả thực tế |
|---|---|---|
| `GET /health` | `200` | `200`, `{"status":"ok"}` |
| `GET /ready` | `200` | `200`, `{"ready":true}` |
| `POST /ask` thiếu khóa | `401` | `401`, `{"detail":"Invalid or missing API key"}` |
| `POST /ask` có khóa hợp lệ | `200` | `200` |

Kết quả xác minh qua URL public lúc 17:36–17:37 ngày 26/11/2026 (GMT+7). Sau khi cấu hình `REDIS_URL` trên Render, `/ready` trả `200` với `{"ready":true}` và `/ask` có khóa hợp lệ cũng trả `200`.

## Ảnh cần lưu

- `screenshots/dashboard.png` — Dashboard triển khai Render.
- `screenshots/running.png` — Web service đang chạy.
- `screenshots/test.png` — Kết quả bốn bài kiểm tra HTTP.
