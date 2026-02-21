import json

import requests
from urllib.parse import urljoin
import openpyxl
from openpyxl.styles import numbers

API_BASE = 'http://192.168.50.136:5001'


def get_token(user, pw):
    login_api = 'api/login'
    params = {
        'username': user,
        'password': pw
    }
    resp = requests.post(urljoin(API_BASE, login_api), json=params)
    if resp.ok:
        res = resp.json()
        return res['data']['token']
    return ''


def get_variable_data(variable_name, version_id, token):
    data_uri = f'api/data/{version_id}/{variable_name}'
    resp = requests.get(urljoin(API_BASE, data_uri), headers={'Authorization': f'Bearer {token}'})
    if resp.ok:
        res = resp.json()
        table_data = res['data']
        return table_data
    return None


def get_aigc(industry_description, subject_name, report_type, report_data, sentiment):
    url = r'http://183.195.106.186:5004/gen_report'
    params_data = {
        'industry_description': industry_description,
        'enterprise': subject_name,
        'report_type': report_type,
        'report_data': report_data,
        'analyze_subject': report_type,
        'sentiment': sentiment
    }
    resp = requests.post(url, json=params_data)
    if resp.ok:
        data = resp.json().get('response')
        return data
    return ''


def main():
    res_wb = openpyxl.Workbook()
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
    token = get_token('admin', 'admin')
    version_id = 1

    industry_description = get_variable_data('SUPPLY_DEMAND', version_id, token)
    subject_name = get_variable_data('SUBJECT_NAME', version_id, token)
    for v_name, v_info in ai_variables.items():
        sheet = res_wb.create_sheet(v_name)
        row = 0
        table_v_name = v_info['report_data']
        table_data = get_variable_data(table_v_name, version_id, token)
        report_data = json.loads(table_data)
        if len(report_data) and len(report_data[0]) and not report_data[0][0]:  # 处理第一行第一格
            report_data[0][0] = v_info['report_type']
        sentiments = ['正面', '负面', '中性']
        # save params to sheet
        row += 1
        sheet.cell(row, 1).value = '行业描述'
        sheet.cell(row, 2).value = industry_description
        row += 1
        sheet.cell(row, 1).value = '公司名称'
        sheet.cell(row, 2).value = subject_name
        row += 1
        sheet.cell(row, 1).value = '报表类型'
        sheet.cell(row, 2).value = v_info['report_type']
        row += 1
        sheet.cell(row, 1).value = '报表数据'
        for table_row in report_data:
            col = 1
            row += 1
            for table_cell in table_row:
                col += 1
                sheet.cell(row, col).number_format = numbers.FORMAT_TEXT
                sheet.cell(row, col).value = table_cell

        for sentiment in sentiments:
            for i in range(2):
                ai_content = get_aigc(industry_description, subject_name,
                                      report_type=v_info['report_type'],
                                      report_data=report_data,
                                      sentiment=sentiment)
                print(ai_content)
                row += 1
                sheet.cell(row, 1).value = sentiment
                sheet.cell(row, 2).number_format = numbers.FORMAT_TEXT
                sheet.cell(row, 2).value = ai_content
    res_wb.remove(res_wb.worksheets[0])  # 删除默认的初始sheet
    res_wb.save('ai_results.xlsx')


if __name__ == '__main__':
    main()
