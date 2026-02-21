from docx_api.task_manager import TaskManager
import time


"""ALl run"""
tm = TaskManager()
ts = time.time()
tm.run_version_task(18)
print(time.time() - ts)
"""DOC multiprocess test"""
# import json
# from docxtpl import DocxTemplate
#
# template_file = 'J:\\中诚信\\docx_api\\storage\\versions\\16\\16.docx'
# with open('variables.json', 'r', encoding='utf-8') as f:
#     variables = json.load(f)  # dist_file = 'J:\\中诚信\\docx_api\\storage\\versions\\16\\16_result3.docx'
#
# doc = DocxTemplate(template_file)
# render_data = {}
# other_data = {}
# for v in variables:
#     if v['variable_type'] in ['input', 'textarea', 'select']:
#         render_data[v['name']] = v['value']
#     else:
#         other_data[v['name']] = v['value']
# doc.render_init()
#
