# Thông tin triển khai Day 14

## Nền tảng và URL

- **Nền tảng** Render
- **Agent** `06-lab-complete/`
- **Blueprint Path** `06-lab-complete/render.yaml`
- **URL public** Chờ triển khai và xác minh

Blueprint khai báo web service Docker và Key Value tương thích Redis, cả hai dùng gói Free tại Singapore. Sau khi mã agent đã sẵn sàng và có trên GitHub, tạo Blueprint trên Render, chọn repo và nhập Blueprint Path ở trên. [Blueprint của lab](06-lab-complete/render.yaml) · [Hướng dẫn Render](https://render.com/docs/infrastructure-as-code)

## Biến môi trường trong Blueprint

| Biến | Nguồn |
|---|---|
| `ENVIRONMENT` | `production` |
| `AGENT_API_KEY` | Render sinh ngẫu nhiên qua `generateValue: true` |
| `REDIS_URL` | URL kết nối nội bộ từ Render Key Value |

## Kiểm tra sau triển khai

Chạy trong Bash hoặc WSL. Nhập URL public và giá trị `AGENT_API_KEY` từ service Render khi được nhắc. Lệnh đọc khóa ở chế độ ẩn và mỗi lệnh `curl` chỉ in mã HTTP.

```bash
read -rp 'Render URL: ' BASE
BASE=${BASE%/}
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
| `GET /health` | `200` | Chờ xác minh |
| `GET /ready` | `200` | Chờ xác minh |
| `POST /ask` thiếu khóa | `401` | Chờ xác minh |
| `POST /ask` có khóa hợp lệ | `200` | Chờ xác minh |

## Ảnh cần lưu

- `screenshots/dashboard.png` — Dashboard triển khai Render.
- `screenshots/running.png` — Web service đang chạy.
- `screenshots/test.png` — Kết quả bốn bài kiểm tra HTTP.
