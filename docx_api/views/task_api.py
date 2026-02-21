from flask.views import View
from docx_api.task_manager import TaskManager
from flask import request, jsonify
from docx_api.helpers import serialize


class TaskReport(View):
    methods = ['POST']

    def dispatch_request(self):
        post_data = request.get_json()

        return jsonify({'msg': 'OK'})
