import random
import re
import time
import concurrent.futures

from docxtpl import DocxTemplate
from lxml import etree

from docx_api.database import db_session
from docx_api.helpers import storage_path
from docx_api.models import FileVersionVariable
from docx_api.render_functions import render_other, render_other_process

from multiprocessing import Queue, Process


def highlight_variable(doc_file, result_file, preview_doc=None):
    if not preview_doc:
        preview_doc = DocxTemplate(doc_file)
    variable_pattern = r'[{][{](.*?)[}][}]'

    # docxtpl\template.py
    jinja_env = None
    autoescape: bool = False
    context = {}
    preview_doc.render_init()

    # Body
    xml = preview_doc.get_xml()
    xml = preview_doc.patch_xml(xml)

    xml_src = xml

    # fix tables if needed
    tree = preview_doc.fix_tables(xml_src)

    # fix docPr ID's
    preview_doc.fix_docpr_ids(tree)

    for element in tree.iter():
        if element.text and re.findall(variable_pattern, element.text):
            print("%s - %s" % (element.tag, element.text))
            p = element.getparent()
            for child in p.iter():
                if 'rPr' in child.tag:
                    for run_prop in child.iter():
                        if 'highlight' in run_prop.tag:
                            print('has highlight')
                            # TODO
                    else:
                        highlight_prop = etree.SubElement(
                            child,
                            '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}highlight'
                        )
                        highlight_prop.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val',
                                           'yellow')
                        child.append(highlight_prop)
    # Replace body xml tree
    preview_doc.map_tree(tree)

    # Headers
    headers = preview_doc.build_headers_footers_xml(context, preview_doc.HEADER_URI,
                                                    jinja_env)
    for relKey, xml in headers:
        preview_doc.map_headers_footers_xml(relKey, xml)

    # Footers
    footers = preview_doc.build_headers_footers_xml(context, preview_doc.FOOTER_URI,
                                                    jinja_env)
    for relKey, xml in footers:
        preview_doc.map_headers_footers_xml(relKey, xml)

    preview_doc.render_properties(context, None)

    # set rendered flag
    preview_doc.is_rendered = True
    preview_doc.save(result_file)


def render_preview(version_id, temp_file_path, variables_data_dict):
    # docxtpl
    source_file_fullpath = storage_path('previews', str(temp_file_path), f'{temp_file_path}.docx')
    preview_file_name = f'{temp_file_path}_preview.docx'
    preview_file_fullpath = storage_path('previews', str(temp_file_path), preview_file_name)

    doc = DocxTemplate(source_file_fullpath)
    variables = db_session.query(FileVersionVariable) \
        .filter(FileVersionVariable.file_version_id == version_id).all()
    render_data = {}
    other_data = {}
    empty_variables = []
    for v in variables:
        if v.name in variables_data_dict:
            v.value = variables_data_dict[v.name]
        if not v.value:
            empty_variables.append(v)
            render_data[v.name] = f'{{{{ {v.name} }}}}'
            continue
        if v.variable_type in ['input', 'textarea', 'select']:
            render_data[v.name] = v.value
        elif v.variable_type == 'file':
            other_data[v.name] = v.value
        else:
            other_data[v.name] = v.value
    doc.render_init()
    # other
    for variable_name, variable_value in other_data.items():
        if variable_value:
            render_other(version_id, variable_name, doc, other_data, render_data)
    # docxtpl
    doc.render(render_data)
    # doc.save(preview_file_fullpath)

    # highlight empty variables TODO: debug
    highlight_variable(preview_file_fullpath, preview_file_fullpath, doc)
    return '/'.join(['storage', 'previews', temp_file_path, preview_file_name])


def render_version(version_id, task_hash, variables, template_file, dist_file):
    doc = DocxTemplate(template_file)
    render_data = {}
    other_data = {}
    for v in variables:
        if v['variable_type'] in ['input', 'textarea', 'select']:
            render_data[v['name']] = v['value']
        else:
            other_data[v['name']] = v['value']
    doc.render_init()
    # other
    ts = time.time()
    for variable_name, variable_value in other_data.items():
        if variable_value:
            ts0 = time.time()
            render_other(version_id, variable_name, doc, other_data, render_data)
            print(f"{variable_name}: {time.time() - ts0}")
    print(f'Render other: {time.time() - ts}')
    # docxtpl
    ts1 = time.time()
    doc.render(render_data)
    print(f'Render all: {time.time() - ts1}')
    core_properties = doc.docx.core_properties
    core_properties.identifier = task_hash
    ts = time.time()
    doc.save(dist_file)
    print(f"Save file: {time.time() - ts}")


def render_version_helper(version_id, task_hash, variables, template_file, dist_file):
    doc = DocxTemplate(template_file)
    render_data = {}
    other_data = {}
    for v in variables:
        if v['variable_type'] in ['input', 'textarea', 'select']:
            render_data[v['name']] = v['value']
        else:
            other_data[v['name']] = v['value']
    doc.render_init()

    # 创建一个队列来传递消息
    queue = Queue()

    # other
    ts = time.time()
    # 设置最大进程数为 4，可以根据实际情况调整
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
        # 在进程池中并发执行同步函数
        executor.map(lambda item: render_other_process(version_id, item[0], doc, other_data, render_data),
                     ((variable_name, variable_value) for variable_name, variable_value in other_data.items() if
                      variable_value))

    print(f'Render other: {time.time() - ts}')

    # docxtpl
    ts = time.time()
    doc.render(render_data)
    print(f'Render all: {time.time() - ts}')

    core_properties = doc.docx.core_properties
    core_properties.identifier = task_hash

    ts = time.time()
    doc.save(dist_file)
    print(f"Save file: {time.time() - ts}")


def render_version_helper2(version_id, task_hash, variables, template_file, dist_file):
    doc = DocxTemplate(template_file)
    render_data = {}
    other_data = {}
    for v in variables:
        if v['variable_type'] in ['input', 'textarea', 'select']:
            render_data[v['name']] = v['value']
        else:
            other_data[v['name']] = v['value']
    doc.render_init()

    # other
    ts = time.time()
    # 使用ThreadPoolExecutor并发执行同步任务
    items = list(other_data.items())
    random.shuffle(items)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        # 在线程池中并发执行同步函数
        executor.map(lambda item: render_other(version_id, item[0], doc, other_data, render_data),
                     ((variable_name, variable_value) for variable_name, variable_value in items if
                      variable_value))

    print(f'Render other: {time.time() - ts}')

    # docxtpl
    ts = time.time()
    doc.render(render_data)
    print(f'Render all: {time.time() - ts}')

    core_properties = doc.docx.core_properties
    core_properties.identifier = task_hash

    ts = time.time()
    doc.save(dist_file)
    print(f"Save file: {time.time() - ts}")
