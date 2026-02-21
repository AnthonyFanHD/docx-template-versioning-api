from docx_api.renderer import highlight_variable

# from docx_api.renderer import render_version_preview

# for p in preview_doc.paragraphs:
#     print(p.text)
#     match_res = re.findall(variable_pattern, p.text)
#     for match in match_res:
#         match = match.strip()
#         for r in p.runs:
#             font = r.font
#             font.highlight_color = WD_COLOR_INDEX.RED
#             font.bold = True

if __name__ == "__main__":
    # render_version_preview(1)
    highlight_variable(r'C:\Users\t\code\ccxi\docx_api\tests\tst.docx',
                       r'C:\Users\t\code\ccxi\docx_api\tests\tst2.docx')
