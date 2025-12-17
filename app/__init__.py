from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

# 初始化数据库
db = SQLAlchemy()

def create_app():
    # 创建Flask应用
    app = Flask(__name__, 
                static_folder='../static',
                template_folder='../templates')
    
    # 配置数据库
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.root_path, '../instance/voting.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your_secret_key_here'
    
    # 初始化数据库与应用
    db.init_app(app)
    
    # 注册蓝图
    from app.admin import admin_bp
    from app.user import user_bp
    
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(user_bp)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        
    return app