# 班级相册部署到 Render · 完整小白教程

> 本教程专门讲怎么把项目部署到 Render（**国内访问快很多**的免费平台）。
> 
> 同一个 GitHub 仓库，PythonAnywhere 和 Render 两边都能用，无需新建仓库。

---

## 🎯 为什么选 Render

| 项目 | PythonAnywhere | Render |
|---|---|---|
| **国内访问速度** | ❌ 慢且不稳（GFW 干扰） | ✅ 较快（亚洲节点） |
| 价格 | 免费 | 免费 |
| 数据库 | SQLite | **PostgreSQL（永久存储）** |
| HTTPS | ✅ | ✅ |
| 自定义域名 | ❌ | ❌（免费版） |
| **休眠机制** | ❌ 不休眠 | ⚠️ 15 分钟无访问休眠 |

> Render 免费版会休眠：15 分钟没人访问，服务器会关掉；下次访问需要 **30~50 秒唤醒**。然后继续工作。这是免费版的代价，班级用没问题。

---

## 📋 准备清单

- [ ] 已经有 GitHub 仓库 `class_album20260821`（代码已推到 GitHub）
- [ ] 注册一个 Render 账号：https://render.com/（用 GitHub 账号一键登录）
- [ ] 5 分钟空闲时间

---

## 整体流程（5 大步）

```
注册 Render → 创建 PostgreSQL 数据库 → 创建 Web 服务 → 配环境变量 → 访问网站
```

---

# 第 1 步：注册并登录 Render

1. 打开 https://render.com/
2. 点 **Get Started for Free** 或 **Sign In**
3. 选 **GitHub** 一键登录（推荐）
4. 授权 Render 访问您的 GitHub

---

# 第 2 步：创建 PostgreSQL 数据库（免费）

Render 免费提供 PostgreSQL 数据库，**永久存储**，不会丢。

1. 登录 Render 控制台：https://dashboard.render.com/
2. 右上角点 **New +** → 选 **PostgreSQL**
3. 填写：

   | 字段 | 填写内容 |
   |---|---|
   | **Name** | `class-album-db` |
   | **Database** | `album` |
   | **User** | `album` |
   | **Region** | **Singapore**（新加坡，离中国近，速度快） |
   | **Plan** | **Free** |

4. 点 **Create Database**
5. 等待约 1 分钟，状态变成 **Available** 后点进去
6. 找到 **Connections** → **Internal Database URL**，类似：
   ```
   postgresql://album:xxxxx@dpg-xxxxx-a/class_album_db
   ```
   **复制整个 URL**，保存下来，下一步要用。

> 💡 选 Singapore 节点是国内访问最快的；Oregon（美国）会慢一些。

---

# 第 3 步：创建 Web 服务

1. 顶部点 **New +** → 选 **Web Service**（不要选 Background Worker）
2. 在 **Source Code** 部分：
   - 点 **Connect account**（如果第一次连 GitHub）
   - 选您的 GitHub 账号授权
   - **找到并选** `02-gdit-ffd-20260818/class_album20260821` 仓库
3. 点 **Connect**

### 填写配置

| 字段 | 填写内容 |
|---|---|
| **Name** | `class-album`（会变成 `class-album.onrender.com`） |
| **Region** | **Singapore**（和数据库保持一致） |
| **Branch** | `main` |
| **Runtime** | **Python 3** |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120` |
| **Plan** | **Free** |

### 环境变量（关键！）

往下滚到 **Environment Variables**，点 **Add Environment Variable**，**逐个添加**：

| Key（变量名） | Value（值） |
|---|---|
| `DATABASE_URL` | 第 2 步复制的那串（`postgresql://...`） |
| `SECRET_KEY` | 随便填一长串随机字符，例如 `kJ8s9dja83hd72hdj28hdjahd83hd`（用于加密 session，不要和默认值一样） |
| `PYTHON_VERSION` | `3.10.0` |

> 🔴 **`DATABASE_URL` 一定要填对**，否则数据库连不上！

点最下面蓝色 **Create Web Service**。

---

