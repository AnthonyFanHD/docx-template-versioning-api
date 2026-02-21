from werkzeug.security import generate_password_hash

from docx_api.database import db_session
from docx_api.helpers import current_ts
from docx_api.models import User


def signup_user(username, password):
    old_user = db_session.query(User).filter(User.username == username.strip()).first()
    if not old_user:
        hashed_password = generate_password_hash(password, method='scrypt')
        new_user = User()
        new_user.username = username
        new_user.password = hashed_password
        new_user.created_at = current_ts()
        db_session.add(new_user)
        db_session.commit()
        db_session.remove()
        return True


if __name__ == '__main__':
    from docx_api.config import cfg

    u = cfg.get('DEFAULT', 'username', fallback='admin')
    p = cfg.get('DEFAULT', 'password', fallback='admin')

    signup_user(u, p)
    exit()
