from flask.views import MethodView
from docx_api.database import db_session
from docx_api.models import Industry
from sqlalchemy import desc
from flask import jsonify, request
from docx_api.helpers import serialize_list, serialize


class IndustryList(MethodView):
    def get(self):
        industries = db_session.query(Industry).order_by(Industry.id).all()
        return jsonify({
            'data': serialize_list(industries),
        })

    def post(self):
        post_data = request.get_json()
        i = Industry(name=post_data['name'])
        db_session.add(i)
        db_session.commit()
        return jsonify({
            'data': serialize(i)
        })
