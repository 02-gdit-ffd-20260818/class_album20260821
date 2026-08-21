"""
班级相册管理工具
用法（在项目根目录下）：

    python manage.py list                  # 列出所有用户
    python manage.py create-admin 用户名 密码   # 创建管理员
    python manage.py reset-pwd 用户名 新密码    # 重置密码
    python manage.py promote 用户名             # 提升为管理员
    python manage.py demote 用户名              # 撤销管理员
    python manage.py delete 用户名              # 删除用户（及其照片）
    python manage.py init-db                   # 初始化数据库
"""
import sys
import os

# 把项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User, Photo, UPLOAD_DIR


def cmd_list():
    with app.app_context():
        users = User.query.order_by(User.created_at.desc()).all()
        if not users:
            print('暂无用户')
            return
        print(f"{'ID':<5}{'用户名':<20}{'管理员':<10}{'注册时间':<20}")
        print('-' * 55)
        for u in users:
            print(f"{u.id:<5}{u.username:<20}{'是' if u.is_admin else '否':<10}{u.created_at.strftime('%Y-%m-%d %H:%M'):<20}")


def cmd_create_admin(username, password):
    with app.app_context():
        if User.query.filter_by(username=username).first():
            print(f'错误：用户 "{username}" 已存在')
            return
        if len(password) < 6:
            print('错误：密码至少6位')
            return
        u = User(username=username, is_admin=True)
        u.set_password(password)
        db.session.add(u)
        db.session.commit()
        print(f'已创建管理员：{username} / {password}')


def cmd_reset_pwd(username, password):
    with app.app_context():
        u = User.query.filter_by(username=username).first()
        if not u:
            print(f'错误：用户 "{username}" 不存在')
            return
        if len(password) < 6:
            print('错误：密码至少6位')
            return
        u.set_password(password)
        db.session.commit()
        print(f'已重置 "{username}" 的密码为：{password}')


def cmd_promote(username):
    with app.app_context():
        u = User.query.filter_by(username=username).first()
        if not u:
            print(f'错误：用户 "{username}" 不存在')
            return
        if u.is_admin:
            print(f'"{username}" 已经是管理员')
            return
        u.is_admin = True
        db.session.commit()
        print(f'已将 "{username}" 提升为管理员')


def cmd_demote(username):
    with app.app_context():
        u = User.query.filter_by(username=username).first()
        if not u:
            print(f'错误：用户 "{username}" 不存在')
            return
        if not u.is_admin:
            print(f'"{username}" 不是管理员')
            return
        u.is_admin = False
        db.session.commit()
        print(f'已撤销 "{username}" 的管理员身份')


def cmd_delete(username):
    with app.app_context():
        u = User.query.filter_by(username=username).first()
        if not u:
            print(f'错误：用户 "{username}" 不存在')
            return
        # 删除该用户的照片文件
        photos = Photo.query.filter_by(uploader_id=u.id).all()
        for p in photos:
            try:
                os.remove(os.path.join(UPLOAD_DIR, p.filename))
            except OSError:
                pass
            db.session.delete(p)
        db.session.delete(u)
        db.session.commit()
        print(f'已删除用户 "{username}" 及其 {len(photos)} 张照片')


def cmd_init_db():
    with app.app_context():
        db.create_all()
        if User.query.count() == 0:
            u = User(username='admin', is_admin=True)
            u.set_password('admin123')
            db.session.add(u)
            db.session.commit()
            print('已初始化数据库，创建默认管理员：admin / admin123')
        else:
            print('数据库已存在，未做修改')


def print_help():
    print(__doc__)


def main():
    if len(sys.argv) < 2:
        print_help()
        return

    cmd = sys.argv[1]
    args = sys.argv[2:]

    if cmd in ('-h', '--help', 'help'):
        print_help()
    elif cmd == 'list':
        cmd_list()
    elif cmd == 'create-admin' and len(args) == 2:
        cmd_create_admin(args[0], args[1])
    elif cmd == 'reset-pwd' and len(args) == 2:
        cmd_reset_pwd(args[0], args[1])
    elif cmd == 'promote' and len(args) == 1:
        cmd_promote(args[0])
    elif cmd == 'demote' and len(args) == 1:
        cmd_demote(args[0])
    elif cmd == 'delete' and len(args) == 1:
        confirm = input(f'确认删除用户 "{args[0]}" 及其所有照片？输入 yes 继续：')
        if confirm == 'yes':
            cmd_delete(args[0])
        else:
            print('已取消')
    elif cmd == 'init-db':
        cmd_init_db()
    else:
        print_help()


if __name__ == '__main__':
    main()