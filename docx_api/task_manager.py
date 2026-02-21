import json
import os
import shutil

# import redis_lock
# import requests
#
# from docx_api.config import cfg
from docx_api.database import db_session
from docx_api.helpers import current_ts, generate_unique_id, copy_dir, storage_path, serialize_list
# from docx_api.lock import conn
from docx_api.models import Task, FileVersionVariable, FileVersion
from docx_api.renderer import render_version, render_version_helper, render_version_helper2


# from urllib.parse import urljoin


class TaskManager:
    TASK_PENDING = 0
    TASK_RUNNING = 2
    TASK_DONE = 1
    TASK_FAILED = -1

    @staticmethod
    def _add_task(task_name, task_hash, params):
        try:
            t = Task()
            t.task_name = task_name
            t.task_hash = task_hash
            t.task_params = params
            t.created_at = current_ts()
            t.status = TaskManager.TASK_PENDING
            db_session.add(t)
            db_session.commit()
            return t.id
        except Exception as e:
            raise e

    @staticmethod
    def add_version_task(version_id):
        task_name = f'render_version_{version_id}'
        task_hash = generate_unique_id()
        # copy files from version dir to task dir
        target_path = storage_path('tasks', task_hash[:2].lower(), task_hash)
        os.makedirs(target_path, exist_ok=True)
        src_file = storage_path('versions', str(version_id), f'{version_id}.docx')
        shutil.copy(src_file, target_path)
        copy_dir(storage_path('versions', str(version_id), 'inline_images'), os.path.join(target_path, 'inline_images'))
        # add task to db
        variables = db_session.query(FileVersionVariable) \
            .filter(FileVersionVariable.file_version_id == version_id).all()
        params = {
            'version_id': version_id,
            'variables': serialize_list(variables)
        }
        return TaskManager._add_task(task_name, task_hash, json.dumps(params))

    @staticmethod
    def run_version_task(task_id):
        task = db_session.get(Task, task_id)
        params = json.loads(task.task_params)
        # TODO: get remote resource files
        version_id = params.get('version_id')
        v: FileVersion = db_session.get(FileVersion, version_id)
        # if v.render_status == 2:
        #     print('already rendering:', version_id)
        #     return
        db_session.query(Task).filter(Task.id == task_id) \
            .update({Task.status: TaskManager.TASK_RUNNING})
        db_session.query(FileVersion).filter(FileVersion.id == version_id) \
            .update({FileVersion.render_status: TaskManager.TASK_RUNNING})
        db_session.commit()

        source_file_fullpath = storage_path('versions', str(version_id), f'{version_id}.docx')
        file_name = f'{version_id}_result.docx'
        file_name2 = f'{version_id}_result2.docx'
        result_dir = os.path.join('versions', str(version_id))
        os.makedirs(storage_path(result_dir), exist_ok=True)
        result_path = os.path.join(result_dir, file_name)
        result_file_fullpath = storage_path(result_path)
        result_file_fullpath_2 = storage_path(os.path.join(result_dir, file_name2))
        # render_version(version_id, task.task_hash, params.get('variables'), source_file_fullpath, result_file_fullpath)
        render_version_helper2(version_id, task.task_hash, params.get('variables'), source_file_fullpath, result_file_fullpath_2)
        # TODO: upload result file4
        db_session.query(Task).filter(Task.id == task_id) \
            .update({Task.status: TaskManager.TASK_DONE})
        db_session.query(FileVersion).filter(FileVersion.id == version_id) \
            .update({FileVersion.render_status: TaskManager.TASK_DONE})
        db_session.commit()
