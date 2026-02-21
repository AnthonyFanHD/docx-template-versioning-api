import configparser
import os.path

cfg = configparser.ConfigParser()
if os.path.exists('config.ini'):
    cfg.read('config.ini', encoding='utf-8')
else:
    config_dir = os.path.dirname(os.path.dirname(__file__))
    cfg.read(os.path.join(config_dir, 'config.ini'), encoding='utf-8')
