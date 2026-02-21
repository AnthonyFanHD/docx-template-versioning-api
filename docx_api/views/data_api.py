import json

from flask import jsonify
from flask.views import View

from docx_api.data_functions import load_data


class DataApi(View):
    def dispatch_request(self, version_id, variable_name):
        # if template_id == 1 and variable_name == 'table':
        #     data = load_data(1, 'table')
        #     return jsonify({
        #         'data': data
        #     })
        data = load_data(version_id, variable_name)
        # 如果 data 是数组，则做 json.dumps 处理
        if isinstance(data, list):
            data = json.dumps(data)
        return jsonify({
            'data': data
        })
