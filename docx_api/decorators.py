from functools import wraps
from flask import request, abort, g
import jwt
from docx_api.config import cfg


def token_required(f):
    @wraps(f)
    def decorator(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization']
            token = token.split(" ")[-1]
        if not token:
            token = request.args.get('_token')

        if not token:
            return abort(401, description="a valid token is missing")
        try:
            g.user = jwt.decode(token, cfg.get('DEFAULT', 'SECRET_KEY'), algorithms=["HS256"])
        except:
            return abort(401, description="token is invalid")

        return f(*args, **kwargs)

    return decorator