# 第 4 步：等待部署（约 3-5 分钟）

1. 创建后会自动进入 **部署日志** 页面
2. 看红色日志滚动，等待出现：

   ```
   ==> Build successful 🎉
   ==> Deploying...
   ==> Starting service...
   ==> Available at https://class-album.onrender.com
   ```

3. **绿色 ✅ 表示成功**

### 可能的问题

**❌ Build failed - psycopg2 装不上**
- 日志里找具体错误
- 通常是 Python 版本问题，确认 `PYTHON_VERSION=3.10.0`

**❌ Deploy succeeded but error on page**
- 看页面右上角 **Logs** 标签
- 把错误日志贴出来

---

# 第 5 步：访问网站

浏览器打开：

```
https://class-album.onrender.com
```

（您的实际地址是 `https://<您在第3步填的Name>.onrender.com`）

**首次访问会看到**："📷 班级相册" 首页。

**第一次比较慢**（30~50 秒，因为是冷启动唤醒数据库连接）。

---

# 第 6 步：登录并改密码

1. 打开 `https://class-album.onrender.com/login`
2. 用户名：`admin`
3. 密码：`admin123`
4. **登录后立刻改密码**（用 Render Shell）

### 改密码方法

1. Render 控制台 → 进 `class-album` 服务 → 左侧 **Shell** 标签
2. 打开 Shell 后输入：

```bash
python -c "from app import db, User; u=User.query.filter_by(username='admin').first(); u.set_password('您的新密码'); db.session.commit(); print('ok')"
```

3. 看到 `ok` 表示密码已改

---

# 🎉 完成！

您的网站地址：

```
https://class-album.onrender.com
```

国内访问速度比 PythonAnywhere **快很多**。

---

# 关于照片存储（重要！）

## 默认情况：照片存到 Render 临时磁盘

Render 免费版的磁盘是**临时的**，每次服务重启（包括自动休眠唤醒后）**照片会丢失**。

但 **PostgreSQL 数据库里的账号、密码、照片元数据不会丢**。

**所以会出现**：
- 账号还在，登录正常
- 照片记录还在数据库
- 但**照片缩略图加载失败**（因为图片文件被清了）

## 推荐方案：接 Cloudinary（免费图床）

Cloudinary 是免费图片托管，注册后能给 25GB 存储 + 25GB 流量/月。

### 步骤

#### 1. 注册 Cloudinary

打开 https://cloudinary.com/ → **Sign Up for Free** → 注册（用 Google 账号最快）

#### 2. 获取 API 信息

登录后控制台首页能看到：

```
Cloud name: xxxxx
API Key:   123456789012345
API Secret: xxxxxxxxxxxxxxxxxx
```

或者一个 **Environment variable** 形式的 URL：

```
CLOUDINARY_URL=cloudinary://123456789012345:xxxxxxxxxxxxxxxxxx@xxxxx
```

**复制这个 URL**。

#### 3. 配置到 Render

1. Render 控制台 → `class-album` 服务 → **Environment** 标签
2. 点 **Add Environment Variable**
3. Key：`CLOUDINARY_URL`
4. Value：刚才复制的 URL
5. 点 **Save**
6. Render 会自动重新部署（约 2 分钟）

#### 4. 测试

1. 重新访问网站，登录
2. 上传一张照片
3. 看相册是否正常显示
4. **测试持久化**：到 Render 控制台点 **Restart**，等服务重启后照片应该还在

---

# ⚠️ Render 休眠机制详解

## 触发条件

**15 分钟内没有任何 HTTP 请求**，Render 会自动把服务关掉。

## 唤醒

下一次有人访问网站时：
- 自动启动服务
- **30~50 秒**才能打开首页
- 之后访问恢复正常

## 对班级的影响

- ✅ 白天同学用得频繁 → 不会休眠
- ⚠️ 早上 7 点第一个同学打开 → 等 30~50 秒
- ⚠️ 寒暑假 → 肯定休眠，开学第一访问会慢

## 应对方案

