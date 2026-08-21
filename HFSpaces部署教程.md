# 班级相册部署到 Hugging Face Spaces · 完整小白教程

> 把班级相册部署到 Hugging Face Spaces。
> 
> **优势**：完全免费、不绑卡、国内访问比 PythonAnywhere 快很多。

---

## 🎯 为什么选 Hugging Face Spaces

| 项目 | PythonAnywhere | HF Spaces |
|---|---|---|
| **国内访问速度** | ❌ 慢（GFW 干扰） | ✅ **较快**（HF 有 CDN） |
| 价格 | 免费 | 免费 |
| 是否绑卡 | ❌ 不绑卡 | ❌ **不绑卡** |
| 数据库 | SQLite | SQLite（持久化卷） |
| HTTPS | ✅ | ✅ |
| 域名 | `<用户名>.pythonanywhere.com` | `<用户名>-<space名>.hf.space` |
| 休眠机制 | ❌ 不休眠 | ⚠️ 48 小时无访问休眠（容易唤醒） |

> HF Spaces 限制：
> - **CPU 基础版**：免费，16GB 内存，50GB 磁盘
> - **48 小时无访问会休眠**，下次访问要等 30 秒唤醒
> - 有"持久化卷"功能（数据库和照片都不会丢）

---

## 📋 准备清单

- [ ] 已经有 Hugging Face 账号（您说有）
- [ ] 代码已推到 GitHub `class_album20260821`
- [ ] 5 分钟空闲时间

---

## 整体流程（4 大步）

```
登录 HF → 创建 Space → 配持久化卷 → 等待部署 → 访问网站
```

---

# 第 1 步：登录 Hugging Face

1. 打开 https://huggingface.co/ 并登录
2. 右上角应该是您的用户名

---

# 第 2 步：创建 Space

1. 打开 https://huggingface.co/new-space
2. 填写：

   | 字段 | 值 |
   |---|---|
   | **Space name** | `class-album`（这个名字会成为 `您的用户名-class-album.hf.space`） |
   | **License** | MIT |
   | **Space SDK** | **Docker**（**关键**，不要选 Gradio/Streamlit） |
   | **Space hardware** | **CPU basic - free** |
   | **Visibility** | Public（公开）或 Private（私有，看您需要） |

3. 点 **Create Space**

---

# 第 3 步：上传代码

## 方法 A：用 GitHub 同步（推荐）⚠️

⚠️ **HF Spaces 不直接连 GitHub**，需要用 Git 推送到 HF 自己的 Git 仓库。

### 在本地添加 HF 作为远程仓库

打开 PowerShell，进入项目目录：

```powershell
cd C:\Users\HUAWEI\Desktop\test

# 添加 Hugging Face 远程仓库
git remote add hf https://huggingface.co/spaces/Abner199/class-album

# 确认
git remote -v
```

> ⚠️ 把 `Abner199` 换成**您的 Hugging Face 用户名**（HF 用户名不一定要和 GitHub 一样）。

### 推送代码到 HF

```powershell
git push hf main
```

第一次推送会要求您登录 Hugging Face：
- **用户名**：您的 HF 用户名
- **密码**：**不是您的 HF 密码**，是 **Access Token**

#### 如何获取 Access Token：

1. 浏览器打开 https://huggingface.co/settings/tokens
2. 点 **+ Create new token**
3. **Token type** 选 **Write**（要能 push 代码）
4. **Name** 填 `my-pc`
5. 点 **Create token**
6. **复制 token 字符串**（只显示一次！）
7. 在 PowerShell 弹窗里：
   - 用户名填 HF 用户名
   - 密码填**刚才复制的 token**

#### 如果 push 失败

可能 HF Spaces 的 Git 默认分支是 `main`，没创建的话需要：

```powershell
git push hf main:main
```

推送成功会看到：

```
To https://huggingface.co/spaces/Abner199/class-album
 * [new branch]      main -> main
```

## 方法 B：网页上传文件（如果 Git 失败）

