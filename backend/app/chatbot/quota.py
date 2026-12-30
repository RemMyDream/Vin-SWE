import hmac
from functools import lru_cache

from redis import Redis
from redis.exceptions import RedisError

from ..config import settings

COUNTER = """
local used = redis.call('INCR', KEYS[1])
if used == 1 or redis.call('TTL', KEYS[1]) < 0 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end
if used > tonumber(ARGV[2]) then
    return math.max(1, redis.call('TTL', KEYS[1]))
end
return 0
"""


@lru_cache(maxsize=1)
def quota_store() -> Redis:
    return Redis.from_url(
        settings.REDIS_URL, socket_connect_timeout=1, socket_timeout=1
    )


def retry_after(identity: str) -> int | None:
    digest = hmac.digest(settings.SECRET_KEY.encode(), identity.encode(), "sha256")
    try:
        result = quota_store().eval(
            COUNTER,
            1,
            "chat:f3:" + digest.hex(),
            str(settings.CHAT_WINDOW_SECONDS),
            str(settings.CHAT_REQUEST_LIMIT),
        )
        return int(result) if isinstance(result, (int, str)) else None
    except (RedisError, ValueError, TypeError, OSError):
        return None
