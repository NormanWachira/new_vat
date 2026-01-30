from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    
    # New Fields for KRA Compliance
    business_name = db.Column(db.String(100), nullable=True)
    kra_pin = db.Column(db.String(20), nullable=True)
    
    purchases = db.relationship('Purchase', backref='owner', lazy=True)
    sales = db.relationship('Sale', backref='owner', lazy=True)

class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    amount_before_vat = db.Column(db.Float, nullable=False)
    vat_amount = db.Column(db.Float, nullable=False)
    supplier_pin = db.Column(db.String(20), nullable=True) # KRA Requirement
    invoice_number = db.Column(db.String(50), nullable=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    amount_before_vat = db.Column(db.Float, nullable=False)
    vat_amount = db.Column(db.Float, nullable=False)
    customer_pin = db.Column(db.String(20), nullable=True) # KRA Requirement
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)