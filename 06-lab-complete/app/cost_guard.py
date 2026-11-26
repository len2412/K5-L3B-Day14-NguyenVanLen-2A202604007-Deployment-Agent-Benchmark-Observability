"""
Cost guard (tiêu chí 8).

Yêu cầu:
  • Cộng dồn chi phí LLM (tính theo token) vào Redis
  • Tổng chi phí vượt DAILY_BUDGET_USD (hoặc MONTHLY_BUDGET_USD) → HTTP 402
"""

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from redis import RedisError

from app.config import settings
from app.redis_client import r

# Giá USD / 1K tokens (tham khảo gpt-4o-mini)
PRICE_INPUT_PER_1K = 0.00015
PRICE_OUTPUT_PER_1K = 0.0006
NANODOLLARS_PER_USD = 1_000_000_000
INPUT_NANODOLLARS_PER_TOKEN = round(PRICE_INPUT_PER_1K * NANODOLLARS_PER_USD / 1000)
OUTPUT_NANODOLLARS_PER_TOKEN = round(PRICE_OUTPUT_PER_1K * NANODOLLARS_PER_USD / 1000)


def _daily_key(now: datetime) -> str:
    return f"llm_cost:daily:{now.date().isoformat()}"


def check_budget() -> None:
    """Gọi TRƯỚC khi gọi LLM. Hết budget → raise HTTPException(status_code=402)."""
    if r is None:
        raise HTTPException(status_code=503, detail="Redis unavailable")

    try:
        total = int(r.get(_daily_key(datetime.now(timezone.utc))) or 0)
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Redis unavailable") from exc

    if total / NANODOLLARS_PER_USD >= settings.daily_budget_usd:
        raise HTTPException(status_code=402, detail="Daily LLM budget exhausted")


def record_cost(input_tokens: int, output_tokens: int) -> float:
    """Gọi SAU khi gọi LLM. Cộng chi phí của request vào tổng, trả về chi phí request."""
    if r is None:
        raise HTTPException(status_code=503, detail="Redis unavailable")

    cost = (
        input_tokens * INPUT_NANODOLLARS_PER_TOKEN
        + output_tokens * OUTPUT_NANODOLLARS_PER_TOKEN
    )
    now = datetime.now(timezone.utc)
    key = _daily_key(now)
    next_midnight = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    try:
        with r.pipeline() as pipe:
            pipe.incrby(key, cost)
            pipe.expireat(key, next_midnight)
            pipe.execute()
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Redis unavailable") from exc

    return cost / NANODOLLARS_PER_USD
