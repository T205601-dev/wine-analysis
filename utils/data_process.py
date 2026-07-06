# -*- coding: utf-8 -*-
"""
葡萄酒数据处理与模型训练模块
"""
import pandas as pd
import numpy as np
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from settings import db
from models import Wine, QualityDis

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models_saved')
os.makedirs(MODEL_DIR, exist_ok=True)

FEATURE_COLS = ['fixed_acidity', 'volatile_acidity', 'citric_acid',
                'residual_sugar', 'chlorides', 'free_sulfur_dioxide',
                'total_sulfur_dioxide', 'density', 'pH', 'sulphates',
                'alcohol', 'wine_type']
TARGET_COL = 'quality'

def get_df_from_db():
    """从数据库读取数据为DataFrame"""
    records = Wine.query.all()
    data = []
    for r in records:
        data.append({
            'wine_type': r.wine_type,
            'fixed_acidity': float(r.fixed_acidity),
            'volatile_acidity': float(r.volatile_acidity),
            'citric_acid': float(r.citric_acid),
            'residual_sugar': float(r.residual_sugar),
            'chlorides': float(r.chlorides),
            'free_sulfur_dioxide': float(r.free_sulfur_dioxide),
            'total_sulfur_dioxide': float(r.total_sulfur_dioxide),
            'density': float(r.density),
            'pH': float(r.pH),
            'sulphates': float(r.sulphates),
            'alcohol': float(r.alcohol),
            'quality': r.quality
        })
    return pd.DataFrame(data)

def init_wine_db():
    """从CSV初始化数据库（支持MySQL和SQLite）"""
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    df = pd.read_csv(os.path.join(data_dir, 'wine.csv'))

    # 使用pandas to_sql批量导入（兼容MySQL和SQLite）
    from sqlalchemy import create_engine
    from flask import current_app

    engine = create_engine(current_app.config['SQLALCHEMY_DATABASE_URI'])

    # 导入wine表
    df.to_sql('wine', engine, if_exists='append', index=False)

    # 导入qualitydis表
    qd = df.groupby('quality').size().reset_index(name='count')
    qd.to_sql('qualitydis', engine, if_exists='append', index=False)

    print(f"[INIT] 数据库初始化完成！共 {len(df)} 条记录")

def train_model(model_name):
    """训练模型并保存"""
    df = get_df_from_db()
    X = df[FEATURE_COLS].values
    y = df[TARGET_COL].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    if model_name == 'LR':
        model = LinearRegression()
    elif model_name == 'DT-R':
        model = DecisionTreeRegressor(random_state=42)
    elif model_name == 'RF-R':
        model = RandomForestRegressor(n_estimators=100, random_state=42)
    else:
        raise ValueError(f"未知模型: {model_name}")

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    mae = round(mean_absolute_error(y_test, y_pred), 4)
    mse = round(mean_squared_error(y_test, y_pred), 4)
    rmse = round(np.sqrt(mse), 4)
    r2 = round(r2_score(y_test, y_pred) * 100, 2)

    model_file = os.path.join(MODEL_DIR, f'{model_name}_model.pkl')
    with open(model_file, 'wb') as f:
        pickle.dump(model, f)

    info_file = os.path.join(MODEL_DIR, f'{model_name}_info.pkl')
    with open(info_file, 'wb') as f:
        pickle.dump({'mae': mae, 'mse': mse, 'rmse': rmse, 'r2': r2}, f)

    return {'mae': mae, 'mse': mse, 'rmse': rmse, 'r2': r2}

def load_or_train_model(model_name, auto_train=True):
    """加载模型或自动训练"""
    model_file = os.path.join(MODEL_DIR, f'{model_name}_model.pkl')
    info_file = os.path.join(MODEL_DIR, f'{model_name}_info.pkl')

    if os.path.exists(model_file) and os.path.exists(info_file):
        with open(info_file, 'rb') as f:
            return pickle.load(f)

    if auto_train:
        return train_model(model_name)
    return {}
