# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, request, redirect, session
from models import User, db

login_page = Blueprint('login_page', __name__)

@login_page.route('/login.html', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        if not User.query.first():
            db.session.add(User(name='admin', pwd='123456'))
            db.session.commit()
        return render_template('login.html')
    name = request.form.get('name', '')
    pwd = request.form.get('pwd', '')
    user = User.query.filter_by(name=name, pwd=pwd).first()
    if user:
        session['name'] = name
        return redirect('/')
    return render_template('login.html', error='用户名或密码错误')

@login_page.route('/register.html', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    name = request.form.get('name', '').strip()
    pwd = request.form.get('pwd', '').strip()
    pwd2 = request.form.get('pwd2', '').strip()
    if not name or not pwd:
        return render_template('register.html', error='用户名和密码不能为空')
    if pwd != pwd2:
        return render_template('register.html', error='两次密码输入不一致')
    if User.query.filter_by(name=name).first():
        return render_template('register.html', error='用户名已存在')
    db.session.add(User(name=name, pwd=pwd))
    db.session.commit()
    return redirect('/login.html')

@login_page.route('/logout')
def logout():
    session.pop('name', None)
    return redirect('/login.html')
