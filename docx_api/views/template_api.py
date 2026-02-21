import os

from flask import jsonify, request, g, send_file
from flask.views import MethodView, View
from sqlalchemy import desc

from docx_api.config import cfg
from docx_api.database import db_session
from docx_api.helpers import storage_path, serialize, serialize_list, current_ts, preprocess_docx
from docx_api.models import Template, TemplateVariable, UploadFile


def _get_template_info(_id):
    template = db_session.get(Template, _id)
    template_data = serialize(template)
    # variables
    template_variables = db_session.query(TemplateVariable).filter(TemplateVariable.template_id == _id) \
        .order_by(TemplateVariable.page) \
        .all()

    prefix = cfg.get('DEFAULT', 'base_url')
    preview_images = []
    for f in os.listdir(storage_path('templates', str(_id), 'images')):
        preview_images.append(f)
    preview_images.sort()

    preview_images = [
        f'{prefix}/api/templates/{_id}/images/{img_file}' for img_file in preview_images
    ]

    template_data['variables'] = serialize_list(template_variables)
    template_data['images'] = preview_images
    return template_data


def _get_pagination_params():
    page = request.args.get('page')
    page = int(page) if page else 1
    page_size = request.args.get('page_size')
    page_size = int(page_size) if page_size else 10
    return page, page_size


class TemplateList(MethodView):
    def get(self):
        page, page_size = _get_pagination_params()
        query = db_session.query(Template).filter(Template.deleted_at == None)
        total = query.count()
        templates = query.order_by(desc(Template.id)) \
            .offset((page - 1) * page_size).limit(page_size) \
            .all()

        return jsonify({
            'data': serialize_list(templates),
            'meta': {'total': total}
        })

    def post(self):
        post_data = request.get_json()
        file = db_session.query(UploadFile).get(post_data['file_id'])
        # template
        t = Template()
        t.name = post_data['name']
        t.file_id = post_data['file_id']
        t.created_at = current_ts()
        t.created_by = g.user['id']
        t.created_by_user = g.user['username']
        db_session.add(t)
        db_session.commit()
        # get variables
        dist_dir = storage_path('templates', str(t.id))
        os.makedirs(dist_dir, exist_ok=True)
        preprocess_docx(storage_path(file.file_path), dist_dir, f'{t.id}.pdf')
        for variableData in post_data['variables']:
            v = TemplateVariable()
            v.page = variableData['page']
            v.name = variableData['name']
            v.variable_type = variableData['variable_type']
            v.extra_info = variableData['extra_info']
            v.description = variableData['description']
            v.default_value = variableData['default_value']
            v.load_default = variableData['load_default']
            v.template_id = t.id
            db_session.add(v)
        db_session.commit()

        return jsonify({
            'data': serialize(t)
        })


class TemplateDetail(MethodView):

    def get(self, _id):
        return jsonify({
            'data': _get_template_info(_id)
        })

    def delete(self, _id):
        t = db_session.get(Template, _id)
        t.deleted_at = current_ts()
        db_session.add(t)
        db_session.commit()
        return jsonify({
            'message': 'OK'
        })

    def put(self, _id):
        post_data = request.get_json()
        t = db_session.get(Template, _id)
        t.name = post_data['name']
        t.file_id = post_data['file_id']
        t.updated_at = current_ts()
        t.updated_by = g.user['id']
        t.updated_by_user = g.user['username']
        db_session.add(t)
        db_session.commit()
        # get variables
        variables = post_data['variables']
        existing_variables = db_session.query(TemplateVariable) \
            .filter(TemplateVariable.template_id == t.id).all()
        existing_variables_map = {}
        for v in existing_variables:
            existing_variables_map[v.name] = v
        variable_names = set()
        for v_info in variables:
            variable_names.add(v_info['name'])
            if v_info['name'] in existing_variables_map:
                existing_variable = existing_variables_map[v_info['name']]
                existing_variable.page = v_info['page']
                existing_variable.variable_type = v_info['variable_type']
                existing_variable.extra_info = v_info['extra_info']
                existing_variable.description = v_info['description']
                existing_variable.default_value = v_info['default_value']
                existing_variable.load_default = v_info['load_default']
                db_session.add(existing_variable)
            else:
                new_v = TemplateVariable()
                new_v.template_id = t.id
                new_v.page = v_info['page']
                new_v.name = v_info['name']
                new_v.variable_type = v_info['variable_type']
                new_v.extra_info = v_info['extra_info']
                new_v.description = v_info['description']
                new_v.default_value = v_info['default_value']
                new_v.load_default = v_info['load_default']
                db_session.add(new_v)
        for v in existing_variables:
            if v.name not in variable_names:
                db_session.delete(v)
        db_session.commit()

        return jsonify({
            'data': _get_template_info(_id)
        })


class DownloadTemplate(View):
    methods = ["GET"]

    def dispatch_request(self, template_id):
        t: Template = db_session.get(Template, template_id)
        f: UploadFile = db_session.get(UploadFile, t.file_id)
        filename = f.name
        return send_file(storage_path(f.file_path),
                         as_attachment=True, download_name=filename)
