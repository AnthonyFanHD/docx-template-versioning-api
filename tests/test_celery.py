from docx_api.celery_tasks import version_task


def test_celery():
    version_task.apply_async((1,))


if __name__ == '__main__':
    test_celery()
    exit()
