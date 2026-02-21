import os

cmd_exe = r'C:\Users\t\.venv\docx_api\Scripts\sqlacodegen.exe'
connection = r'postgresql+psycopg2://docx:docx@192.168.50.102:5432/docx_stg_new'
target = r'C:\Users\t\code\ccxi\docx_api\docx_api\models.py'

os.system(f'{cmd_exe} {connection} > {target}')
