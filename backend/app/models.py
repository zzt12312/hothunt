from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class VideoHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bv_id = db.Column(db.String(20), unique=True)
    title = db.Column(db.String(200))
    author = db.Column(db.String(100))
    summary = db.Column(db.Text)
    raw_text = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)


class XhsHotCache(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hot_data = db.Column(db.Text)
    ai_summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)


class FeishuConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    webhook_url = db.Column(db.String(500))
    push_enabled = db.Column(db.Boolean, default=False)
    push_hour = db.Column(db.Integer, default=9)
    push_minute = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.now)