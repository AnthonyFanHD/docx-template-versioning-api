# Windows 下使用Apache 2.4 运行 Flask

##  1. 下载 Apache 2.4

1. 前往 <https://www.apachelounge.com/download/> 下载 zip 压缩包。
2. 解压，将 Apache24 放到 C 盘根目录
3. 进入 `C:\Apache24\bin` 目录，打开终端，运行 `httpd.exe`，测试 Apache 默认配置运行情况：
  
    ```
    PS C:\Apache24\bin> .\httpd.exe
    AH00558: httpd.exe: Could not reliably determine the server's fully qualified domain name, using 2.0.0.1. Set the 'ServerName' directive globally to suppress this message
    ```
4. 浏览器访问 `http://localhost`，显示 `it works!` 表示 httpd 运行正常。

## 2. 安装 mod_wsgi，准备 wsgi 脚本

```shell
pip install mod_wsgi
mod_wsgi-express module-config
```
因为是 virtualenv 环境，输出内容类似下面：
```shell
LoadFile "C:/Python311/python311.dll"
LoadModule wsgi_module "C:/code/ccxi/docx_api/venv/Lib/site-packages/mod_wsgi/server/mod_wsgi.cp311-win_amd64.pyd"
WSGIPythonHome "C:/code/ccxi/docx_api/venv"
```

将上面的三行写入 `C:\Apache24\conf\httpd.conf`，建议放在 `LoadModule` 段下方。

在python 项目下新建wsgi 文件，如 `index/docx_api.wsgi`，内容参考如下：
```python
import sys

APP_HOME = "C:\\code\\ccxi\\docx_api"

sys.path.insert(0, APP_HOME)

from app import app as application
```

不建议 wsgi 文件与 flask app 放同一目录：<https://modwsgi.readthedocs.io/en/develop/user-guides/quick-configuration-guide.html#mounting-the-wsgi-application>

## 3. 添加 Apache VirtualHost

取消 `httpd.conf` 内 `#Include conf/extra/httpd-vhosts.conf` 行的 `#` 号，内容修改参考：
```apacheconf
<VirtualHost *:5001>
    WSGIScriptAlias / "C:/code/ccxi/docx_api/index/docx_api.wsgi"
    ErrorLog "C:/code/ccxi/docx_api/logs/error.log"
    CustomLog "C:/code/ccxi/docx_api/logs/access.log" common
    <Directory "C:/code/ccxi/docx_api">
        Require all granted
    </Directory>
</VirtualHost>
```

此处使用的 5001 端口，需要在 `httpd.conf` 里添加或修改端口：

```apacheconf
Listen 80
# 新加端口
Listen 5001
```

再次运行 `httpd.exe`，此时可通过 `http://localhost:5001` 访问 Flask 项目。

## 4. Windows 服务方式运行 Apache

```shell
# https://httpd.apache.org/docs/2.4/platform/windows.html#winsvc
httpd.exe -k install
```

双击 `ApacheMonitor.exe`，可以在系统托盘图标处查看服务状态。

## 5. 疑难问题解决

- Flask 找不到 `Authorization` http request header。

    在 apache 配置（httpd.conf 或 vhost 配置）里添加：
    
    ```apacheconf
    WSGIPassAuthorization On
    ```

## 参考资料

- <https://dev.to/willmvs/flask-deployment-on-windows-139b>
- <https://thilinamad.medium.com/flask-app-deployment-in-windows-apache-server-mod-wsgi-82e1cfeeb2ed>