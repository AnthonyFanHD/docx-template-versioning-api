from docx.enum.dml import MSO_COLOR_TYPE
from docxtpl import DocxTemplate
from docx.shared import RGBColor, Pt
import json
from docx_api.render_functions import get_table_index, adapt_table_size, set_runs_text, set_run_style_table


def table_b(version_id, doc: DocxTemplate, other_data, render_data):
    data = json.loads(other_data['TABLE_B'])
    table_index = get_table_index(doc, '{{TABLE_B}}')
    if table_index is None:
        return
    table = doc.tables[table_index]
    adapt_table_size(table, len(data), len(data[0]))
    for row in range(len(data)):
        for col in range(len(data[row])):
            if not data[row][col]:
                continue
            if not table.rows[row].cells[col].paragraphs[0].runs:
                table.rows[row].cells[col].paragraphs[0].add_run(data[row][col])
                # set_run_style(table.rows[row].cells[col].paragraphs[0].runs[0])
            else:
                set_runs_text(table.rows[row].cells[col].paragraphs[0].runs, data[row][col])
            set_run_style_table(table.rows[row].cells[col].paragraphs[0].runs[0])
            if row > 0 and col == 0:
                # 如果该行只有第一列有数据，其他列都为空,那么跳过
                if not data[row][1] and not data[row][2] and not data[row][3] and not data[row][4] and not data[row][5]:
                    continue
                table.rows[row].cells[col].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 0, 0)
    return doc
