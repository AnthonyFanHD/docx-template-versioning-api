from flask import Flask
from flask_cors import CORS

from docx_api.config import cfg
from docx_api.database import db_session
from docx_api.decorators import token_required
from docx_api.views.ai_api import AiApi, AiCheckApi
from docx_api.views.data_api import DataApi
from docx_api.views.file_version_api import FileVersionVariables, DownloadResult, FileVersionAnnotation, \
    VersionDetailByProjectId, FileVersionAutoSave, FileVersionStatusMap, StartVerifyFileVersion, \
    EnsureVerifyFileVersion, FinalizeFileVersion
from docx_api.views.file_version_api import PreviewVersion
from docx_api.views.file_version_api import VersionDetail
from docx_api.views.industry_api import IndustryList
from docx_api.views.project_api import ProjectList, ProjectDetail, ProjectFromFile
from docx_api.views.template_api import TemplateList, TemplateDetail, DownloadTemplate
from docx_api.views.test_api import TestApi
from docx_api.views.upload_api import UploadFileList, UploadFileDetail, UploadOneFile, UploadFileVersionDocx, \
    UploadTempDocx, UploadOldDocx
from docx_api.views.user_api import UserLogin

app = Flask(__name__, static_folder=cfg.get('DEFAULT', 'storage_root'), static_url_path='/storage/')
app.config["SECRET_KEY"] = cfg.get('DEFAULT', 'secret_key')
app.config["CORS_EXPOSE_HEADERS"] = 'Content-Disposition'

CORS(app)


# automatically remove db session
@app.teardown_appcontext
def shutdown_session(exception=None):
    db_session.remove()


# Login
app.add_url_rule(f"/api/login", view_func=UserLogin.as_view('user-login'))
# Test
app.add_url_rule(f"/api/test", view_func=token_required(TestApi.as_view('test')))
# Upload files
app.add_url_rule(f"/api/upload-files", view_func=token_required(UploadFileList.as_view('upload-file-list')))
app.add_url_rule(f"/api/upload-one-file", view_func=token_required(UploadOneFile.as_view('upload-one-file')))
app.add_url_rule(f"/api/upload-files/<int:_id>", view_func=token_required(UploadFileDetail.as_view('file-detail')))
# 保存文件版本
app.add_url_rule(f"/api/upload-files-versions-docs/<int:file_version_id>",
                 view_func=UploadFileVersionDocx.as_view('upload-files-versions-docs'))
# 保存临时文件
app.add_url_rule(f"/api/upload-temp-docx/<string:save_file_name>",
                 view_func=UploadTempDocx.as_view('upload-temp-docx'))

app.add_url_rule(f"/api/upload-old-docx",
                 view_func=UploadOldDocx.as_view('upload-old-docx'))
# Industries
app.add_url_rule(f"/api/industries", view_func=token_required(IndustryList.as_view('industry-list')))

# Templates
app.add_url_rule(f"/api/templates", view_func=token_required(TemplateList.as_view('template-list')))
app.add_url_rule(f"/api/templates/<int:_id>", view_func=token_required(TemplateDetail.as_view('template-detail')))
app.add_url_rule(f"/api/templates/<int:template_id>/download",
                 view_func=token_required(DownloadTemplate.as_view('template-download')))

# Projects
app.add_url_rule(f"/api/projects", view_func=token_required(ProjectList.as_view('project-list')))
app.add_url_rule(f"/api/projects/<int:_id>", view_func=token_required(ProjectDetail.as_view('project-detail')))

app.add_url_rule(f"/api/project-from-file", view_func=token_required(ProjectFromFile.as_view('project-from-file')))

app.add_url_rule(f"/api/versions-by-project/<int:project_id>",
                 view_func=token_required(VersionDetailByProjectId.as_view('version-detail-by-project')))

# 给项目添加新版本文件
app.add_url_rule(f"/api/add-file-version",
                 view_func=token_required(FileVersionVariables.as_view('add-file-version-variables')))

# File Versions，详情、覆盖/另存为、删除
app.add_url_rule(f"/api/versions/<int:version_id>",
                 view_func=token_required(VersionDetail.as_view('version-detail')))

# 下载文件
app.add_url_rule(f"/api/versions/<int:version_id>/download",
                 view_func=token_required(DownloadResult.as_view('version-download-result')))

# 版本自动保存
app.add_url_rule(f"/api/file-version-auto-save",
                 view_func=token_required(FileVersionAutoSave.as_view('file-version-auto-save')))

app.add_url_rule(f"/api/preview-version",
                 view_func=token_required(PreviewVersion.as_view('preview-version')))

# 版本状态相关操作
app.add_url_rule(f"/api/file-version-status-map",
                 view_func=token_required(FileVersionStatusMap.as_view('file-version-status-map')))

app.add_url_rule(f"/api/start-verify-file-version-status",
                 view_func=token_required(StartVerifyFileVersion.as_view('start-verify-file-version-status')))

app.add_url_rule(f"/api/ensure-verify-file-version-status",
                 view_func=token_required(EnsureVerifyFileVersion.as_view('ensure-verify-file-version-status')))

app.add_url_rule(f"/api/finalize-file-version-status",
                 view_func=token_required(FinalizeFileVersion.as_view('finalize-verify-file-version-status')))

app.add_url_rule(f"/api/update-file-version-annotation",
                 view_func=token_required(FileVersionAnnotation.as_view('update-file-version-annotation')))

# load Data
app.add_url_rule(f"/api/data/<int:version_id>/<string:variable_name>",
                 view_func=token_required(DataApi.as_view('data')))

# AI gc
app.add_url_rule(f"/api/ai/<int:version_id>/<string:variable_name>",
                 view_func=token_required(AiApi.as_view('aigc')))
app.add_url_rule(f"/api/ai/<int:version_id>/<string:variable_name>/check",
                 view_func=token_required(AiCheckApi.as_view('aigc-check')))

if __name__ == '__main__':
    import waitress

    host = cfg.get('DEFAULT', 'host', fallback='0.0.0.0')
    port = cfg.getint('DEFAULT', 'port', fallback=5001)
    debug = cfg.getboolean('DEFAULT', 'debug', fallback=True)
    if debug:
        app.run(host=host, port=port, debug=False)  # debug
    else:
        waitress.serve(app, listen=f"{host}:{port}")  # run
