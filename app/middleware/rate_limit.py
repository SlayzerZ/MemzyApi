import math
import uuid

from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


RATE_LIMIT_SCRIPT = """
local key = KEYS[1]
local window_ms = tonumber(ARGV[1])
local limit = tonumber(ARGV[2])
local member = ARGV[3]

-- Utilise l'heure de Redis pour synchroniser les serveurs.
local redis_time = redis.call('TIME')
local now = (tonumber(redis_time[1]) * 1000)
          + math.floor(tonumber(redis_time[2]) / 1000)

-- Supprime les requêtes sorties de la fenêtre glissante.
redis.call('ZREMRANGEBYSCORE', key, '-inf', now - window_ms)

local count = redis.call('ZCARD', key)

-- Limite atteinte : ne pas enregistrer cette requête.
if count >= limit then
    local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
    local retry = math.ceil(
        (tonumber(oldest[2]) + window_ms - now) / 1000
    )

    if retry < 1 then
        retry = 1
    end

    return {0, count, retry}
end

-- Enregistre la requête autorisée.
redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window_ms)

return {1, count + 1, 0}
"""


class RateLimitMiddleware(BaseHTTPMiddleware):

    def __init__(
    self,
    app,
    redis_provider,
    limit: int = 60,
    window_seconds: int = 60,
    ):
        super().__init__(app)
        self.redis_provider = redis_provider
        self.limit = limit
        self.window_ms = window_seconds * 1000

    async def dispatch(self, request: Request, call_next):

        # Ne limite que les routes de l'API.
        if not request.url.path.startswith("/api/v1/"):
            return await call_next(request)

        # Les pré-requêtes CORS ne consomment pas de quota.
        if request.method == "OPTIONS":
            return await call_next(request)

        # Adresse IP du client directement connecté.
        client = request.client
        ip_address = client.host if client else "unknown"

        redis_key = f"rate_limit:{ip_address}"

        try:
            redis = self.redis_provider()
            result = await redis.eval(
                RATE_LIMIT_SCRIPT,
                1,
                redis_key,
                self.window_ms,
                self.limit,
                uuid.uuid4().hex,
            )

        except RedisError:
            return JSONResponse(
                status_code=503,
                content={
                    "error": {
                        "code": "RATE_LIMIT_SERVICE_UNAVAILABLE",
                        "message": "Le service de limitation de débit est indisponible.",
                    }
                },
            )

        allowed = int(result[0])
        count = int(result[1])
        retry_after = int(result[2])

        if not allowed:
            return JSONResponse(
                status_code=429,
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(self.limit),
                    "X-RateLimit-Remaining": "0",
                },
                content={
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": "Trop de requêtes. Veuillez réessayer ultérieurement.",
                    }
                },
            )

        response = await call_next(request)

        response.headers["X-RateLimit-Limit"] = str(self.limit)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, self.limit - count)
        )

        return response
