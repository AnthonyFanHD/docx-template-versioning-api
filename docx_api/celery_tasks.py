from docx_api.celery_app import celery_app
from celery_once import QueueOnce
from docx_api.task_manager import TaskManager


@celery_app.task(base=QueueOnce, once={'graceful': True}, ignore_result=True)
def version_task(task_id):
    TaskManager.run_version_task(task_id)
    return task_id


@celery_app.task(base=QueueOnce, once={'graceful': True}, ignore_result=True)
def preview_task(task_id):
    pass
