# PythonAnywhere 免费账号部署指南

免费账号限制：
- 一个 Web 应用，监听 `<用户名>.pythonanywhere.com`
- 必须使用 Python 3.10，**不支持自定义域名/HTTPS**
- 磁盘 512MB，**文件系统是只读的（除 `/home/<用户名>/` 下的目录外）**
- 每天 100 秒 CPU 时间
- 必须使用 PythonAnywhere 自带的 MySQL 或自己的 SQLite（推荐 SQLite）

---

## 1. 注册并登录

打开 https://www.pythonanywhere.com/，注册一个免费 Beginner 账号并登录。

> 用户名一旦设定不能改，子域名就是 `<用户名>.pythonanywhere.com`。

## 2. 上传项目代码

免费账号没有 SSH，只能通过 Web 文件管理器或 Git 推送。

### 方案 A：使用 Git（推荐）

1. 把本项目推到 GitHub / GitLab 私有仓库
2. 进入 PythonAnywhere 的 **Consoles** → 打开一个 **Bash** 控制台
3. 执行：

```bash
cd ~
git clone https://github.com/<你的账号>/class_album.git
cd class_album
```

### 方案 B：使用 Web 文件管理器

1. 进入 **Files** 页面
2. 进入 `/home/<你的用户名>/`
3. 新建文件夹 `class_album`
4. 在该文件夹下手动创建 `app.py`、`wsgi.py`、`requirements.txt`，把本项目对应内容粘贴进去
5. 在 `class_album/` 下新建子目录 `static/uploads/` 和 `instance/`（如果不存在，代码会自动创建）

## 3. 创建虚拟环境并安装依赖

仍在 Bash 控制台：

```bash
cd ~/class_album
mkvirtualenv --python=python3.10 myenv
workon myenv
pip install -r requirements.txt
```

> 注意：PythonAnywhere 免费账号目前支持 Python 3.10，不能用 3.11+。

## 4. 配置 Web 应用

1. 进入 **Web** 页面 → **Add a new web app**
2. 选择 **Manual configuration** → **Python 3.10**
3. 在新页面中设置：

   - **Source code**：`/home/<你的用户名>/class_album`
   - **Working directory**：`/home/<你的用户名>/class_album`
   - **Virtualenv**：`/home/<你的用户名>/.virtualenvs/myenv`
   - **WSGI configuration file**：点击编辑，输入：

```python
import sys
import os

path = os.path.expanduser('~/class_album')
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application
```

4. **Static files** 部分添加一条映射：
   - URL：`/uploads/`
   - Directory：`/home/<你的用户名>/class_album/static/uploads/`
   
   > 这一步很重要：免费账号下 Flask `send_from_directory` 也可以工作，但加静态映射更高效、避免超时。

5. 页面顶部点击绿色的 **Reload** 按钮。

## 5. 数据库初始化

数据库会在第一次访问时自动创建（首次访问根路径或刷新一次页面）。

默认管理员账号：
- 用户名：`admin`
- 密码：`admin123`

**部署完成后请立即登录并修改密码**（当前版本可在代码中改 password_hash 重置，或后续加入改密功能）。

## 6. 访问

浏览器打开：`https://<你的用户名>.pythonanywhere.com/`

---

## 常见问题

**Q: 提示 "Something went wrong :("**
- 到 **Web** 页面查看 **Error log** 和 **Server log** 找具体错误。

**Q: 修改了代码没生效**
- 回到 **Web** 页面点 **Reload**。

**Q: 上传 16MB 文件失败**
- 免费账号对单次请求有限制，可在 `app.py` 中把 `MAX_CONTENT_LENGTH` 调小到 5MB。

**Q: 数据库在哪里**
- 在 `~/class_album/instance/album.db`。要备份就下载这个文件。

**Q: 想换管理员密码 / 管理用户**

项目自带 [manage.py](file:///c:/Users/HUAWEI/Desktop/test/manage.py) 管理工具，在 Bash 控制台：

```bash
cd ~/class_album
workon myenv

python manage.py list                  # 列出所有用户
python manage.py create-admin 账号 密码  # 创建新的管理员
python manage.py reset-pwd 账号 新密码    # 重置密码
python manage.py promote 账号            # 提升为管理员
python manage.py demote 账号             # 撤销管理员
python manage.py delete 账号             # 删除用户（连同其照片）
python manage.py init-db                # 初始化数据库
```

也可以直接用一行命令（老办法）：
```bash
cd ~/class_album
workon myenv
python -c "from app import app, db, User; \
    u = User.query.filter_by(username='admin').first(); \
    u.set_password('你的新密码'); \
    db.session.commit(); \
    print('ok')"
```