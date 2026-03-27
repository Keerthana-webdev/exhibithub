from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# 🔐 User model (NEW)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))


class Exhibitor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.Text)
    website = db.Column(db.String(200))
    video = db.Column(db.String(200))
    image = db.Column(db.String(200))
    status = db.Column(db.String(20), default='pending')

    sessions = db.relationship('Session', backref='exhibitor', lazy=True)


class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.Text)
    exhibitor_id = db.Column(db.Integer, db.ForeignKey('exhibitor.id'))