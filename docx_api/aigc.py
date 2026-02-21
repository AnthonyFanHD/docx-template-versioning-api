import os.path
import re
from datetime import datetime

import openpyxl
from langchain.prompts import PromptTemplate
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from loguru import logger

from docx_api.chat_model import chat_model
from docx_api.helpers import storage_path


def _read_file(prompt_file):
    with open(prompt_file, mode='r', encoding='utf-8') as f:
        f_content = f.read()
    return f_content


def _contain_other_chars(source_string: str, check_chr='-'):
    return any(check_chr != char for char in source_string)


def _markdown_to_data(md_txt: str):
    results = []
    lines = md_txt.split('\n')
    for line in lines:
        line = line.strip()
        if line.startswith('|') and line.endswith('|'):
            line = line.strip('|')
            parts = line.split('|')
            parts = [item.strip() for item in parts]
            for part in parts:
                if _contain_other_chars(part):
                    results.append(parts)
                    break
    return results


def _data_to_markdown(data_rows):
    column_count = None
    for idx, row in enumerate(data_rows):
        if idx == 0:
            column_count = len(row)
        else:
            if len(row) != column_count:
                raise Exception('Wrong columns count.')
    # build Markdown table
    markdown_lines = []
    for idx, row in enumerate(data_rows):
        row_line = '| ' + ' | '.join(row) + ' |'
        markdown_lines.append(row_line)

        if idx == 0:  # header row
            header_separate_line = '| ' + ' | '.join(['---'] * len(row)) + ' |'
            markdown_lines.append(header_separate_line)
    line_ending = '\n'
    markdown_lines = [f'{line}{line_ending}' for line in markdown_lines]
    return ''.join(markdown_lines)


def _prompt_from_template(template_string, params):
    template = PromptTemplate.from_template(
        template_string
    )
    return template.format(**params)


def _cal_tread(data_row, start_pos=1):
    ups = []  # 上升数
    downs = []  # 下降数
    equals = []  # 等于数
    # all_changes = []
    # turns_count = 0  # 记录上升变下降或下降变上升次数
    prev_value = None
    for i in range(start_pos, len(data_row)):
        try:
            cur_value = float(data_row[i])
        except:
            logger.debug(f'not number: {data_row[i]}')
            prev_value = None
            continue
        if prev_value is None:
            prev_value = cur_value
            continue
        if cur_value > prev_value:
            ups.append(i)
        elif cur_value < prev_value:
            downs.append(i)
        else:
            equals.append(i)
        prev_value = cur_value
    if len(ups) and len(downs):  # 有升有降
        return 0
    elif len(ups):
        return 1
    elif len(downs):
        return -1
    else:
        return 2


def _get_tread_strings(table_data):
    result_strings = []
    for idx, row in enumerate(table_data):
        if idx == 0:
            continue
        tread = _cal_tread(row)
        if tread == 1:
            result_strings.append(f'{row[0]}呈上升趋势')
        elif tread == -1:
            result_strings.append(f'{row[0]}呈下降趋势')
        elif tread == 0:
            result_strings.append(f'{row[0]}有波动')
    return '\n'.join([f'- {s}' for s in result_strings])


def _message_to_dict(message):
    return {
        'message_type': message.type,
        'message_content': message.content
    }


def _save_chat(messages):
    pass


def _split_sentences(content):
    pattern = r'(。|\n|;|!|！|:)'
    results = []
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
        sentences = re.split(pattern, line)
        sentences = [s for s in sentences if s]
        temp_results = []
        for sentence in sentences:
            if len(sentence) > 1:
                temp_results.append(sentence)
            else:
                if re.match(pattern, sentence) and len(temp_results):
                    temp_results[-1] += sentence
        results.extend(temp_results)
    return results


def gen_content(v_name, params):
    logger.info('generating')
    prompt_t = storage_path('prompts', f'{v_name}.md')
    t_content = _read_file(prompt_t)
    prompt_content = _prompt_from_template(t_content, params)
    logger.info(prompt_content)
    messages = [
        SystemMessage(content='你是一位信用评级分析师'),
        HumanMessage(content=prompt_content)
    ]
    ai_response = chat_model(messages)
    logger.debug(ai_response)
    messages.append(ai_response)
    return messages


# 修正
def correct_content(role, report_data, analysis_data):
    template_file = os.path.join(os.path.dirname(__file__), 'correct.md')
    t_content = _read_file(template_file)

    params = {
        'role': role,
        'report_data': report_data,
        'analysis_data': analysis_data,
    }
    prompt_content = _prompt_from_template(t_content, params)

    logger.info('correcting')
    logger.info(prompt_content)
    messages = [
        SystemMessage(content=f'你是一位{role}'),
        HumanMessage(content=prompt_content)
    ]
    ai_response = chat_model(messages)
    logger.debug(ai_response)
    messages.append(ai_response)
    return messages


def aigc(v_name, params):
    t = datetime.now()
    t_str = t.strftime('%Y-%m-%d_%H%M%S')

    logger.add(f"logs/main-{t_str}.log")

    # tread_string = _get_tread_strings(v_data['report_data'])
    messages = gen_content(v_name, params)
    origin_content = messages[-1].content
    results = _split_sentences(origin_content)

    return _message_to_dict(messages[-1]), results


def aigc_check(origin_content, report_data):
    corrected_messages = correct_content('数学家', report_data, origin_content)
    corrected_content = corrected_messages[-1].content
    logger.info(corrected_content)
    lines = corrected_content.split('\n')
    results = []

    for line in lines:
        line = line.strip(' -')
        if not line:
            continue
        parts = re.split(r'[。|\s]-[\s]', line)
        parts = [item.strip('').strip('[]').strip('') for item in parts]

        result = parts[-1] if parts[-1] else parts[0]
        results.append(result)
    return _message_to_dict(corrected_messages[-1]), results
