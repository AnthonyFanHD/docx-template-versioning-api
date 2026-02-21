# docx-template-versioning-api

## One-line Value | 一句话价值
Provide a versioned backend API for template-based DOCX generation, review, and delivery.
提供模板化 DOCX 生成、版本管理、审核与交付的一体化后端 API。

## Before / After
Before:
- Document drafting and version updates were manual and error-prone.
- Template variables, approval status, and export flow were disconnected.

After:
- Unified APIs manage projects, templates, versions, and downloads.
- Version lifecycle (autosave, verify, finalize) is standardized and traceable.

## How It Works | 细节
1. `app.py` registers REST endpoints for login, templates, projects, uploads, and version operations.
2. `docx_api/` modules handle auth, data access, file processing, and status transitions.
3. Optional worker stack processes async tasks for AI/document operations.
4. Final outputs are served through versioned download endpoints.

## Tech Stack
- Python, Flask, Waitress
- SQLAlchemy
- Celery/Redis (optional async tasks)
- DOCX/PDF processing utilities

## Quick Start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config.ini.example config.ini
# optional: cp config-worker.ini.example config-worker.ini
python app.py
```

## Scope & Limitations
- Showcase-focused snapshot; internal deployment settings are not included.
- You must provide your own database/redis/storage configuration.

## Portfolio Note
Prepared for portfolio reference. Sensitive runtime values are removed.
Non-commercial use only under CC BY-NC 4.0.

## License
CC BY-NC 4.0: https://creativecommons.org/licenses/by-nc/4.0/
