import os
import shutil

import openpyxl

from docx_api.database import db_session
from docx_api.models import TemplateVariable


def insert_image_variables(template_id):
    existing_variables = (db_session.query(TemplateVariable)
                          .filter(TemplateVariable.variable_type == 'file')
                          .filter(TemplateVariable.template_id == template_id).all())
    if len(existing_variables):
        print('image variable exists')
        return

    images = [(7, 'IMAGE_A', 'file', '报表A'),
              (7, 'IMAGE_B', 'file', '报表B'),
              (17, 'IMAGE_C', 'file', '附件C'),
              (17, 'IMAGE_D', 'file', '附件D')]

    for page, name, variable_type, desc in images:
        v = TemplateVariable(
            template_id=template_id,
            page=page,
            name=name,
            variable_type=variable_type,
            description=desc
        )
        db_session.add(v)
    db_session.commit()
    os.makedirs(f'../storage/templates/{template_id}/inline_images/', exist_ok=True)
    for page, name, *info in images:
        shutil.copy(f'../examples/{name}.png', f'../storage/templates/{template_id}/inline_images/')


def update_variables(template_id, xlsx_file):
    wb = openpyxl.load_workbook(xlsx_file)
    sheet = wb.active
    variable_dict = {}
    for row in range(2, sheet.max_row + 1):
        name = sheet.cell(row, 3).value
        if not name:
            continue
        variable_type = sheet.cell(row, 2).value
        variable_desc = sheet.cell(row, 6).value
        variable_load = sheet.cell(row, 7).value
        variable_dict[name] = (variable_type, variable_desc, variable_load)
    existing_variables = db_session.query(TemplateVariable).filter(TemplateVariable.template_id == template_id).all()
    for v in existing_variables:
        if v.name in variable_dict:
            variable_type = variable_dict[v.name][0]
            if variable_type:
                v.variable_type = variable_type
            variable_desc = variable_dict[v.name][1]
            if variable_desc:
                v.description = variable_desc
            variable_load = variable_dict[v.name][2]
            if variable_load is not None:
                v.load_default = int(variable_load)
            db_session.add(v)
    db_session.commit()


if __name__ == '__main__':
    insert_image_variables(1)
    update_variables(1, r'../examples/债权投资计划.xlsx')
    exit()
