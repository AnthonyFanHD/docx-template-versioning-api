from flask import request, jsonify
from flask.views import View, MethodView


class TestApi(View):
    methods = ["GET"]

    def dispatch_request(self):
        return jsonify({'data': {'message': 'OK'}})
