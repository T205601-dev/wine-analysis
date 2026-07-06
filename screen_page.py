# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, session, redirect
from models import Wine, QualityDis, Prediction
from settings import db
import pandas as pd
import numpy as np

screen_page = Blueprint('screen_page', __name__)

def _hist_data(values, bins=10):
    if not values:
        return [], []
    counts, edges = np.histogram(values, bins=bins)
    labels = [f"{edges[i]:.2f}-{edges[i+1]:.2f}" for i in range(len(edges)-1)]
    return labels, counts.tolist()

@screen_page.route('/screen.html')
def screen():
    if 'name' not in session:
        return redirect('/login.html')

    # 模型卡片
    from utils.data_process import load_or_train_model
    model_cards = []
    for label in ['LR', 'DT-R', 'RF-R']:
        info = load_or_train_model(label, auto_train=False)
        model_cards.append({'label': label, 'accuracy': info.get('r2')})

    total = Wine.query.count()
    red_count = Wine.query.filter_by(wine_type=1).count()
    white_count = Wine.query.filter_by(wine_type=0).count()
    avg_quality = round(Wine.query.with_entities(db.func.avg(Wine.quality)).scalar() or 0, 2)
    pred_count = Prediction.query.count()

    # 质量分布
    qd = QualityDis.query.order_by(QualityDis.quality).all()
    quality_x = [str(q.quality) for q in qd]
    quality_y = [q.count for q in qd]

    # 酒类型分布
    type_data = [
        {'value': white_count, 'name': '白葡萄酒'},
        {'value': red_count, 'name': '红葡萄酒'}
    ]

    # 各属性分布
    records = Wine.query.all()
    df = pd.DataFrame([{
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
    } for r in records])

    fa_x, fa_y = _hist_data(df['fixed_acidity'].tolist(), bins=10)
    va_x, va_y = _hist_data(df['volatile_acidity'].tolist(), bins=10)
    ca_x, ca_y = _hist_data(df['citric_acid'].tolist(), bins=10)
    rs_x, rs_y = _hist_data(df['residual_sugar'].tolist(), bins=10)
    cl_x, cl_y = _hist_data(df['chlorides'].tolist(), bins=10)
    al_x, al_y = _hist_data(df['alcohol'].tolist(), bins=10)
    ph_x, ph_y = _hist_data(df['pH'].tolist(), bins=10)

    # 最近预测
    recent_preds = Prediction.query.order_by(Prediction.id.desc()).limit(8).all()

    return render_template('screen.html', name=session['name'],
                           model_cards=model_cards,
                           total=total, red_count=red_count,
                           white_count=white_count, avg_quality=avg_quality,
                           pred_count=pred_count,
                           quality_x=quality_x, quality_y=quality_y,
                           type_data=type_data,
                           fa_x=fa_x, fa_y=fa_y,
                           va_x=va_x, va_y=va_y,
                           ca_x=ca_x, ca_y=ca_y,
                           rs_x=rs_x, rs_y=rs_y,
                           cl_x=cl_x, cl_y=cl_y,
                           al_x=al_x, al_y=al_y,
                           ph_x=ph_x, ph_y=ph_y,
                           recent_preds=recent_preds)
