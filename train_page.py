# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, request, session, redirect
from models import Wine
from settings import db
from utils.data_process import train_model, load_or_train_model
import os

train_page = Blueprint('train_page', __name__)

@train_page.route('/train.html', methods=['GET', 'POST'])
def train():
    if 'name' not in session:
        return redirect('/login.html')

    if request.method == 'POST':
        model_name = request.form.get('model_name', 'LR')
        try:
            result = train_model(model_name)
            return render_template('train.html', name=session['name'],
                                   model_name=model_name, **result)
        except Exception as e:
            return render_template('train.html', name=session['name'],
                                   error=str(e), model_name=model_name)

    # GET: 显示训练页面和模型状态
    model_cards = []
    for label in ['LR', 'DT-R', 'RF-R']:
        info = load_or_train_model(label, auto_train=False)
        model_cards.append({'label': label, 'accuracy': info.get('r2')})

    # 训练数据分页
    page = request.args.get('page', 1, type=int)
    per_page = 10
    pagination = Wine.query.paginate(page=page, per_page=per_page, error_out=False)
    data = []
    for r in pagination.items:
        data.append([
            r.id, r.wine_type, float(r.fixed_acidity), float(r.volatile_acidity),
            float(r.citric_acid), float(r.residual_sugar), float(r.chlorides),
            float(r.free_sulfur_dioxide), float(r.total_sulfur_dioxide),
            float(r.density), float(r.pH), float(r.sulphates),
            float(r.alcohol), r.quality
        ])
    return render_template('train.html', name=session['name'],
                           model_cards=model_cards, data=data,
                           pagination=pagination, model_name='LR')
