"""
WSGI 入口文件 - PythonAnywhere 用
在 PythonAnywhere 的 Web 选项卡中：
  Source code: /home/<your-username>/class_album
  WSGI configuration file: 填写 /home/<your-username>/class_album/wsgi.py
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