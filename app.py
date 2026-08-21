"""
班级相册管理项目
Flask + SQLite (本地) / PostgreSQL (Render)
"""
import os
import uuid
import base64
from datetime import datetime
from functools import wraps
from urllib.parse import urlparse
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, session)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# ----- 应用配置 -----
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Render 上挂载持久化磁盘到 /var/data；其他环境用本地目录
if os.environ.get('RENDER'):
    DATA_DIR = '/var/data'
else:
    DATA_DIR = os.path.join(BASE_DIR, 'instance')

os.makedirs(DATA_DIR, exist_ok=True)
LOCAL_UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
os.makedirs(LOCAL_UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-this-secret-key-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# 数据库：优先用 DATABASE_URL（PostgreSQL），否则用 SQLite
# SQLite 在 Render 上会存到持久化磁盘 /var/data
database_url = os.environ.get('DATABASE_URL')
if database_url:
    # Render 给的 URL 可能是 postgres://，SQLAlchemy 需要 postgresql://
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    db_path = os.path.join(DATA_DIR, 'album.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 照片存储：如果是 Render 且配了 CLOUDINARY，就用 Cloudinary；否则用本地磁盘
USE_CLOUDINARY = bool(os.environ.get('CLOUDINARY_URL'))

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp'}

db = SQLAlchemy(app)


# ----- Cloudinary 可选集成 -----
cloudinary_client = None
if USE_CLOUDINARY:
    try:
        import cloudinary
        import cloudinary.uploader
        cloudinary.config(url=os.environ['CLOUDINARY_URL'])
        cloudinary_client = cloudinary
    except ImportError:
        app.logger.warning('cloudinary 包未安装，将使用本地存储')


# ----- 模型 -----
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)

    @property
    def is_authenticated(self):
        return True


class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # 存储方式：local 走 static/uploads/<filename>；cloudinary 存 secure_url
    filename = db.Column(db.String(500), nullable=False)  # 文件名或 cloudinary public_id
    storage = db.Column(db.String(20), default='local', nullable=False)  # local / cloudinary
    url = db.Column(db.String(500))  # cloudinary 的访问 URL
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    uploader_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    uploader = db.relationship('User', backref=db.backref('photos', lazy=True))

    def get_url(self):
        if self.storage == 'cloudinary' and self.url:
            return self.url
        return url_for('uploaded_file', filename=self.filename)


# ----- 工具函数 -----
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_photo(file):
    """保存照片到 Cloudinary 或本地，返回 (filename, storage, url)"""
    ext = file.filename.rsplit('.', 1)[1].lower()
    new_name = f"album_{uuid.uuid4().hex}.{ext}"

    if cloudinary_client:
        try:
            result = cloudinary_client.uploader.upload(
                file,
                public_id=f"class_album/{new_name.rsplit('.', 1)[0]}",
                folder="class_album",
                overwrite=True,
                resource_type="image",
            )
            return result.get('public_id', new_name), 'cloudinary', result.get('secure_url')
        except Exception as e:
            app.logger.warning(f'Cloudinary 上传失败，回退本地: {e}')

    # 本地存储
    safe_name = secure_filename(new_name)
    save_path = os.path.join(LOCAL_UPLOAD_DIR, safe_name)
    file.save(save_path)
    return safe_name, 'local', None


def delete_photo_file(photo):
    if photo.storage == 'cloudinary' and cloudinary_client:
        try:
            cloudinary_client.uploader.destroy(photo.filename)
        except Exception:
            pass
    else:
        try:
            os.remove(os.path.join(LOCAL_UPLOAD_DIR, photo.filename))
        except OSError:
            pass


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin:
            flash('需要管理员权限', 'danger')
            return redirect(url_for('index'))
        return view(*args, **kwargs)
    return wrapped


def current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None


@app.context_processor
def inject_user():
    return {'current_user': current_user()}


# ----- 路由 -----
@app.route('/')
def index():
    photos = Photo.query.order_by(Photo.created_at.desc()).limit(12).all()
    return render_template('index.html', photos=photos)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        if not username or not password:
            flash('用户名和密码不能为空', 'danger')
            return redirect(url_for('register'))
        if len(username) > 50:
            flash('用户名过长', 'danger')
            return redirect(url_for('register'))
        if len(password) < 6:
            flash('密码至少6位', 'danger')
            return redirect(url_for('register'))
        if password != confirm:
            flash('两次输入的密码不一致', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return redirect(url_for('register'))

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('注册成功，请登录', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            flash(f'欢迎回来，{user.username}', 'success')
            return redirect(url_for('index'))
        flash('用户名或密码错误', 'danger')
        return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('已退出登录', 'info')
    return redirect(url_for('index'))


@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        file = request.files.get('photo')
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()

        if not file or not file.filename:
            flash('请选择要上传的照片', 'danger')
            return redirect(url_for('upload'))
        if not allowed_file(file.filename):
            flash('仅支持 png/jpg/jpeg/gif/webp/bmp 格式', 'danger')
            return redirect(url_for('upload'))

        try:
            filename, storage, url = save_photo(file)
        except Exception as e:
            app.logger.exception('上传失败')
            flash(f'上传失败：{e}', 'danger')
            return redirect(url_for('upload'))

        photo = Photo(
            filename=filename,
            storage=storage,
            url=url,
            title=title or '未命名',
            description=description,
            uploader_id=session['user_id'],
        )
        db.session.add(photo)
        db.session.commit()
        flash('上传成功', 'success')
        return redirect(url_for('gallery'))
    return render_template('upload.html')


@app.route('/gallery')
def gallery():
    page = request.args.get('page', 1, type=int)
    pagination = Photo.query.order_by(Photo.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False)
    return render_template('gallery.html', pagination=pagination)


@app.route('/photo/<int:photo_id>')
def photo_detail(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    return render_template('photo_detail.html', photo=photo)


@app.route('/photo/<int:photo_id>/delete', methods=['POST'])
@login_required
def delete_photo(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    user = current_user()
    if not (user.is_admin or photo.uploader_id == user.id):
        flash('无权删除该照片', 'danger')
        return redirect(url_for('gallery'))
    delete_photo_file(photo)
    db.session.delete(photo)
    db.session.commit()
    flash('已删除', 'success')
    return redirect(url_for('gallery'))


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(LOCAL_UPLOAD_DIR, filename)


# ----- 管理员功能 -----
@app.route('/admin')
@admin_required
def admin_panel():
    users = User.query.order_by(User.created_at.desc()).all()
    photos = Photo.query.order_by(Photo.created_at.desc()).all()
    return render_template('admin.html', users=users, photos=photos)


@app.route('/admin/user/<int:user_id>/toggle_admin', methods=['POST'])
@admin_required
def toggle_admin(user_id):
    if user_id == session['user_id']:
        flash('不能修改自己的管理员状态', 'danger')
        return redirect(url_for('admin_panel'))
    user = User.query.get_or_404(user_id)
    user.is_admin = not user.is_admin
    db.session.commit()
    flash(f'已更新 {user.username} 的管理员状态', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    if user_id == session['user_id']:
        flash('不能删除自己', 'danger')
        return redirect(url_for('admin_panel'))
    user = User.query.get_or_404(user_id)
    for p in Photo.query.filter_by(uploader_id=user.id).all():
        delete_photo_file(p)
        db.session.delete(p)
    db.session.delete(user)
    db.session.commit()
    flash('用户已删除', 'success')
    return redirect(url_for('admin_panel'))


@app.errorhandler(413)
def too_large(e):
    flash('文件过大，最大 16MB', 'danger')
    return redirect(url_for('upload'))


# ----- 初始化 -----
def init_db():
    with app.app_context():
        db.create_all()
        if User.query.count() == 0:
            admin = User(username='admin', is_admin=True)
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('已创建默认管理员：admin / admin123')


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
else:
    # 在 Render / PythonAnywhere 通过 WSGI 加载时也要建库
    init_db()