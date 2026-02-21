-- public.file_version_variables definition

-- Drop table

-- DROP TABLE public.file_version_variables;

CREATE TABLE public.file_version_variables (
	id bigserial NOT NULL,
	file_version_id int8 NOT NULL,
	page int4 NOT NULL DEFAULT 0,
	"name" varchar NOT NULL DEFAULT ''::character varying,
	value varchar NOT NULL DEFAULT ''::character varying,
	variable_type varchar NOT NULL DEFAULT ''::character varying,
	extra_info text NOT NULL DEFAULT ''::text,
	description varchar NOT NULL DEFAULT ''::character varying,
	default_value varchar NOT NULL DEFAULT ''::character varying,
	load_default int2 NOT NULL DEFAULT 0,
	load_value varchar NOT NULL DEFAULT ''::character varying,
	is_confirm int2 NOT NULL DEFAULT 0,
	annotation varchar NOT NULL DEFAULT ''::character varying,
	load_ai int2 NOT NULL DEFAULT 0,
	old_value varchar NOT NULL DEFAULT ''::character varying,
	CONSTRAINT file_version_variables_pk PRIMARY KEY (id)
);


-- public.file_versions definition

-- Drop table

-- DROP TABLE public.file_versions;

CREATE TABLE public.file_versions (
	id bigserial NOT NULL,
	project_id int8 NOT NULL,
	version_number varchar NOT NULL DEFAULT ''::character varying,
	created_at int8 NOT NULL,
	created_by int8 NOT NULL,
	created_by_user varchar NOT NULL,
	deleted_at int8 NULL,
	updated_at int8 NOT NULL DEFAULT 0,
	status int2 NOT NULL DEFAULT 0,
	verify_num int4 NOT NULL DEFAULT 0,
	render_status int2 NOT NULL DEFAULT 0,
	CONSTRAINT file_versions_pk PRIMARY KEY (id)
);


-- public.industries definition

-- Drop table

-- DROP TABLE public.industries;

CREATE TABLE public.industries (
	id bigserial NOT NULL,
	"name" varchar NOT NULL,
	CONSTRAINT industries_pk PRIMARY KEY (id)
);


-- public.projects definition

-- Drop table

-- DROP TABLE public.projects;

CREATE TABLE public.projects (
	id bigserial NOT NULL,
	template_id int8 NOT NULL,
	template_name varchar NOT NULL,
	status int2 NOT NULL DEFAULT 0,
	created_at int8 NOT NULL,
	created_by_user varchar NOT NULL,
	created_by int8 NOT NULL,
	deleted_at int8 NULL,
	industry_id int8 NULL,
	"name" varchar NOT NULL,
	"year" int4 NULL,
	CONSTRAINT projects_pk PRIMARY KEY (id)
);


-- public.tasks definition

-- Drop table

-- DROP TABLE public.tasks;

CREATE TABLE public.tasks (
	id bigserial NOT NULL,
	task_name varchar NOT NULL,
	task_hash varchar NOT NULL,
	task_params text NULL,
	worker_name varchar NULL,
	weight int4 NULL DEFAULT 0,
	status int2 NULL DEFAULT 0,
	created_at int8 NULL,
	assigned_at int8 NULL,
	started_at int8 NULL,
	finished_at int8 NULL,
	CONSTRAINT tasks_pk PRIMARY KEY (id)
);


-- public.template_variables definition

-- Drop table

-- DROP TABLE public.template_variables;

CREATE TABLE public.template_variables (
	id bigserial NOT NULL,
	template_id int8 NOT NULL DEFAULT 0,
	page int4 NOT NULL DEFAULT 0,
	"name" varchar NOT NULL DEFAULT ''::character varying,
	variable_type varchar NOT NULL DEFAULT ''::character varying,
	extra_info text NOT NULL DEFAULT ''::text,
	description varchar NOT NULL DEFAULT ''::character varying,
	default_value varchar NOT NULL DEFAULT ''::character varying,
	load_default int2 NOT NULL DEFAULT 0,
	load_ai int2 NOT NULL DEFAULT 0,
	CONSTRAINT template_variables_pk PRIMARY KEY (id)
);


-- public.templates definition

-- Drop table

-- DROP TABLE public.templates;

CREATE TABLE public.templates (
	id bigserial NOT NULL,
	"name" varchar NOT NULL,
	file_id int8 NULL,
	created_at int8 NOT NULL,
	created_by int8 NOT NULL,
	created_by_user varchar NULL,
	updated_at int8 NULL,
	updated_by int8 NULL,
	updated_by_user varchar NULL,
	deleted_at int8 NULL,
	CONSTRAINT templates_pk PRIMARY KEY (id)
);


-- public.upload_files definition

-- Drop table

-- DROP TABLE public.upload_files;

CREATE TABLE public.upload_files (
	id bigserial NOT NULL,
	"name" varchar NOT NULL,
	file_path varchar NOT NULL,
	created_at int8 NOT NULL,
	deleted_at int8 NULL,
	created_by int8 NOT NULL,
	CONSTRAINT upload_files_pk PRIMARY KEY (id)
);


-- public.users definition

-- Drop table

-- DROP TABLE public.users;

CREATE TABLE public.users (
	id bigserial NOT NULL,
	username varchar NOT NULL,
	"password" varchar NULL,
	created_at int8 NOT NULL,
	CONSTRAINT users_pk PRIMARY KEY (id)
);