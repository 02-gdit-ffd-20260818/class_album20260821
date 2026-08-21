"""
WSGI 入口文件 - 同时支持 Render 和 PythonAnywhere
- Render 用 gunicorn 加载 app:app
- PythonAnywhere 在 WSGI 配置文件中调用 application
"""
import sys
import os

# 把项目根目录加入路径
path = os.path.dirname(os.path.abspath(__file__))
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application  # noqa: E402

if __name__ == '__main__':
    application.run()