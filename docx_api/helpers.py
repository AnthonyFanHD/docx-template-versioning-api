import os.path
import re
import shutil
import time

import docx
import pythoncom
import requests
from docx2pdf import convert
from nanoid import generate as generate_nanoid
from pdf2image import convert_from_path
from pypdf import PdfReader
from sqlalchemy import inspect
from docx_api.config import cfg


def storage_path(*args):
    storage_root = cfg.get('DEFAULT', 'storage_root')
    return os.path.join(storage_root, *args)


def doc2pdf(docx_file, pdf_file=None):
    if not pdf_file:
        basename = os.path.basename(docx_file)
        split_tup = os.path.splitext(basename)
        pdf_basename = f'{split_tup[0]}.pdf'
        dirname = os.path.dirname(docx_file)
        pdf_file = os.path.join(dirname, pdf_basename)
    pythoncom.CoInitialize()
    convert(docx_file, pdf_file)
    return pdf_file


def pdf2text(pdf_filepath, result_path=None):
    pdf_file_name = os.path.basename(pdf_filepath)
    reader = PdfReader(pdf_filepath)
    max_page = len(reader.pages)
    digits_count = len(str(max_page))
    text_results = []
    for idx, page in enumerate(reader.pages):
        page_str = str(idx + 1).zfill(digits_count)
        text = page.extract_text()
        text_results.append(text)
        if result_path:
            # save to file
            result_file_name = f'{pdf_file_name[:-4]}_{page_str}.txt'
            result_fullpath = os.path.join(result_path, result_file_name)
            with open(result_fullpath, 'w', encoding='utf-8') as f:
                f.write(text)

    return text_results


def pdf2images(pdf_filepath, result_path=None):
    pdf_file_name = os.path.basename(pdf_filepath)
    images = convert_from_path(pdf_filepath)
    max_page = len(images)
    digits_count = len(str(max_page))

    if not result_path:
        result_path = os.path.dirname(pdf_filepath)
    for i in range(len(images)):
        page_str = str(i + 1).zfill(digits_count)  # 00, 01, 02, ...
        result_file_name = f'{pdf_file_name[:-4]}_{page_str}.jpg'
        result_fullpath = os.path.join(result_path, result_file_name)
        images[i].save(result_fullpath, 'JPEG')


def _get_variables_in_text(text):
    variable_pattern = r'[{][{](.*?)[}][}]'
    match_res = re.findall(variable_pattern, text)
    results = []
    for match in match_res:
        match = match.strip()
        results.append(match.strip())
    return results


def copy_dir(source_path, target_path):
    os.makedirs(source_path, exist_ok=True)
    os.makedirs(target_path, exist_ok=True)
    for root, dirs, files in os.walk(source_path):
        for file in files:
            src_file = os.path.join(root, file)
            shutil.copy(src_file, target_path)


def _copy_inline_images_dir(template_id, version_id):
    source_path = storage_path('templates', str(template_id), 'inline_images')
    target_path = storage_path('versions', str(version_id), 'inline_images')
    copy_dir(source_path, target_path)


def _copy_inline_images_for_preview(version_id, temp_file_path):
    source_path = storage_path('versions', str(version_id), 'inline_images')
    target_path = storage_path('previews', str(temp_file_path), 'inline_images')
    copy_dir(source_path, target_path)


def preprocess_docx(docx_file, dist_dir, pdf_basename=None):
    # pdf
    if not pdf_basename:
        basename = os.path.basename(docx_file)
        split_tup = os.path.splitext(basename)
        pdf_basename = f'{split_tup[0]}.pdf'
    pdf_file = os.path.join(dist_dir, pdf_basename)
    doc2pdf(docx_file, pdf_file)
    # image
    os.makedirs(os.path.join(dist_dir, 'images'), exist_ok=True)
    pdf2images(pdf_file, os.path.join(dist_dir, 'images'))
    # text
    os.makedirs(os.path.join(dist_dir, 'text'), exist_ok=True)
    text_by_page = pdf2text(pdf_file, os.path.join(dist_dir, 'text'))
    variables = []
    all_variable_names = []
    for idx, text in enumerate(text_by_page):
        variable_names = set(_get_variables_in_text(text))
        for variable_name in variable_names:
            if variable_name not in all_variable_names:
                all_variable_names.append(variable_name)
                variables.append((idx + 1, variable_name))
    return variables


def get_docx_variables(docx_file):
    pdf_file = doc2pdf(docx_file)
    text_by_page = pdf2text(pdf_file)
    variables = []
    all_variable_names = []
    for idx, text in enumerate(text_by_page):
        variable_names = set(_get_variables_in_text(text))
        for variable_name in variable_names:
            variable_name = str(variable_name).upper().replace(' ', '')
            if variable_name not in all_variable_names:
                all_variable_names.append(variable_name)
                variables.append({'page': idx + 1, 'name': variable_name})
    return variables


def serialize(m):
    return {c: getattr(m, c) for c in inspect(m).attrs.keys()}


def serialize_list(l):
    return [serialize(m) for m in l]


def current_ts():
    return int(time.time())


def generate_unique_id():
    return generate_nanoid()


def get_docx_identifier(docx_file):
    doc = docx.Document(docx_file)
    core_properties = doc.core_properties
    return core_properties.identifier


def download_file(url, local_path):
    with requests.get(url, stream=True) as r:
        r.raise_for_status()
        with open(local_path, 'wb') as f:
            shutil.copyfileobj(r.raw, f)
    return True


if __name__ == '__main__':
    # print(docx2pdf(r'C:\Users\t\code\ccxi\docxtemplater\storage\templates\1\1.docx',
    #                r'C:\Users\t\code\ccxi\docxtemplater\storage\templates\1\1.pdf'))
    # pdf2text(r'C:\Users\t\code\ccxi\docxtemplater\storage\templates\1\1.pdf')
    _get_variables_in_text('{{ a }} {{ b }}')
    exit()
