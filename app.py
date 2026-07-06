# -*- coding: utf-8 -*-
import os
from flask import Flask
from settings import db
from login_page import login_page
from index_page import index_page
from wine_page import wine_page
from pred_page import pred_page
from train_page import train_page
from screen_page import screen_page

app = Flask(__name__)
app.secret_key = 'wine-secret-key-2024'

# 数据库配置
use_sqlite = os.environ.get('RENDER') or os.environ.get('USE_SQLITE', '').lower() in ('true', '1', 'yes')
if use_sqlite:
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wine.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
else:
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = os.environ.get('DB_PORT', '3306')
    db_name = os.environ.get('DB_NAME', 'wine')
    db_user = os.environ.get('DB_USER', 'root')
    db_password = os.environ.get('DB_PASSWORD', '123456')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

app.register_blueprint(login_page)
app.register_blueprint(index_page)
app.register_blueprint(wine_page)
app.register_blueprint(pred_page)
app.register_blueprint(train_page)
app.register_blueprint(screen_page)

with app.app_context():
    db.create_all()
    from models import Wine, User
    if Wine.query.count() == 0:
        print("[INIT] 正在导入葡萄酒数据...")
        try:
            from utils.data_process import init_wine_db
            init_wine_db()
            print("[INIT] 数据导入完成！")
        except Exception as e:
            print(f"[INIT] 导入失败: {e}")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8082))
    app.run(host='0.0.0.0', port=port, debug=False)
