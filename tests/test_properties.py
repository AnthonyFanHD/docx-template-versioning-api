import docx


def test_properties():
    doc = docx.Document('tst.docx')
    core_properties = doc.core_properties
    core_properties.identifier = 'aaa'
    doc.save('props.docx')
    props_docx = docx.Document(r'props.docx')
    new_core_properties = props_docx.core_properties
    print(new_core_properties.identifier)


if __name__ == '__main__':
    test_properties()
