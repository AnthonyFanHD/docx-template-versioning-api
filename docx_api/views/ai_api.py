import json

# import requests
from flask import jsonify, request
from flask.views import View
from docx_api.aigc import aigc, aigc_check, _data_to_markdown


class AiApi(View):
    methods = ['POST']

    def dispatch_request(self, version_id, variable_name):
        post_data = request.get_json()
        results = []
        message = {}
        sentiment = post_data['sentiment'] if 'sentiment' in post_data else '正面'
        ai_variables = {
            'ASSETS_QUALITY_DETAIL': {
                'report_data': 'TABLE_P',
                'report_type': '资产质量与资本结构'
            },
            'PROFITABILITY_DETAIL': {
                'report_data': 'TABLE_O',
                'report_type': '盈利能力'
            },
            'CASH_DEBT_DETAIL': {
                'report_data': 'TABLE_Q',
                'report_type': '现金流及偿债情况'
            },
            'BASE_DES': {
                'report_data': 'TABLE_R',
                'report_type': '本部情况'
            }
        }
        if variable_name in ai_variables:
            # build params
            industry_description = ''
            subject_name = ''
            report_type = ai_variables[variable_name]['report_type']
            data_variable_name = ai_variables[variable_name]['report_data']
            report_data = []
            for v in post_data['variables']:
                if v['name'] == 'SUPPLY_DEMAND':
                    industry_description = v['value']
                if v['name'] == 'SUBJECT_NAME':
                    subject_name = v['value']
                if v['name'] == data_variable_name:
                    if v['value']:
                        report_data = json.loads(v['value'])

            params = {
                'industry_description': industry_description,
                'enterprise': subject_name,
                'report_type': report_type,
                'report_data': _data_to_markdown(report_data),
                'sentiment': sentiment
            }
            r, score_results = aigc(variable_name, params)
            message = r
            results = score_results

        return jsonify({
            'data': {
                'message': message,
                'results': results
            }
        })


class AiCheckApi(View):
    methods = ['POST']

    def dispatch_request(self, version_id, variable_name):
        post_data = request.get_json()
        results = []
        message = {}
        content = post_data['content']
        ai_variables = {
            'ASSETS_QUALITY_DETAIL': {
                'report_data': 'TABLE_P',
                'report_type': '资产质量与资本结构'
            },
            'PROFITABILITY_DETAIL': {
                'report_data': 'TABLE_O',
                'report_type': '盈利能力'
            },
            'CASH_DEBT_DETAIL': {
                'report_data': 'TABLE_Q',
                'report_type': '现金流及偿债情况'
            },
            'BASE_DES': {
                'report_data': 'TABLE_R',
                'report_type': '本部情况'
            }
        }
        if variable_name in ai_variables:
            # build params
            data_variable_name = ai_variables[variable_name]['report_data']
            report_data = []
            for v in post_data['variables']:
                if v['name'] == data_variable_name:
                    if v['value']:
                        report_data = json.loads(v['value'])
            r, score_results = aigc_check(content, _data_to_markdown(report_data))
            message = r
            results = score_results

        return jsonify({
            'data': {
                'message': message,
                'results': results
            }
        })
