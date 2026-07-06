# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, session
from models import Wine, QualityDis, Prediction
from settings import db

index_page = Blueprint('index_page', __name__)

@index_page.route('/')
def index():
    if 'name' not in session:
        return render_template('login.html')
    total = Wine.query.count()
    red_count = Wine.query.filter_by(wine_type=1).count()
    white_count = Wine.query.filter_by(wine_type=0).count()
    avg_quality = round(Wine.query.with_entities(db.func.avg(Wine.quality)).scalar() or 0, 2)
    pred_count = Prediction.query.count()
    qd = QualityDis.query.order_by(QualityDis.quality).all()
    quality_data = [{'quality': q.quality, 'count': q.count} for q in qd]
    return render_template('index.html', name=session['name'],
                           total=total, red_count=red_count,
                           white_count=white_count, avg_quality=avg_quality,
                           pred_count=pred_count, quality_data=quality_data)
