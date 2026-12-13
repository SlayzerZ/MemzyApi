from fastapi import FastAPI

from app.config import settings
from app.redis_client import get_redis_client
from app.middleware.rate_limit import RateLimitMiddleware

from app.routes.orders import router as orders_router
from app.routes.users import router as users_router
from app.routes.restaurants import router as restaurants_router
from app.routes.promo_codes import router as promo_codes_router
from app.routes.auth import router as auth_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API REST de la plateforme Miamzy",
)

app.add_middleware(
    RateLimitMiddleware,
    redis_provider=get_redis_client,
    limit=60,
    window_seconds=60,
)

app.include_router(orders_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(restaurants_router, prefix="/api/v1")
app.include_router(promo_codes_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")