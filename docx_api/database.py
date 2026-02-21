"""
https://flask.palletsprojects.com/en/2.2.x/patterns/sqlalchemy/#declarative
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

from docx_api.config import cfg
from urllib.parse import quote_plus

database_url = "postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}" \
    .format(user=cfg.get('DB', 'user'),
            password=quote_plus(cfg.get('DB', 'password')),
            host=cfg.get('DB', 'host'),
            port=int(cfg.get('DB', 'port')),
            database=cfg.get('DB', 'database'))

engine = create_engine(database_url)
db_session = scoped_session(sessionmaker(autocommit=False,
                                         autoflush=False,
                                         bind=engine))
