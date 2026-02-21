import json
import os
import shutil

from flask import jsonify, request, g
from flask.views import MethodView, View
from sqlalchemy import desc

from docx_api.celery_tasks import version_task
from docx_api.task_manager import TaskManager
from docx_api.database import db_session
from docx_api.helpers import serialize_list, serialize, current_ts, _copy_inline_images_dir
from docx_api.helpers import storage_path
from docx_api.models import Project, FileVersion, Template, UploadFile, TemplateVariable, FileVersionVariable, Task


def _get_pagination_params():
    page = request.args.get('page')
    page = int(page) if page else 1
    page_size = request.args.get('page_size')
    page_size = int(page_size) if page_size else 10
    return page, page_size


class ProjectList(MethodView):
    def get(self):
        page, page_size = _get_pagination_params()
        query = db_session.query(Project).filter(Project.deleted_at == None)
        total = query.count()
        projects = query.order_by(desc(Project.id)) \
            .offset((page - 1) * page_size).limit(page_size) \
            .all()
        projects = serialize_list(projects)
        data = []
        # file versions
        for p in projects:
            file_versions = db_session.query(FileVersion).filter(FileVersion.project_id == p['id']) \
                .filter(FileVersion.deleted_at == None).filter(FileVersion.version_number != '').order_by(
                desc(FileVersion.id)).all()
            p['file_versions'] = serialize_list(file_versions)
            data.append(p)

        return jsonify({
            'data': data,
            'meta': {'total': total}
        })

    def post(self):
        post_data = request.get_json()
        t = db_session.get(Template, post_data['template_id'])

        project = Project()
        project.name = post_data['name']
        project.template_id = post_data['template_id']
        project.template_name = t.name
        project.industry_id = post_data['industry_id']
        project.year = int(post_data['year'])

        project.created_at = current_ts()
        project.created_by = g.user['id']
        project.created_by_user = g.user['username']
        db_session.add(project)
        db_session.commit()

        # 新增一个默认版本
        default_version = FileVersion()
        default_version.project_id = project.id
        default_version.version_number = ''
        default_version.created_at = current_ts()
        default_version.updated_at = current_ts()
        default_version.created_by = g.user['id']
        default_version.created_by_user = g.user['username']
        db_session.add(default_version)
        db_session.commit()

        # 复制文件
        t = db_session.get(Template, project.template_id)
        template_file = db_session.get(UploadFile, t.file_id)
        file_path = storage_path(template_file.file_path)
        target_path = storage_path('versions', str(default_version.id))
        os.makedirs(target_path, exist_ok=True)
        target_file = os.path.join(target_path, f'{str(default_version.id)}.docx')
        shutil.copy(file_path, target_file)

        # 复制inline_images
        _copy_inline_images_dir(project.template_id, default_version.id)
        # 新增文件对应变量
        template_variables = db_session.query(TemplateVariable).filter(
            TemplateVariable.template_id == post_data['template_id']) \
            .all()

        for one in template_variables:
            v = FileVersionVariable()
            v.page = one.page
            v.value = ''
            v.name = one.name
            v.variable_type = one.variable_type
            v.extra_info = one.extra_info
            v.description = one.description
            v.default_value = one.default_value
            v.load_default = one.load_default
            v.file_version_id = default_version.id
            v.load_ai = one.load_ai
            db_session.add(v)
        db_session.commit()

        # 更新结果文件
        # _render_version_file(default_version.id)
        # render_version.apply_async((default_version.id,))
        task_id = TaskManager.add_version_task(default_version.id)
        version_task.apply_async((task_id,))
        data = serialize(project)
        data['file_versions'] = [serialize(default_version)]

        # file_version_variables添加
        data['file_versions'][0]['file_version_variables'] = serialize_list(template_variables)

        return jsonify({
            'data': data
        })


class ProjectDetail(MethodView):
    def get(self, _id):
        project = db_session.get(Project, _id)
        file_versions = db_session.query(FileVersion).filter(FileVersion.project_id == project.id) \
            .order_by(desc(FileVersion.id)).all()
        data = serialize(project)

        data['file_versions'] = serialize_list(file_versions)

        new_data = []

        for one in data['file_versions']:
            version_variables = db_session.query(FileVersionVariable).filter(
                FileVersionVariable.file_version_id == int(one['id'])) \
                .all()
            one['file_version_variables'] = serialize_list(version_variables)
            new_data.append(one)
        data['file_versions'] = new_data
        return jsonify({
            'data': data
        })


"""
从上传的文件识别已有的项目
"""


class ProjectFromFile(View):
    methods = ["POST"]

    def dispatch_request(self):
        post_data = request.get_json()
        t = db_session.get(Template, post_data['template_id'])

        project = Project()
        project.name = post_data['name']
        project.template_id = post_data['template_id']
        project.template_name = t.name
        project.industry_id = post_data['industry_id']
        project.year = int(post_data['year'])

        project.created_at = current_ts()
        project.created_by = g.user['id']
        project.created_by_user = g.user['username']
        db_session.add(project)
        db_session.commit()

        # 新增一个默认版本
        default_version = FileVersion()
        default_version.project_id = project.id
        default_version.version_number = ''
        default_version.created_at = current_ts()
        default_version.updated_at = current_ts()
        default_version.created_by = g.user['id']
        default_version.created_by_user = g.user['username']
        db_session.add(default_version)
        db_session.commit()

        # 复制文件
        t = db_session.get(Template, project.template_id)
        template_file = db_session.get(UploadFile, t.file_id)
        file_path = storage_path(template_file.file_path)
        target_path = storage_path('versions', str(default_version.id))
        os.makedirs(target_path, exist_ok=True)
        target_file = os.path.join(target_path, f'{str(default_version.id)}.docx')
        shutil.copy(file_path, target_file)

        # 复制inline_images
        _copy_inline_images_dir(project.template_id, default_version.id)
        # 获取上传文件的 variable 值
        variables_dict = {}
        identifier = post_data['identifier']
        if identifier:
            task = db_session.query(Task).filter(Task.task_hash == identifier).first()
            if task:
                task_params = json.loads(task.task_params)
                task_variables = task_params.get('variables')
                for task_variable in task_variables:
                    variables_dict[task_variable['name']] = task_variable['value']

        # 新增文件对应变量
        template_variables = db_session.query(TemplateVariable).filter(
            TemplateVariable.template_id == post_data['template_id']) \
            .all()

        for one in template_variables:
            v = FileVersionVariable()
            v.page = one.page
            v.name = one.name
            v.value = variables_dict[v.name] if v.name in variables_dict else ''
            v.variable_type = one.variable_type
            v.extra_info = one.extra_info
            v.description = one.description
            v.default_value = one.default_value
            v.load_default = one.load_default
            v.file_version_id = default_version.id
            v.load_ai = one.load_ai
            db_session.add(v)
        db_session.commit()

        # 更新结果文件
        # _render_version_file(default_version.id)
        # render_version.apply_async((default_version.id,))
        task_id = TaskManager.add_version_task(default_version.id)
        version_task.apply_async((task_id,))
        data = serialize(project)
        data['file_versions'] = [serialize(default_version)]

        # file_version_variables添加
        data['file_versions'][0]['file_version_variables'] = serialize_list(template_variables)

        return jsonify({
            'data': data
        })
