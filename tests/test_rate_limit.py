import asyncio

import httpx
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from app.middleware.rate_limit import RateLimitMiddleware
from app.redis_client import get_redis_client


def test_rate_limit_is_per_ip_and_blocks_before_endpoint():
    async def run_test():
        calls = {"count": 0}

        async def endpoint(request):
            calls["count"] += 1
            return JSONResponse({"message": "Requête acceptée"})

        app = Starlette(
            routes=[Route("/api/v1/test", endpoint)]
        )

        app.add_middleware(
            RateLimitMiddleware,
            redis_provider=get_redis_client,
            limit=2,
            window_seconds=60,
        )

        ip_a = "192.0.2.10"
        ip_b = "192.0.2.20"

        key_a = f"rate_limit:{ip_a}"
        key_b = f"rate_limit:{ip_b}"

        redis = get_redis_client()

        try:
            # Nettoyage Redis.
            await redis.delete(key_a, key_b)

            transport_a = httpx.ASGITransport(
                app=app,
                client=(ip_a, 12345),
            )

            transport_b = httpx.ASGITransport(
                app=app,
                client=(ip_b, 12345),
            )

            async with (
                httpx.AsyncClient(
                    transport=transport_a,
                    base_url="http://test",
                ) as client_a,
                httpx.AsyncClient(
                    transport=transport_b,
                    base_url="http://test",
                ) as client_b,
            ):
                # IP A : deux requêtes autorisées.
                assert (await client_a.get("/api/v1/test")).status_code == 200
                assert (await client_a.get("/api/v1/test")).status_code == 200

                # IP A : troisième requête refusée.
                response = await client_a.get("/api/v1/test")

                assert response.status_code == 429
                assert response.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"

                # L'endpoint n'a été exécuté que deux fois.
                assert calls["count"] == 2

                # IP B : compteur indépendant.
                response_b = await client_b.get("/api/v1/test")

                assert response_b.status_code == 200
                assert calls["count"] == 3

        finally:
            await redis.delete(key_a, key_b)

    asyncio.run(run_test())
