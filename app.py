"""
班级相册管理项目
Flask + SQLite
"""
import os
import uuid
from datetime import datetime
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, session, send_from_directory, abort)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# ----- 应用配置 -----
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# 部署到 PythonAnywhere 时使用 /home/<用户名>/class_album/instance
if os.environ.get('PYTHONANYWHERE_DOMAIN'):
    INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
    UPLOAD_DIR = os.path.join(BASE_DIR, 'static', 'uploads')
else:
    INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
    UPLOAD_DIR = os.path.join(BASE_DIR, 'static', 'uploads')

os.makedirs(INSTANCE_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-this-secret-key-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(INSTANCE_DIR, 'album.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB 单文件上限
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp'}

db = SQLAlchemy(app)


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
    filename = db.Column(db.String(200), nullable=False)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    uploader_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    uploader = db.relationship('User', backref=db.backref('photos', lazy=True))


# ----- 工具函数 -----
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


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

        ext = file.filename.rsplit('.', 1)[1].lower()
        new_name = f"{uuid.uuid4().hex}.{ext}"
        save_path = os.path.join(UPLOAD_DIR, secure_filename(new_name))
        file.save(save_path)

        photo = Photo(
            filename=secure_filename(new_name),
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
    try:
        os.remove(os.path.join(UPLOAD_DIR, photo.filename))
    except OSError:
        pass
    db.session.delete(photo)
    db.session.commit()
    flash('已删除', 'success')
    return redirect(url_for('gallery'))


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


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
    Photo.query.filter_by(uploader_id=user.id).delete()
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
    app.run(host='0.0.0.0', port=5000, debug=True)
else:
    # 在 PythonAnywhere 通过 WSGI 加载时也要建库
    init_db()