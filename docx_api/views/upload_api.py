import datetime
import json
import os.path
import shutil
import uuid
from urllib.parse import urljoin

from flask import request, jsonify, g
from flask.views import MethodView, View

from docx_api.celery_tasks import version_task
from docx_api.config import cfg
from docx_api.database import db_session
from docx_api.helpers import storage_path, current_ts, serialize, get_docx_variables, \
    _copy_inline_images_dir, generate_unique_id, get_docx_identifier
from docx_api.models import UploadFile, FileVersion, Project, Task
from docx_api.task_manager import TaskManager


def _handle_upload_file(f):
    year_month_str = datetime.datetime.now().strftime('%Y-%m')
    save_dir = os.path.join('upload', year_month_str)

    split_tup = os.path.splitext(f.filename)
    file_name = uuid.uuid1()
    file_extension = split_tup[-1]

    save_path = os.path.join(save_dir, f'{file_name}{file_extension}')

    os.makedirs(storage_path(save_dir), exist_ok=True)

    f.save(storage_path(save_path))
    u = g.user

    new_file = UploadFile()
    new_file.name = f.filename
    new_file.file_path = save_path
    new_file.created_at = current_ts()
    new_file.created_by = u['id']
    db_session.add(new_file)
    db_session.commit()
    file_data = serialize(new_file)
    return save_path, file_data


def _handle_upload_temp_file(f, save_file_name):
    save_dir = os.path.join('temp')
    split_tup = os.path.splitext(f.filename)
    file_extension = split_tup[-1]
    if file_extension != '.docx':
        return jsonify({
            'message': 'error extension:' + file_extension
        })
    save_path = os.path.join(save_dir, f'{save_file_name}.docx')

    os.makedirs(storage_path(save_dir), exist_ok=True)

    target_file = storage_path(save_path)
    f.save(target_file)
    return save_path


class UploadFileList(MethodView):
    def post(self):
        f = request.files['file']
        save_path, file_data = _handle_upload_file(f)
        file_data['variables'] = get_docx_variables(storage_path(save_path))

        return jsonify({'data': file_data})


class UploadFileVersionDocx(MethodView):
    def post(self, file_version_id):
        """
        给 Word 控件用，更新文件版本对应的文件
        """
        f = request.files['file']

        year_month_str = datetime.datetime.now().strftime('%Y-%m')
        uploaded_dir = os.path.join('upload', year_month_str)

        split_tup = os.path.splitext(f.filename)
        file_name = uuid.uuid1()
        file_extension = split_tup[-1]
        if file_extension != '.docx':
            return jsonify({
                'message': 'error extension:' + file_extension
            })
        version = db_session.query(FileVersion). \
            filter(FileVersion.id == file_version_id).first()

        project = db_session.query(Project). \
            filter(Project.id == version.project_id).first()
        template_id = project.template_id
        uploaded_fullpath = os.path.join(uploaded_dir, f'{file_name}{file_extension}')

        os.makedirs(storage_path(uploaded_dir), exist_ok=True)

        source_file = storage_path(uploaded_fullpath)
        f.save(source_file)

        result_dir = os.path.join('versions', str(file_version_id))
        os.makedirs(storage_path(result_dir), exist_ok=True)
        result_path = os.path.join(result_dir, f'{file_version_id}.docx')
        result_file = storage_path(result_path)
        # 移动到 versions/4/4.docx
        shutil.move(source_file, result_file)
        return jsonify({
            'message': 'OK'
        })


class UploadTempDocx(MethodView):
    def post(self, save_file_name):
        f = request.files['file']
        save_path = _handle_upload_temp_file(f, save_file_name)
        prefix = cfg.get('DEFAULT', 'base_url')

        return jsonify({
            'url': urljoin(prefix, save_path)
        })


class UploadOneFile(MethodView):
    def post(self):
        f = request.files['file']
        save_path, file_data = _handle_upload_file(f)
        return jsonify({'data': file_data})


class UploadFileDetail(MethodView):
    def delete(self, _id):
        t = db_session.get(UploadFile, _id)
        t.deleted_at = current_ts()
        db_session.add(t)
        db_session.commit()
        return jsonify({
            'message': 'OK'
        })


class UploadOldDocx(View):
    methods = ["POST"]

    def dispatch_request(self):
        f = request.files['file']
        save_path = _handle_upload_temp_file(f, f'{generate_unique_id()}')
        identifier = get_docx_identifier(storage_path(save_path))
        data = {
            'save_path': save_path,
            'identifier': identifier
        }
        if identifier:
            task = db_session.query(Task).filter(Task.task_hash == identifier).first()
            if task:
                task_params = json.loads(task.task_params)
                version_id = task_params.get('version_id')
                if version_id:
                    v = db_session.get(FileVersion, version_id)
                    data['version'] = serialize(v)
                    if v:
                        proj = db_session.get(Project, v.project_id)
                        data['project'] = serialize(proj)
        return jsonify(data)
