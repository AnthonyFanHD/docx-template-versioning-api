from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_COLOR_INDEX

doc = Document('tst.docx')
styles = doc.styles
style = styles.add_style('docxnotfilled', WD_STYLE_TYPE.PARAGRAPH)
f = style.font
f.highlight_color = WD_COLOR_INDEX.RED

paragraph = doc.add_paragraph()
paragraph.add_run('second')
paragraph.style = style

doc.save('tst2.docx')
