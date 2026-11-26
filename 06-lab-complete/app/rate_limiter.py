"""
Rate limiting (tiêu chí 7).

Yêu cầu:
  • Mỗi API key tối đa RATE_LIMIT_PER_MINUTE request trong 60 giây (sliding window)
  • Vượt giới hạn → HTTP 429, nên kèm header Retry-After
  • State lưu trong Redis để mọi worker / instance dùng chung và vẫn còn sau khi
    restart agent (script chấm sẽ restart agent để kiểm tra)
"""

from hashlib import sha256
from uuid import uuid4

from fastapi import HTTPException
from redis import RedisError

from app.config import settings
from app.redis_client import r

_SLIDING_WINDOW = """
local key = KEYS[1]
local limit = tonumber(ARGV[1])
local window = 60000
local time = redis.call('TIME')
local now = tonumber(time[1]) * 1000 + math.floor(tonumber(time[2]) / 1000)

redis.call('ZREMRANGEBYSCORE', key, '-inf', now - window)
if redis.call('ZCARD', key) >= limit then
    local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')[2] or now
    return math.ceil((oldest + window - now) / 1000)
end

redis.call('ZADD', key, now, ARGV[2])
redis.call('PEXPIRE', key, window)
return 0
"""


def check_rate_limit(key: str) -> None:
    if r is None:
        raise HTTPException(status_code=503, detail="Redis unavailable")

    redis_key = f"rate_limit:{sha256(key.encode()).hexdigest()}"
    try:
        retry_after = r.eval(
            _SLIDING_WINDOW, 1, redis_key, settings.rate_limit_per_minute, uuid4().hex
        )
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Redis unavailable") from exc

    if retry_after:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)},
        )
