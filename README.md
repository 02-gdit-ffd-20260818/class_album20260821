---
title: 班级相册
emoji: 📷
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# 班级相册管理项目

基于 Flask + SQLite 的班级相册管理系统，支持注册登录、上传照片、管理员后台。

## 功能

- 用户注册 / 登录 / 退出
- 上传照片（png/jpg/jpeg/gif/webp/bmp，最大 16MB）
- 相册列表 / 详情
- 删除自己的照片
- 管理员后台：用户管理、删除任意照片

## 默认管理员

- 用户名：`admin`
- 密码：`admin123`

**部署完成后请立即修改默认密码！**

## 部署说明

本项目部署在 Hugging Face Spaces 上，使用 Docker 容器运行。

数据（SQLite 数据库 + 上传的照片）保存在 Hugging Face 的持久化卷 `/data`，重启不丢失。

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

打开 http://127.0.0.1:5000