import os
import shutil
import time
from urllib.parse import urljoin

from flask import jsonify, request, g, send_file
from flask.views import MethodView, View
from sqlalchemy import desc

from docx_api.celery_tasks import version_task
from docx_api.config import cfg
from docx_api.database import db_session
from docx_api.helpers import storage_path, serialize_list, serialize, current_ts, _copy_inline_images_dir, \
    _copy_inline_images_for_preview
from docx_api.models import FileVersionVariable, FileVersion, Project, Template, UploadFile, TemplateVariable
from docx_api.renderer import render_preview
from docx_api.task_manager import TaskManager


class VersionDetail(MethodView):
    def get(self, version_id):
        """
        版本信息详情
        :param version_id:
        :return:
        """
        version = db_session.get(FileVersion, version_id)
        project = db_session.get(Project, version.project_id)
        data = serialize(version)
        data['project'] = serialize(project)

        file_version_variables = db_session.query(FileVersionVariable) \
            .filter(FileVersionVariable.file_version_id == version.id) \
            .order_by(FileVersionVariable.page) \
            .order_by(FileVersionVariable.id) \
            .all()

        # 统计各类参数数量
        data['sum_variables_num'] = len(file_version_variables)
        load_num = 0
        for one in file_version_variables:
            if one.value == one.default_value and one.value != '':
                load_num += 1
        data['not_load_num'] = data['sum_variables_num'] - load_num
        data['load_num'] = load_num
        # 判断是否来自旧文件，需要修改
        variables_data = serialize_list(file_version_variables)
        for item in variables_data:
            item['need_update'] = 0
            if item['value'] and item['old_value'] and item['value'] == item['old_value']:
                if '2023' in item['value']:
                    item['need_update'] = 1
        data['file_version_variables'] = variables_data

        return jsonify({
            'data': data
        })

    # 编辑的保存和另存为
    def put(self, version_id):
        tmp = db_session.query(FileVersion).filter(FileVersion.deleted_at == None) \
            .filter(FileVersion.id == version_id).first()
        if tmp is None:
            return jsonify({
                'message': 'error file_version_id'
            })
        old_version: FileVersion = db_session.get(FileVersion, version_id)
        post_data = request.get_json()
        # 创建新版本 or 覆盖旧版本
        version_number = str(post_data['version_number'])
        if version_number == old_version.version_number or old_version.version_number == '':
            # 版本号相同 或 空版本号赋新值，覆盖旧版本
            version = old_version
            version.updated_at = current_ts()
            version.version_number = version_number
            # 状态改成未提交
            version.status = 0
            # 校验传值
            for variableDict in post_data['variables']:
                variableName = variableDict['name']
                v = db_session.query(FileVersionVariable).filter(
                    FileVersionVariable.file_version_id == version_id). \
                    filter(FileVersionVariable.name == variableName).first()
                if v is None:
                    return jsonify({
                        'message': 'error ' + variableName
                    })
            # file_version_variable表更新
            for variableDict in post_data['variables']:
                variableName = variableDict['name']
                variableValue = variableDict['value']
                variableLoadValue = variableDict['load_value']
                v = db_session.query(FileVersionVariable).filter(
                    FileVersionVariable.file_version_id == version_id). \
                    filter(FileVersionVariable.name == variableName).first()
                v.value = variableValue
                v.load_value = variableLoadValue
                db_session.add(v)

            db_session.add(version)
            db_session.commit()
            version_id = version.id

            project = db_session.query(Project). \
                filter(Project.id == version.project_id).first()
            # 复制inline_images
            _copy_inline_images_dir(project.template_id, version_id)
        else:
            # 版本号不同 ，创建新版本

            # 校验传值
            for variableDict in post_data['variables']:
                variableName = variableDict['name']
                v = db_session.query(FileVersionVariable). \
                    filter(FileVersionVariable.file_version_id == version_id). \
                    filter(FileVersionVariable.name == variableName).first()
                if v is None:
                    return jsonify({
                        'message': 'error ' + variableName
                    })

            version = FileVersion()
            version.project_id = old_version.project_id
            version.version_number = version_number
            version.created_at = current_ts()
            version.updated_at = current_ts()
            version.created_by = g.user['id']
            version.created_by_user = g.user['username']
            db_session.add(version)
            db_session.commit()
            old_version_id = version_id
            version_id = version.id

            # 从之前版本中读取变量默认参数，插入
            old_file_version_variables = db_session.query(FileVersionVariable).filter(
                FileVersionVariable.file_version_id == old_version_id) \
                .all()
            for one in old_file_version_variables:
                v = FileVersionVariable()
                v.page = one.page
                v.value = ''
                v.name = one.name
                v.variable_type = one.variable_type
                v.extra_info = one.extra_info
                v.description = one.description
                v.default_value = one.default_value
                v.load_default = one.load_default
                v.file_version_id = version_id
                v.load_ai = one.load_ai
                db_session.add(v)
            db_session.commit()

            # file_version_variable表根据传的新值进行update
            for variableDict in post_data['variables']:
                variableName = variableDict['name']
                variableValue = variableDict['value']
                variableLoadValue = variableDict['load_value']
                exist_one = db_session.query(FileVersionVariable).filter(
                    FileVersionVariable.file_version_id == version_id) \
                    .filter(FileVersionVariable.name == variableName).first()
                exist_one.value = variableValue
                exist_one.load_value = variableLoadValue
                db_session.add(exist_one)
            db_session.commit()

            # 移动临时文件到目录
            # post_data['temp_file_path'] = <REDACTED>
            tmp_file_name = str(post_data['temp_file_path']) + '.docx'
            file_path = os.path.join('temp', tmp_file_name)
            source_file = storage_path(file_path)
            target_path = storage_path('versions', str(version_id))
            os.makedirs(target_path, exist_ok=True)
            target_file = os.path.join(target_path, f'{str(version_id)}.docx')
            shutil.move(source_file, target_file)

            project = db_session.query(Project). \
                filter(Project.id == version.project_id).first()
            # 复制inline_images
            _copy_inline_images_dir(project.template_id, version_id)

        # 更新结果文件
        # _render_version_file(version_id)
        # render_version.apply_async((version_id,))
        task_id = TaskManager.add_version_task(version_id)
        version_task.apply_async((task_id,))
        return jsonify({
            'data': {'version_id': version_id}
        })

    def delete(self, version_id):
        t = db_session.get(FileVersion, version_id)
        t.deleted_at = current_ts()
        db_session.add(t)
        db_session.commit()

        return jsonify({
            'message': 'OK'
        })


