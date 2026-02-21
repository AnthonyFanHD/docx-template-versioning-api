import datetime
import time

import jwt
from flask import current_app
from flask import request, abort, jsonify
from flask.views import View
from werkzeug.security import check_password_hash

from docx_api.database import db_session
from docx_api.models import User


class UserLogin(View):
    methods = ["POST"]

    def dispatch_request(self):
        post_data = request.get_json()
        if not post_data or not post_data.get('username') or not post_data.get('password'):
            return abort(401, description="invalid username or password.")

        user = db_session.query(User).filter_by(username=post_data.get('username')).first()
        if user and check_password_hash(user.password, post_data.get('password')):
            token = jwt.encode(
                {'id': user.id, 'username': user.username,
                 'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1)},
                current_app.config['SECRET_KEY'], "HS256")
            user_info = {
                'id': user.id,
                'username': user.username,
                'token': token,
                'expired': int(time.time()) + 86400
            }
            return jsonify({'data': user_info})

        return abort(401, description="login failed")
