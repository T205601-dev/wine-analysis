# -*- coding: utf-8 -*-
from settings import db

class Wine(db.Model):
    __tablename__ = 'wine'
    id = db.Column(db.Integer, primary_key=True)
    wine_type = db.Column(db.Integer)
    fixed_acidity = db.Column(db.Numeric(5,2))
    volatile_acidity = db.Column(db.Numeric(5,3))
    citric_acid = db.Column(db.Numeric(5,3))
    residual_sugar = db.Column(db.Numeric(6,2))
    chlorides = db.Column(db.Numeric(6,4))
    free_sulfur_dioxide = db.Column(db.Numeric(7,2))
    total_sulfur_dioxide = db.Column(db.Numeric(7,2))
    density = db.Column(db.Numeric(7,5))
    pH = db.Column(db.Numeric(4,2))
    sulphates = db.Column(db.Numeric(5,3))
    alcohol = db.Column(db.Numeric(5,2))
    quality = db.Column(db.Integer)

class QualityDis(db.Model):
    __tablename__ = 'qualitydis'
    quality = db.Column(db.Integer, primary_key=True)
    count = db.Column(db.Integer)

class Prediction(db.Model):
    __tablename__ = 'prediction'
    id = db.Column(db.Integer, primary_key=True)
    wine_type = db.Column(db.Integer)
    fixed_acidity = db.Column(db.Numeric(5,2))
    volatile_acidity = db.Column(db.Numeric(5,3))
    citric_acid = db.Column(db.Numeric(5,3))
    residual_sugar = db.Column(db.Numeric(6,2))
    chlorides = db.Column(db.Numeric(6,4))
    free_sulfur_dioxide = db.Column(db.Numeric(7,2))
    total_sulfur_dioxide = db.Column(db.Numeric(7,2))
    density = db.Column(db.Numeric(7,5))
    pH = db.Column(db.Numeric(4,2))
    sulphates = db.Column(db.Numeric(5,3))
    alcohol = db.Column(db.Numeric(5,2))
    predict_quality = db.Column(db.Integer)
    real_quality = db.Column(db.Integer)

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    pwd = db.Column(db.String(50))