class VersionDetailByProjectId(MethodView):
    def get(self, project_id):
        """
        版本信息详情
        :param version_id:
        :return:
        """
        project = db_session.get(Project, project_id)
        data = {}
        data['project'] = serialize(project)

        file_version_variables = db_session.query(TemplateVariable).filter(
            TemplateVariable.template_id == project.template_id).order_by(desc(TemplateVariable.id)) \
            .all()
        data['file_version_variables'] = serialize_list(file_version_variables)
        data['sum_variables_num'] = len(data['file_version_variables'])
        load_num = 0

        data['not_load_num'] = data['sum_variables_num'] - load_num
        data['load_num'] = load_num
        data['updated_at'] = ''

        return jsonify({
            'data': data
        })


class FileVersionAutoSave(MethodView):
    def post(self):
        post_data = request.get_json()
        project_id = int(post_data['project_id'])
        file_version_id = post_data['file_version_id']
        cur_date_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

        # 第一次自动保存，添加新版本文件
        if file_version_id == '':

            if 'temp_file_path' not in post_data:
                return jsonify({
                    'message': 'need param: temp_file_path'
                })
            version_number = '自动保存-' + cur_date_time
            project = db_session.query(Project).filter(Project.id == project_id).first()
            # file_versions
            version = FileVersion()
            version.project_id = project_id
            version.version_number = version_number
            version.created_at = current_ts()
            version.updated_at = current_ts()
            version.created_by = g.user['id']
            version.created_by_user = g.user['username']
            db_session.add(version)
            db_session.commit()
            version_id = version.id

            # 从模板中读取变量默认参数，插入
            template_variables = db_session.query(TemplateVariable).filter(
                TemplateVariable.template_id == project.template_id) \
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
                v.file_version_id = version_id
                v.load_ai = one.load_ai
                db_session.add(v)
            db_session.commit()

            # file_version_variable
            for variableDict in post_data['variables']:
                variableValue = variableDict['value']
                variableName = variableDict['name']
                variableLoadValue = variableDict['load_value']
                exist_one = db_session.query(FileVersionVariable).filter(
                    FileVersionVariable.file_version_id == version_id) \
                    .filter(FileVersionVariable.name == variableName).first()
                if exist_one is None:
                    continue
                exist_one.value = variableValue
                exist_one.load_value = variableLoadValue
                db_session.add(exist_one)
            db_session.commit()

            # 移动临时文件到对应目录
            # temp_file_path = 'xxx'
            tmp_file_name = str(post_data['temp_file_path']) + '.docx'
            file_path = storage_path(os.path.join('temp', tmp_file_name))
            target_path = storage_path('versions', str(version_id))
            os.makedirs(target_path, exist_ok=True)
            target_file = os.path.join(target_path, f'{str(version_id)}.docx')
            shutil.move(file_path, target_file)

            # 复制inline_images
            _copy_inline_images_dir(project.template_id, version_id)

        # 更新自动保存的文件
        else:
            version = db_session.get(FileVersion, file_version_id)
            version_number = '自动保存-' + cur_date_time
            version.version_number = version_number
            version.updated_at = current_ts()
            version.created_by = g.user['id']
            db_session.add(version)
            db_session.commit()
            version_id = version.id

            project = db_session.query(Project).filter(Project.id == project_id).first()
            # file_version_variable
            for variableDict in post_data['variables']:
                variableValue = variableDict['value']
                variableName = variableDict['name']
                variableLoadValue = variableDict['load_value']
                exist_one = db_session.query(FileVersionVariable).filter(
                    FileVersionVariable.file_version_id == version_id) \
                    .filter(FileVersionVariable.name == variableName).first()
                if exist_one is None:
                    continue
                exist_one.value = variableValue
                exist_one.load_value = variableLoadValue
                db_session.add(exist_one)
            db_session.commit()

            # 复制inline_images
            _copy_inline_images_dir(project.template_id, version_id)

        # 更新结果文件
        # _render_version_file(version_id)
        # render_version.apply_async((version_id,))
        task_id = TaskManager.add_version_task(version_id)
        version_task.apply_async((task_id,))

        query = db_session.query(FileVersionVariable).filter(FileVersionVariable.file_version_id == version_id)
        res = query.order_by(desc(FileVersionVariable.id)) \
            .all()
        return jsonify({
            'data': {'version_id': version_id, 'variables': serialize_list(res)}
        })


