import redis
from decouple import config

HOST = config("REDIS_HOST")
_PASS = config("REDIS_PASS")
PORT = config("REDIS_PORT", 6379)
EXPIRE = config("REDIS_EXPIRE", 60)


_redis_client = redis.Redis(host=HOST, port=PORT, password=_PASS)

def set_key(h_key: str)->bool:
    """
    Poner hash en processing
    """
    print(f"Locking hash: {h_key}")
    r = _redis_client.set(h_key, "PROCESSING", ex=EXPIRE)
    return bool(r)


def exists(h_key:str) -> bool:
    """
    Checar si hash está procesando
    """
    r = _redis_client.exists(h_key)
    r = bool(r)
    return r