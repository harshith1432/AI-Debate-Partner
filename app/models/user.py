from datetime import datetime, timezone
from app.extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user")  # user | admin
    avatar_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    debates = db.relationship("Debate", back_populates="user", lazy="dynamic")
    scores = db.relationship("Score", back_populates="user", lazy="dynamic")
    streak = db.relationship("Streak", back_populates="user", uselist=False)

    def to_dict(self, include_stats=False):
        data = {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "avatar_url": self.avatar_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_stats:
            data["total_debates"] = self.debates.count()
            scores = [s.total for s in self.scores.all()]
            data["avg_score"] = round(sum(scores) / len(scores), 1) if scores else 0
            data["streak"] = self.streak.current_streak if self.streak else 0
        return data