class PreviewVersion(View):
    methods = ["POST"]

    def dispatch_request(self):
        post_data = request.get_json()
        # project_id = int(post_data['project_id'])
        file_version_id = post_data['file_version_id']
        temp_file_path = str(post_data['temp_file_path'])
        # 移动临时模板文件
        tmp_file_name = temp_file_path + '.docx'
        file_path = storage_path(os.path.join('temp', tmp_file_name))
        target_path = storage_path('previews', temp_file_path)
        os.makedirs(target_path, exist_ok=True)
        target_file = os.path.join(target_path, tmp_file_name)
        shutil.copy(file_path, target_file)

        # 复制inline_images
        _copy_inline_images_for_preview(file_version_id, temp_file_path)
        # render
        variables_dict = {}
        for v in post_data['variables']:
            variables_dict[v['name']] = v['value']
        preview_file = render_preview(file_version_id, temp_file_path, variables_dict)
        prefix = cfg.get('DEFAULT', 'base_url')
        preview_url = urljoin(prefix, preview_file)

        return jsonify({
            'data': {'version_id': file_version_id, 'url': preview_url}
        })


class FileVersionVariables(MethodView):
    # 新增文件
    def post(self):
        post_data = request.get_json()
        project_id = post_data['project_id']

        version_number = ''
        project = db_session.query(Project).filter(Project.id == project_id).first()

        # file_versions
        version = FileVersion()
        version.project_id = project_id
        version.version_number = version_number
        version.created_at = current_ts()
        version.updated_at = current_ts()
        version.created_by = g.user['id']
        version.created_by_user = g.user['username']
        db_session.add(version)
        db_session.commit()

        version_id = version.id

        # 从模板中读取变量默认参数，插入
        template_variables = db_session.query(TemplateVariable).filter(
            TemplateVariable.template_id == project.template_id) \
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
            v.file_version_id = version_id
            v.load_ai = one.load_ai
            db_session.add(v)
        db_session.commit()

        # 新增文件是从模板复制，不会传参数

        # 复制文件
        t = db_session.get(Template, project.template_id)
        template_file = db_session.get(UploadFile, t.file_id)
        file_path = storage_path(template_file.file_path)
        target_path = storage_path('versions', str(version_id))
        os.makedirs(target_path, exist_ok=True)
        target_file = os.path.join(target_path, f'{str(version_id)}.docx')
        shutil.copy(file_path, target_file)

        # 复制inline_images
        _copy_inline_images_dir(project.template_id, version_id)

        # 更新结果文件
        # render_version.apply_async((version_id,))
        task_id = TaskManager.add_version_task(version_id)
        version_task.apply_async((task_id,))
        query = db_session.query(FileVersionVariable).filter(FileVersionVariable.file_version_id == version_id)
        res = query.order_by(desc(FileVersionVariable.id)) \
            .all()
        return jsonify({
            'data': {'version_id': version_id, 'variables': serialize_list(res)}
        })


