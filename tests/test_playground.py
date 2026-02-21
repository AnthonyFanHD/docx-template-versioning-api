# -*- coding: utf-8 -*-

from docxtpl import DocxTemplate


tpl = DocxTemplate('templates/merge_docx_master_tpl.docx')
sd = tpl.new_subdoc('templates/merge_docx_subdoc.docx')

context = {
    'mysubdoc': sd,
}

tpl.render(context)
tpl.save('merge_docx.docx')
