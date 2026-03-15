"""
Flask 应用入口
"""
import os
from datetime import datetime
from flask import Flask, redirect, url_for
from flask_login import LoginManager
from config import config

# 初始化扩展
login_manager = LoginManager()


def create_app(config_name='development'):
    """应用工厂函数"""
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static')
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 初始化数据库
    from models import db
    db.init_app(app)
    
    # 初始化登录管理
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录以访问此页面'
    login_manager.login_message_category = 'warning'
    
    # 注册蓝图
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.projects import projects_bp
    from routes.workload import workload_bp
    from routes.reports import reports_bp
    from routes.users import users_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(projects_bp, url_prefix='/projects')
    app.register_blueprint(workload_bp, url_prefix='/workload')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(users_bp, url_prefix='/users')
    
    # 根路由重定向到仪表盘
    @app.route('/')
    def index():
        return redirect(url_for('main.index'))
    
    # 注册模板过滤器
    @app.template_filter('datetime_format')
    def datetime_format(value, format='%Y-%m-%d %H:%M'):
        if value is None:
            return ''
        if isinstance(value, str):
            try:
                value = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
            except:
                return value
        return value.strftime(format)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        create_default_admin()
    
    return app


@login_manager.user_loader
def load_user(user_id):
    """加载用户"""
    from models import User
    return User.query.get(str(user_id))


def create_default_admin():
    """创建默认管理员账号"""
    from models import db, User
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            id='admin001',
            username='admin',
            realname='系统管理员',
            status=1,
            org_code='ADMIN'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('默认管理员账号已创建: admin / admin123')


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