1. 在 HF Space 页面：https://huggingface.co/spaces/Abner199/class-album
2. 点 **Files** 标签
3. 点 **Add file** → **Upload files**
4. 上传这些文件（**不要上传 instance/ 和 static/uploads/**）：

```
app.py
wsgi.py
manage.py
requirements.txt
Dockerfile
README.md
.gitignore
.gitattributes
templates/  (整个文件夹)
```

5. 点 **Commit changes to main**

---

# 第 4 步：添加持久化卷（关键！）

否则 SQLite 数据库和照片会在重启时丢失。

1. 在 Space 页面：https://huggingface.co/spaces/Abner199/class-album
2. 点左侧 **Settings** 标签
3. 往下滚到 **Persistent Storage** 部分
4. 点 **Add persistent storage**
5. 填写：

   | 字段 | 值 |
   |---|---|
   | **Mount path** | `/data`（**关键，必须是 /data**） |
   | **Size** | `5` GB（够用了） |

6. 点 **Create**

⚠️ **创建持久化卷后会自动重新部署**，等几分钟。

---

# 第 5 步：等待部署（约 5-10 分钟）

1. 在 Space 页面顶部有个 **Building** → **Running** 的状态变化
2. 点 **Logs** 标签看部署日志：

```
--> Installing dependencies
...
--> Successfully built
--> Starting gunicorn
--> Listening on port 7860
```

3. 看到 "Running"（绿色）表示成功

---

# 第 6 步：访问网站

浏览器打开：

```
https://Abner199-class-album.hf.space
```

（您的实际地址：`https://<HF用户名>-<space名>.hf.space`）

**首次访问慢（30 秒），唤醒后正常**。

用默认管理员登录：
- 用户名：`admin`
- 密码：`admin123`

---

# 第 7 步：立即改默认密码

1. 在 Space 页面点 **Files** 标签
2. 找到 `manage.py` 文件，点开
3. 在文件顶部加一个临时脚本？不，**用 Shell 更简单**：

### 打开 Shell

1. Space 页面 → 左侧 **Settings** → 找到 **Dev Mode** 部分
2. 点 **Open in Dev Mode** 旁边的 **Space** 进入代码模式
3. 或者用 **Console** 标签（如果 HF 提供）

### 最简单的方法：用 HF API 改密码

直接在 Space 页面点 **Logs**，看到服务运行后，**编辑代码触发重新部署**。

> 实际上 HF Spaces 没有持久 Shell，所以改密码用**网页登录后**改：

**最简单办法**：把密码文件先改一下，再重新部署。或者在本地直接登录网站 → 添加用户管理功能改密码。

> 💡 **更聪明的做法**：直接等登录到网站，**再创建一个新的管理员账号**，把默认 `admin` 删掉。步骤：
>
> 1. 用 `admin/admin123` 登录
> 2. 进管理后台
> 3. 删除默认 admin（**不要删，先用它建立新管理员**）
> 4. 退出，**注册一个新账号**（如 `teacher`）
> 5. 用 admin 重新登录
> 6. 把 `teacher` 提升为管理员
> 7. 删除默认 admin
> 8. 用 `teacher` 登录后改密码

### 实际操作方法（永久重置 admin 密码）

通过 HF 的 Web Terminal / Shell（如果有）：

```bash
python -c "from app import db, User; u=User.query.filter_by(username='admin').first(); u.set_password('新密码'); db.session.commit(); print('ok')"
```

> 如果 HF 不提供 Web Shell，**只能用上面的"创建新管理员"方法**。

---

# 🎉 完成！

您的网站地址：

```
https://Abner199-class-album.hf.space
```

国内访问比 PythonAnywhere 快很多！

---

## 🔄 日常运维

## 修改代码后自动部署

```powershell
cd C:\Users\HUAWEI\Desktop\test
# 改完代码后
git add .
git commit -m "更新说明"

# 推送到 GitHub
git push

# 推送到 HF（HF 不会自动同步 GitHub）
git push hf main
```

> ⚠️ **HF 不连 GitHub**，需要手动 `git push hf main`。或者用 GitHub Actions 自动同步（高级）。

### 备份 HF 数据库

数据库在 `/data/album.db`，持久化卷里。**HF 不提供直接下载**，但您可以：

1. 在网页登录 → 用 admin 后台导出数据（要加导出功能）
2. 或者本地代码改用云数据库

> 班级相册一般不用备份（丢了再传就行）。

---

# ⚠️ 常见问题

## Q1：Space 一直 "Building"

看 Logs 标签，找红色错误。常见原因：

- **`Dockerfile` 错误** → 检查格式
- **`requirements.txt` 拼错包名** → 检查拼写
- **Python 版本不兼容** → Dockerfile 已经写 `python:3.10-slim`，应该OK

## Q2：访问显示 "Application Startup Failed"

- 看 Logs，找具体错误
- 多数是 `app:app` 找不到 → 检查 `app.py` 里变量名是 `app` 不是 `application`

## Q3：照片上传后看不到

- 持久化卷没挂载 → 检查 Settings 里 `/data` 是否创建
- 检查 `/data` 路径必须是这个

## Q4：上传照片后重启 Space 照片还在吗？

- ✅ 在！这就是持久化卷的作用

## Q5：访问慢 / 502 错误

- Space 休眠了 → 等 30 秒唤醒
- HF 维护 → 很少见

## Q6：不想用 HF 了，想换回 PythonAnywhere

代码已经**自动兼容**两边：
- 有 `/data` 目录（HF）→ 数据存到 `/data`
- 没有 `/data` 目录（PA）→ 数据存到 `instance/`

两边都能跑，部署到哪边都行。

---

# 📊 性能参考

| 项目 | HF Spaces CPU basic |
|---|---|
| 内存 | 16 GB |
| 磁盘（持久化卷）| 50 GB |
| CPU | 2 vCPU |
| 休眠 | 48 小时无访问 |
| 国内访问 | ✅ 较快 |
| 绑卡 | ❌ 不需要 |
| 价格 | 完全免费 |

---

# 🎓 总结

```
1. 创建 Space，选 Docker SDK
2. 推送代码（git push hf main）
3. 添加持久化卷 /data
4. 等待部署 → 访问网站
```

国内访问速度比 PA 快很多，**完全免费，不绑卡**。

---

**完成后卡在哪一步告诉我报错日志，我帮您看！**