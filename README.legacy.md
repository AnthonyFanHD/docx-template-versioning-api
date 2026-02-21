## 目录说明

- `examples` - 模板和变量样例
- `storage` - 文件存储目录
- `tests` - 一些试验脚本
- `ddl.sql` - 数据库表结构

## 后端 Python

因为处理 word 文件的一个包，需要使用 Microsoft Word，所以需要使用 windows 系统（mac 也行）。

### 安装依赖

```shell
pip install sqlacodegen
pip install "sqlalchemy<2.0"
pip install python-docx
pip install docxtpl
pip install pypdf
pip install docx2txt
# windows only
pip install docx2pdf
pip install pdf2image
pip install flask
pip install flask_cors
pip install psycopg2-binary
pip install PyJWT
pip install waitress
pip install celery[redis]
pip install celery_once
pip install python-redis-lock
pip install openpyxl
pip install nanoid
pip install requests
# for Apache 2.4
pip install mod_wsgi
# use huey as task queue
pip install huey
# sqlacodegen sqlite:///storage\\db.sqlite3 > docxtpl_api/models.py
# sqlacodegen postgresql://docx:docx@192.168.50.102:5432/docx
pip install loguru
pip install langchain
pip install -U langchain-community
pip install openai
pip install -U langchain-openai
```

[pdf2image](https://pdf2image.readthedocs.io/en/latest/installation.html) 包需要 `poppler`
程序，请前往 <https://github.com/oschwartz10612/poppler-windows/releases/> 下载 windows
版本，并将 `poppler-23.01.0\Library\bin` 目录加入 `path` 环境变量。

### 数据库

PostgreSQL 表结构参考 [ddl.sql](database/ddl.sql)。

### 配置文件

将 `config.ini.example` 复制为 `docxtpl_api/config.ini` 并修改对应的值。

### 初始用户

执行 `views/user_api.py` 里的 `signup_user` 方法新建一个用户账号。

### 运行

启动 `app.py` 对应的 flask 程序。

### celery

```shell
celery -A docx_api.celery_app worker -l INFO -c 2 -P solo
```