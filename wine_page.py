# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, request, session, redirect
from models import Wine
from settings import db

wine_page = Blueprint('wine_page', __name__)

@wine_page.route('/wine.html')
def wine_list():
    if 'name' not in session:
        return redirect('/login.html')
    page = request.args.get('page', 1, type=int)
    per_page = 15
    wine_type = request.args.get('wine_type', '', type=str)
    quality = request.args.get('quality', '', type=str)

    query = Wine.query
    if wine_type != '':
        query = query.filter_by(wine_type=int(wine_type))
    if quality != '':
        query = query.filter_by(quality=int(quality))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = pagination.items

    # Decimal类型转换为float
    data = []
    for r in items:
        data.append([
            r.id, r.wine_type, float(r.fixed_acidity), float(r.volatile_acidity),
            float(r.citric_acid), float(r.residual_sugar), float(r.chlorides),
            float(r.free_sulfur_dioxide), float(r.total_sulfur_dioxide),
            float(r.density), float(r.pH), float(r.sulphates),
            float(r.alcohol), r.quality
        ])

    return render_template('wine.html', name=session['name'], data=data,
                           pagination=pagination, wine_type=wine_type, quality=quality)
