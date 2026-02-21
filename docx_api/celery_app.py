from urllib.parse import quote_plus
from celery import Celery
from docx_api.config import cfg

redis_host = cfg.get('REDIS', 'host')
redis_port = cfg.get('REDIS', 'port')
redis_password = cfg.get('REDIS', 'password')

broker = f'redis://:{quote_plus(redis_password)}@{redis_host}:{redis_port}/1'

celery_app = Celery('docx_api.celery_app', broker=broker, include=['docx_api.celery_tasks'])

celery_app.conf.ONCE = {
    'backend': 'celery_once.backends.Redis',
    'settings': {
        'url': f'redis://:{quote_plus(redis_password)}@{redis_host}:{redis_port}/2',
        'default_timeout': 60 * 60
    }
}