- **首页加个提示**："首次访问较慢，请等待 30 秒"
- **免费方案**：让同学互相告知，第一次慢一点
- **付费方案**：Render $7/月起 → 永远不休眠（适合班级 50+ 人）

---

# 🔄 日常运维

## 修改代码后自动部署

```powershell
cd C:\Users\HUAWEI\Desktop\test
git add .
git commit -m "更新说明"
git push
```

**Render 会自动检测到 GitHub 更新，自动部署（3-5 分钟）**。

不需要手动操作 Render。

## 查看日志

Render 控制台 → 选服务 → 左侧 **Logs** 标签

## 查看数据库

Render 控制台 → `class-album-db` → 左侧 **Connect** 标签
- 用 **psql** 命令行连
- 或下载工具如 **TablePlus**、**DBeaver** 用 External Database URL 连

## PythonAnywhere 同步拉取

如果想让 PythonAnywhere 上也跑新代码：

```bash
# 在 PythonAnywhere Bash 里
cd ~/class_album20260821
workon myenv

# 用 PA 专用 requirements 重新装依赖（避开 psycopg2）
cat > requirements-pa.txt << 'EOF'
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Werkzeug==3.0.1
EOF
pip install -r requirements-pa.txt

git pull

# 然后 Web 页面点 Reload
```

> ⚠️ 不要在 PA 上 `pip install -r requirements.txt`，因为 `psycopg2-binary` 装不上。

## 备份 Render 数据库

Render 控制台 → `class-album-db` → 左侧 **Backups** 标签
- 免费版**不提供**自动备份
- 手动备份：用 Shell + pg_dump

```bash
# Render Shell 里
pg_dump $DATABASE_URL > backup.sql
```

然后下载 `backup.sql` 到本地。

---

# 🆘 常见问题

## Q1：网站访问很慢

- **第一次访问**：30~50 秒冷启动（休眠唤醒）
- **之后访问还慢**：检查 Region 是不是 Singapore，选其他区域

## Q2：照片上传了但显示不出来

- 没有配 Cloudinary → 照片存到临时磁盘，重启丢
- **解决**：按上面的"接 Cloudinary"步骤配一下

## Q3：Build failed

到 **Logs** 标签看具体错误：
- 缺依赖 → 检查 `requirements.txt`
- Python 版本不对 → 确认 `PYTHON_VERSION=3.10.0`

## Q4：Deploy succeeded 但访问报 500 错误

看 Logs：
- 找不到数据库 → 检查 `DATABASE_URL` 环境变量是否正确
- `relation "user" does not exist` → 数据库表没建
- **解决**：让 app 跑一次（访问首页），会自动建表

## Q5：怎么彻底删除 Render 上的部署

- 控制台 → 选服务 → 底部 **Settings** → **Delete Service**

## Q6：Render 收费吗？会不会突然扣钱？

- 免费版**不会扣钱**
- 不需要绑信用卡
- 不会自动升级

---

# 📊 性能预期（实测经验）

| 场景 | 表现 |
|---|---|
| 30 人班级，日常上传浏览 | ✅ 流畅 |
| 100 人同时浏览 | ⚠️ 免费版单 worker 可能慢 |
| 上传 5MB 大照片 | ✅ 正常 |
| 早上首次访问 | ⚠️ 等 30~50 秒 |
| 频繁访问 | ✅ 不会休眠 |

---

# 🎓 总结

```
1. Render 创建 PostgreSQL（免费）
2. Render 创建 Web Service，连 GitHub 仓库
3. 配置环境变量 DATABASE_URL、SECRET_KEY、PYTHON_VERSION
4. 等部署完成 → 访问网站
5. （可选）配 Cloudinary 防照片丢失
```

国内访问比 PA 快很多，**班级相册完全够用**。

---

**最后提醒**：

- ✅ 部署后**立即改默认管理员密码**
- ✅ 推荐配 Cloudinary 防止照片丢失
- ✅ 数据库 90 天没连接 Render 会**回收数据库**（不太会触发，但偶尔登录一下 Render）
- ✅ PythonAnywhere 上 `git pull` 后用 `requirements-pa.txt` 装依赖