# 班级相册管理项目

基于 Flask + SQLite 的班级相册管理系统，支持注册登录、上传照片、管理员后台。

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

打开 http://127.0.0.1:5000

首次启动会自动创建 SQLite 数据库和默认管理员：
- 用户名：`admin`
- 密码：`admin123`

## 功能

- 用户注册 / 登录 / 退出
- 上传照片（png/jpg/jpeg/gif/webp/bmp，最大 16MB）
- 相册列表 / 详情
- 删除自己的照片
- 管理员后台：查看所有用户、提升/撤销管理员、删除用户、删除任意照片

## 部署到 PythonAnywhere 免费账号

详见 `DEPLOY.md`