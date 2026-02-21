import time
from datetime import datetime

import re
import requests
from langchain.prompts import PromptTemplate
from loguru import logger

from docx_api.helpers import storage_path


class LLMChat:
    def __init__(self):
        self.chat_id = None

    def send(self, message, system_message=None):
        api_url = 'http://127.0.0.1:5005/chat'
        params = {
            'message': message
        }
        if self.chat_id:
            params['chat_id'] = self.chat_id
        if not self.chat_id and system_message:
            params['system_message'] = system_message
        resp = requests.post(api_url, json=params)
        if resp.ok:
            data = resp.json()['data']
            # update messages
            self.chat_id = data['chat_id']
            return data
        else:
            raise Exception(resp.text)


def _read_prompt(prompt_file):
    lines = []
    with open(prompt_file, mode='r', encoding='utf-8') as f:
        for i, l in enumerate(f):
            lines.append(l)
    return '\n'.join(lines)


def _split_result_sentences(response_content, expected_length=None):
    sentences = response_content.split('\n')
    sentence_results = []
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        parts = re.split(r'[。|\s]-[\s]', s)
        if expected_length and len(parts) != expected_length:
            continue
        sentence_results.append(parts)
    return sentence_results


class LLMProcess:
    @staticmethod
    def prompt_from_template(template_string, params):
        template = PromptTemplate.from_template(
            template_string
        )
        return template.format(**params)

    @staticmethod
    def markdown_table(data_rows):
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

    def __init__(self, variable_name):
        self.variable_name = variable_name
        self.chat = LLMChat()

    # 0 - 构建初始 prompt
    def build_prompt(self, params):
        template_string = _read_prompt(storage_path('prompts', f'{self.variable_name}.md'))
        return LLMProcess.prompt_from_template(template_string, params)

    # 1 - 生成
    def gen_content(self, params):
        logger.info('generating')
        prompt_content = self.build_prompt(params)
        logger.debug(prompt_content)
        ai_response = self.chat.send(message=prompt_content, system_message='你是一位信用评级分析师')
        logger.debug(ai_response)
        return ai_response

    # 2 - 查错
    def audit_content(self):
        logger.info('auditing')
        audit_prompt = '请仔细对照上面的表格，逐句检查上述描述的准确性，严格按照以下格式给出检查结果：[句子] - [准确性（正确/错误/不确定）] - [原因]'
        ai_response = self.chat.send(audit_prompt)
        audit_results = _split_result_sentences(ai_response['message_content'])
        return audit_results

    # 3 - 纠错
    def fix_content(self):
        logger.info('fixing')
        fix_prompt = '请修正上述错误的句子，按如下格式给出修正结果：[旧句子] - [修正后的句子]。'
        ai_response = self.chat.send(fix_prompt)
        fix_results = _split_result_sentences(ai_response['message_content'])
        return fix_results

    # 4 - 打分
    def score_content(self):
        logger.info('scoring')
        score_prompt = '请为每一句打分，满分100分，严格按照如下格式给出打分结果：[句子] - [分数]。'
        ai_response = self.chat.send(score_prompt)
        score_mdl_results = _split_result_sentences(ai_response['message_content'])

        score_results = []
        for s, score_txt in score_mdl_results:
            numbers = re.findall(r'\d+', score_txt)
            score = numbers[0] if numbers else None
            score_results.append((s, score))

        return score_results

    def run(self, params):
        s_time = time.time()
        t = datetime.now()
        t_str = t.strftime('%Y-%m-%d_%H%M%S')
        logger.add(storage_path(f"logs/main-{t_str}.log"))

        ai_response = self.gen_content(params)

        origin_content = ai_response['message_content']
        audit_results = self.audit_content()
        has_error = False
        for s, j, r in audit_results:
            if '错误' in j:
                has_error = True
                break
        if has_error:
            fix_results = self.fix_content()
        score_results = self.score_content()
        e_time = time.time()
        taken_time = e_time - s_time
        logger.debug(f'total time: {taken_time}')
        return ai_response, score_results


if __name__ == '__main__':
    llm_process = LLMProcess('ASSETS_QUALITY_DETAIL')
    d = llm_process.run({})
