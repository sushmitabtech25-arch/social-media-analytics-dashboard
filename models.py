from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    accounts = db.relationship(
        "SocialAccount", backref="owner", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class SocialAccount(db.Model):
    """Represents one social media account/profile the user tracks."""

    __tablename__ = "social_accounts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    platform = db.Column(db.String(50), nullable=False)  # e.g. Instagram, Twitter/X, YouTube
    account_name = db.Column(db.String(120), nullable=False)  # e.g. @myhandle
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    metrics = db.relationship(
        "Metric", backref="account", lazy=True, cascade="all, delete-orphan",
        order_by="Metric.date"
    )

    def __repr__(self):
        return f"<SocialAccount {self.platform}:{self.account_name}>"


class Metric(db.Model):
    """A single day's metrics row for a social account, imported from CSV."""

    __tablename__ = "metrics"

    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey("social_accounts.id"), nullable=False)

    date = db.Column(db.Date, nullable=False)
    followers = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    comments = db.Column(db.Integer, default=0)
    shares = db.Column(db.Integer, default=0)
    impressions = db.Column(db.Integer, default=0)
    posts_count = db.Column(db.Integer, default=0)

    @property
    def engagement_rate(self):
        """(likes + comments + shares) / impressions, as a percentage."""
        if not self.impressions:
            return 0.0
        return round(
            ((self.likes or 0) + (self.comments or 0) + (self.shares or 0))
            / self.impressions * 100,
            2,
        )

    def __repr__(self):
        return f"<Metric {self.date} account={self.account_id}>"
