# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, request, session, redirect
from models import Wine, Prediction
from settings import db
from sqlalchemy import func
import pickle
import os
import numpy as np

pred_page = Blueprint('pred_page', __name__)
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models_saved')

@pred_page.route('/pred.html', methods=['GET', 'POST'])
def pred():
    if 'name' not in session:
        return redirect('/login.html')

    if request.method == 'GET':
        # 随机取一条作为示例
        sample = Wine.query.order_by(func.rand() if 'mysql' in str(db.engine.url) else func.random()).first()
        return render_template('pred.html', name=session['name'], sample=sample)

    # POST预测
    try:
        wine_type = int(request.form['wine_type'])
        features = [
            float(request.form['fixed_acidity']),
            float(request.form['volatile_acidity']),
            float(request.form['citric_acid']),
            float(request.form['residual_sugar']),
            float(request.form['chlorides']),
            float(request.form['free_sulfur_dioxide']),
            float(request.form['total_sulfur_dioxide']),
            float(request.form['density']),
            float(request.form['pH']),
            float(request.form['sulphates']),
            float(request.form['alcohol']),
        ]
        real_quality = int(request.form.get('real_quality', 0))

        model_file = os.path.join(MODEL_DIR, 'RF-R_model.pkl')
        if os.path.exists(model_file):
            with open(model_file, 'rb') as f:
                model = pickle.load(f)
            pred_quality = int(round(model.predict([features + [wine_type]])[0]))
        else:
            pred_quality = 5  # 默认

        p = Prediction(
            wine_type=wine_type, fixed_acidity=features[0],
            volatile_acidity=features[1], citric_acid=features[2],
            residual_sugar=features[3], chlorides=features[4],
            free_sulfur_dioxide=features[5], total_sulfur_dioxide=features[6],
            density=features[7], pH=features[8], sulphates=features[9],
            alcohol=features[10], predict_quality=pred_quality,
            real_quality=real_quality
        )
        db.session.add(p)
        db.session.commit()

        return render_template('pred.html', name=session['name'],
                               result=pred_quality, real_quality=real_quality,
                               form_data=request.form)
    except Exception as e:
        return render_template('pred.html', name=session['name'], error=str(e))
