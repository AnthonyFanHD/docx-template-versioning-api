from docxtpl import DocxTemplate


def proj_name(version_id, doc: DocxTemplate, other_data, render_data):
    render_data['PROJ_NAME'] = other_data['PROJ_NAME']
    return doc
