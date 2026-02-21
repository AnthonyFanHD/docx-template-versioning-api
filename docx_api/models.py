# coding: utf-8
from sqlalchemy import BigInteger, Column, Integer, SmallInteger, String, Text, text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()
metadata = Base.metadata


class FileVersionVariable(Base):
    __tablename__ = 'file_version_variables'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('file_version_variables_id_seq'::regclass)"))
    file_version_id = Column(BigInteger, nullable=False)
    page = Column(Integer, nullable=False, server_default=text("0"))
    name = Column(String, nullable=False, server_default=text("''::character varying"))
    value = Column(String, nullable=False, server_default=text("''::character varying"))
    variable_type = Column(String, nullable=False, server_default=text("''::character varying"))
    extra_info = Column(Text, nullable=False, server_default=text("''::text"))
    description = Column(String, nullable=False, server_default=text("''::character varying"))
    default_value = Column(String, nullable=False, server_default=text("''::character varying"))
    load_default = Column(SmallInteger, nullable=False, server_default=text("0"), comment='1接口拿，0默认')
    load_value = Column(String, nullable=False, server_default=text("''::character varying"), comment='接口获取的值')
    is_confirm = Column(SmallInteger, nullable=False, server_default=text("0"))
    annotation = Column(String, nullable=False, server_default=text("''::character varying"))
    load_ai = Column(SmallInteger, nullable=False, server_default=text("0"), comment='1 ai生成，0 不支持ai生成')
    old_value = Column(String, nullable=False, server_default=text("''::character varying"), comment='从旧文件获取的值')


class FileVersion(Base):
    __tablename__ = 'file_versions'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('file_versions_id_seq'::regclass)"))
    project_id = Column(BigInteger, nullable=False)
    version_number = Column(String, nullable=False, server_default=text("''::character varying"))
    created_at = Column(BigInteger, nullable=False)
    created_by = Column(BigInteger, nullable=False)
    created_by_user = Column(String, nullable=False)
    deleted_at = Column(BigInteger)
    updated_at = Column(BigInteger, nullable=False, server_default=text("0"))
    status = Column(SmallInteger, nullable=False, server_default=text("0"), comment='0未提交 1待审批 2已审批 3已完成')
    verify_num = Column(Integer, nullable=False, server_default=text("0"), comment='审批次数')
    render_status = Column(SmallInteger, nullable=False, server_default=text("0"),
                           comment='渲染状态 0-未渲染，1-成功 -1-失败 2-执行中')


class Industry(Base):
    __tablename__ = 'industries'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('industries_id_seq'::regclass)"))
    name = Column(String, nullable=False)


class Project(Base):
    __tablename__ = 'projects'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('projects_id_seq'::regclass)"))
    template_id = Column(BigInteger, nullable=False)
    template_name = Column(String, nullable=False)
    status = Column(SmallInteger, nullable=False, server_default=text("0"))
    created_at = Column(BigInteger, nullable=False)
    created_by_user = Column(String, nullable=False)
    created_by = Column(BigInteger, nullable=False)
    deleted_at = Column(BigInteger)
    industry_id = Column(BigInteger)
    name = Column(String, nullable=False)
    year = Column(Integer)


class TemplateVariable(Base):
    __tablename__ = 'template_variables'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('template_variables_id_seq'::regclass)"))
    template_id = Column(BigInteger, nullable=False, server_default=text("0"))
    page = Column(Integer, nullable=False, server_default=text("0"))
    name = Column(String, nullable=False, server_default=text("''::character varying"))
    variable_type = Column(String, nullable=False, server_default=text("''::character varying"))
    extra_info = Column(Text, nullable=False, server_default=text("''::text"))
    description = Column(String, nullable=False, server_default=text("''::character varying"))
    default_value = Column(String, nullable=False, server_default=text("''::character varying"))
    load_default = Column(SmallInteger, nullable=False, server_default=text("0"))
    load_ai = Column(SmallInteger, nullable=False, server_default=text("0"), comment='1 ai生成，0 不支持ai生成')


class Template(Base):
    __tablename__ = 'templates'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('templates_id_seq'::regclass)"))
    name = Column(String, nullable=False)
    file_id = Column(BigInteger)
    created_at = Column(BigInteger, nullable=False)
    created_by = Column(BigInteger, nullable=False)
    created_by_user = Column(String)
    updated_at = Column(BigInteger)
    updated_by = Column(BigInteger)
    updated_by_user = Column(String)
    deleted_at = Column(BigInteger)


class UploadFile(Base):
    __tablename__ = 'upload_files'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('upload_files_id_seq'::regclass)"))
    name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    created_at = Column(BigInteger, nullable=False)
    deleted_at = Column(BigInteger)
    created_by = Column(BigInteger, nullable=False)


class User(Base):
    __tablename__ = 'users'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('users_id_seq'::regclass)"))
    username = Column(String, nullable=False)
    password = Column(String)
    created_at = Column(BigInteger, nullable=False)


class Task(Base):
    __tablename__ = 'tasks'

    id = Column(BigInteger, primary_key=True, server_default=text("nextval('tasks_id_seq'::regclass)"))
    task_name = Column(String, nullable=False)
    task_hash = Column(String, nullable=False)
    task_params = Column(Text, nullable=False, server_default=text("{}"))
    worker_name = Column(String)
    weight = Column(Integer, nullable=False, server_default=text("0"))
    status = Column(SmallInteger, nullable=False, server_default=text("0"))
    created_at = Column(BigInteger, nullable=False)
    assigned_at = Column(BigInteger)
    started_at = Column(BigInteger)
    finished_at = Column(BigInteger)
