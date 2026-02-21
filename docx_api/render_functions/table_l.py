import json

from docxtpl import DocxTemplate

from docx_api.render_functions import get_table_index, adapt_table_size, set_runs_text, set_run_style_table


def table_l(version_id, doc: DocxTemplate, other_data, render_data):
    data = json.loads(other_data['TABLE_L'])
    table_index = get_table_index(doc, '{{TABLE_L}}')
    if table_index is None:
        return
    table = doc.tables[table_index]
    adapt_table_size(table, len(data), len(data[0]))
    for row in range(len(data)):
        for col in range(len(data[row])):
            # print(f'渲染第 {row} 行，第 {col} 列, {data[row][col]}')
            if not table.rows[row].cells[col].paragraphs[0].runs:
                table.rows[row].cells[col].paragraphs[0].add_run(data[row][col])
                # set_run_style(table.rows[row].cells[col].paragraphs[0].runs[0])
            else:
                set_runs_text(table.rows[row].cells[col].paragraphs[0].runs, data[row][col])
            set_run_style_table(table.rows[row].cells[col].paragraphs[0].runs[0])
    return doc
