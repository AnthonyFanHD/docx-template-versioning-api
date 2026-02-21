import redis_lock
from redis import Redis
from docx_api.config import cfg

redis_host = cfg.get('REDIS', 'host')
redis_port = cfg.get('REDIS', 'port')
redis_password = cfg.get('REDIS', 'password')

conn = Redis(host=redis_host, port=redis_port, password=redis_password, db=3)


def acquire_lock(lock_name, lock_id):
    lk = redis_lock.Lock(conn, lock_name, id=lock_id)
    if lk.acquire(timeout=3):
        return True
    return False


def check_lock(lock_name, lock_id):
    """
    try to acquire lock
    :param lock_name:
    :param lock_id:
    :return:
    """
    lk = redis_lock.Lock(conn, lock_name, id=lock_id)
    if lk.locked() and lk.get_owner_id() == lock_id:
        return True
    if lk.acquire(timeout=3):
        return True
    return False


def release_lock(lock_name, lock_id):
    lk = redis_lock.Lock(conn, lock_name, id=lock_id)
    if lk.locked() and lk.get_owner_id() == lock_id:
        lk.release()
