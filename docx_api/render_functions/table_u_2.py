import json

from docxtpl import DocxTemplate

from docx_api.render_functions import get_table_index, adapt_table_size, set_runs_text, set_run_style_table


# version_id 数据库模板id
# doc 文档对象
# data 数据 纯二维数组
def table_u_2(version_id, doc: DocxTemplate, other_data, render_data):
    data = json.loads(other_data['TABLE_U_2'])
    table_index = get_table_index(doc, '{{TABLE_U_2}}')
    if table_index is None:
        return
    table = doc.tables[table_index]
    adapt_table_size(table, len(data), len(data[0]))
    # 渲染数据
    for row in range(len(data)):
        for col in range(len(data[row])):
            if not data[row][col]:
                continue
            if not table.rows[row].cells[col].paragraphs[0].runs:
                table.rows[row].cells[col].paragraphs[0].add_run(data[row][col])
            else:
                set_runs_text(table.rows[row].cells[col].paragraphs[0].runs, data[row][col])
            set_run_style_table(table.rows[row].cells[col].paragraphs[0].runs[0])
    return doc
