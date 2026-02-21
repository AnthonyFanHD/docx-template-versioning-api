import importlib


def load_data(version_id, variable_name):
    try:
        variable_name = variable_name.lower()
        m = importlib.import_module(f'.{variable_name}', 'docx_api.data_functions')
        f = getattr(m, variable_name)
        return f(version_id)
    except ModuleNotFoundError:
        # TODO:
        return ''
