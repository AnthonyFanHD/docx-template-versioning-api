import importlib
import os
import traceback

from docx.shared import Pt, RGBColor
from docxtpl import DocxTemplate
from docx_api.config import cfg

from loguru import logger


def render_other_process(version_id, variable_name, doc, other_data, render_data, queue):
    try:
        logger.info(f"Render {variable_name}")
        if variable_name.startswith('IMAGE_'):
            proj_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            storage_dir = os.path.join(proj_root, 'storage')
            inline_image_dir = os.path.join(proj_root, 'storage', 'versions', str(version_id), 'inline_images')
            for f in os.listdir(inline_image_dir):
                split_tup = os.path.splitext(f)
                if split_tup[0] == variable_name:
                    src_img = os.path.join(inline_image_dir, f)
                    dst_img = os.path.join(storage_dir, other_data[variable_name])
                    doc.replace_media(src_img, dst_img)
                    break
        else:
            variable_name = variable_name.lower()
            try:
                m = importlib.import_module(f'.{variable_name}', 'docx_api.render_functions')
            except Exception as e:
                raise RuntimeError(f"Error importing module {variable_name}: {str(e)}")

            f = getattr(m, variable_name)
            f(version_id, doc, other_data, render_data)
        queue.put(f"Render {variable_name} completed")
        logger.info("HERE")
    except Exception as ex:
        # 捕获异常并将异常信息写入队列
        error_message = f"Error rendering {variable_name}: {str(ex)}\n{traceback.format_exc()}"
        queue.put(error_message)
        logger.error(error_message)


def render_other(version_id, variable_name: str, doc, other_data, render_data):
    print(f"Render {variable_name}")
    print(id(doc))
    if variable_name.startswith('IMAGE_'):
        storage_root = cfg.get('DEFAULT', 'storage_root')
        inline_image_dir = os.path.join(storage_root, 'versions', str(version_id), 'inline_images')
        for f in os.listdir(inline_image_dir):
            split_tup = os.path.splitext(f)
            if split_tup[0] == variable_name:
                src_img = os.path.join(inline_image_dir, f)
                dst_img = os.path.join(storage_root, other_data[variable_name])
                doc.replace_media(src_img, dst_img)
                break
    else:
        variable_name = variable_name.lower()

        try:
            m = importlib.import_module(f'.{variable_name}', 'docx_api.render_functions')
        except:
            return doc
        f = getattr(m, variable_name)
        f(version_id, doc, other_data, render_data)
        # if variable_name == 'table_c':
        #     print("HERE")
        #     m = importlib.import_module(f'.{variable_name}', 'docx_api.render_functions')
        #     f = getattr(m, 'table_c2')
        #     f(version_id, doc, other_data, render_data)
        # return f(version_id, doc, other_data, render_data)


def get_table_index(doc: DocxTemplate, tag_name):
    """通过 tag_name 找到所在的表格，渲染数据"""
    table_index = 0
    for table in doc.tables:
        table_index = table_index + 1
        for row in table.rows:
            for cell in row.cells:
                if cell.text == tag_name:
                    return table_index - 1
    return None


def adapt_table_size(table, row, column):
    """根据 row 和 column 调整表格的行列数"""
    if len(table.rows) < row:
        for i in range(row - len(table.rows)):
            table.add_row()
    if len(table.rows) > row:
        for i in range(len(table.rows) - row):
            row = table.rows[-1]
            row._element.getparent().remove(row._element)
    if len(table.columns) < column:
        for i in range(column - len(table.columns)):
            table.add_column(20)
    if len(table.columns) > column:
        for i in range(len(table.columns) - column):
            cell = table.rows[0].cells[-1]
            cell._element.getparent().remove(cell._element)
    return table


def set_runs_text(runs, run0_text):
    runs[0].text = run0_text
    for i in range(1, len(runs)):
        runs[i].text = ''


def set_run_style_table(run):
    # 设置字体宋体，颜色黑色，大小 8 磅
    run.font.name = '宋体'
    run.font.size = Pt(8)
    # run.font.color.rgb = RGBColor(0, 0, 0)
