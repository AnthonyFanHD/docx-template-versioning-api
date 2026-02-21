import json
from copy import deepcopy
from docxtpl import DocxTemplate


def positive_points(version_id, doc: DocxTemplate, other_data, render_data):
    data = json.loads(other_data['POSITIVE_POINTS'])
    table = doc.tables[0]
    cell = table.rows[5].cells[0]
    old_p = cell.paragraphs[0]
    # new_p = old_p.insert_paragraph_before('正面1', old_p.style)
    for idx, row_text in enumerate(data):
        if idx == 0:
            for i, r in enumerate(old_p.runs):
                if i == 0:
                    r.text = row_text
                else:
                    r.text = ''
        else:
            new_p = deepcopy(old_p)
            new_p.runs[0].text = row_text
            for j, r in enumerate(new_p.runs):
                if j > 0:
                    r.text = ''
            old_p._p.addnext(new_p._element)
            old_p = new_p
    return doc