class FileVersionAnnotation(MethodView):

    def put(self):
        post_data = request.get_json()
        file_version_id = post_data['file_version_id']
        tmp = db_session.query(FileVersion).filter(FileVersion.deleted_at == None) \
            .filter(FileVersion.id == file_version_id).first()
        if tmp is None:
            return jsonify({
                'message': 'error file_version_id'
            })

        for one in post_data['variables']:
            id = one['id']
            v = db_session.query(FileVersionVariable).filter(FileVersionVariable.file_version_id == file_version_id). \
                filter(FileVersionVariable.id == id).first()
            v.is_confirm = one['is_confirm']
            v.annotation = one['annotation']
            db_session.add(v)

        db_session.commit()

        return jsonify({
            'message': 'OK'
        })


class DownloadResult(View):
    methods = ["GET"]

    def dispatch_request(self, version_id):
        version = db_session.query(FileVersion).filter(FileVersion.id == version_id).first()
        project = db_session.query(Project).filter(Project.id == version.project_id).first()
        filename = f'{project.name}_{version.version_number}.docx'
        return send_file(storage_path('versions', str(version_id), f'{version_id}_result.docx'),
                         as_attachment=True, download_name=filename)


class StartVerifyFileVersion(MethodView):

    def put(self):
        post_data = request.get_json()
        file_version_id = post_data['file_version_id']
        one = db_session.query(FileVersion). \
            filter(FileVersion.id == file_version_id).first()
        if one.status != 0:
            return jsonify({
                'message': 'error file_version_id'
            })

        one.status = 1
        db_session.add(one)
        db_session.commit()

        project = db_session.query(Project).filter(Project.id == one.project_id).first()
        # 新建后就为【编辑中】
        # 有版本进入审批就是审批中
        # 有版本定稿就是已完成

        # 有版本进入审批
        update_project_status = 1
        if project.status < update_project_status:
            project.status = update_project_status
            db_session.add(project)
            db_session.commit()

        return jsonify({
            'message': 'OK'
        })


class EnsureVerifyFileVersion(MethodView):

    def put(self):
        post_data = request.get_json()
        file_version_id = post_data['file_version_id']
        one = db_session.query(FileVersion). \
            filter(FileVersion.id == file_version_id).first()
        if one.status != 1:
            return jsonify({
                'message': 'error file_version_id'
            })

        one.verify_num += 1
        one.status = 2
        db_session.add(one)
        db_session.commit()

        project = db_session.query(Project).filter(Project.id == one.project_id).first()
        # 新建后就为【编辑中】
        # 有版本进入审批就是审批中
        # 有版本定稿就是已完成

        return jsonify({
            'message': 'OK'
        })


class FinalizeFileVersion(MethodView):

    def put(self):
        post_data = request.get_json()
        file_version_id = post_data['file_version_id']
        one = db_session.query(FileVersion). \
            filter(FileVersion.id == file_version_id).first()
        if one.status != 2:
            return jsonify({
                'message': 'error file_version_id'
            })

        one.status = 3
        db_session.add(one)
        db_session.commit()

        project = db_session.query(Project).filter(Project.id == one.project_id).first()
        # 新建后就为【编辑中】
        # 有版本进入审批就是审批中
        # 有版本定稿就是已完成

        # 有版本定稿就是已完成
        update_project_status = 2
        if project.status < update_project_status:
            project.status = update_project_status
            db_session.add(project)
            db_session.commit()

        return jsonify({
            'message': 'OK'
        })


class FileVersionStatusMap(MethodView):
    def get(self):
        map_status_file_version = [
            {"status": 0, "name": "未提交"},
            {"status": 1, "name": "待审批"},
            {"status": 2, "name": "已审批"},
            {"status": 3, "name": "已定稿"},
        ]
        map_status_project = [
            {"status": 0, "name": "编辑中"},
            {"status": 1, "name": "审批中"},
            {"status": 2, "name": "已完成"},
        ]
        return jsonify({"file_version": map_status_file_version, 'project': map_status_project})
