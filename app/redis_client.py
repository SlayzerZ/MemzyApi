import asyncio
from weakref import WeakKeyDictionary

from redis.asyncio import Redis

from app.config import settings


_clients = WeakKeyDictionary()


def get_redis_client() -> Redis:
    """
    Retourne un client Redis associé à la boucle asyncio actuelle.

    Cela évite de réutiliser une connexion créée dans une boucle
    événementielle déjà fermée par TestClient.
    """
    loop = asyncio.get_running_loop()

    client = _clients.get(loop)

    if client is None:
        client = Redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )
        _clients[loop] = client

    return client
