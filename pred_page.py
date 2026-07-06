# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, request, session, redirect
from models import Wine, Prediction
from settings import db
from sqlalchemy import func
import pickle
import os

pred_page = Blueprint('pred_page', __name__)
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models_saved')

@pred_page.route('/pred.html', methods=['GET', 'POST'])
def pred():
    if 'name' not in session:
        return redirect('/login.html')

    if request.method == 'GET':
        sample = Wine.query.order_by(func.rand() if 'mysql' in str(db.engine.url) else func.random()).first()
        return render_template('pred.html', name=session['name'], sample=sample, result=None)

    # POST预测
    try:
        form_data = request.form
        wine_type = int(form_data['wine_type'])
        features = [
            float(form_data['fixed_acidity']),
            float(form_data['volatile_acidity']),
            float(form_data['citric_acid']),
            float(form_data['residual_sugar']),
            float(form_data['chlorides']),
            float(form_data['free_sulfur_dioxide']),
            float(form_data['total_sulfur_dioxide']),
            float(form_data['density']),
            float(form_data['pH']),
            float(form_data['sulphates']),
            float(form_data['alcohol']),
        ]
        real_quality_str = form_data.get('real_quality', '')
        real_quality = int(real_quality_str) if real_quality_str else None

        model_file = os.path.join(MODEL_DIR, 'RF-R_model.pkl')
        if os.path.exists(model_file):
            with open(model_file, 'rb') as f:
                model = pickle.load(f)
            pred_quality = int(round(model.predict([features + [wine_type]])[0]))
        else:
            pred_quality = 5

        if real_quality is not None:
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
                               form_data=form_data)
    except Exception as e:
        return render_template('pred.html', name=session['name'], error=str(e), form_data=request.form)
