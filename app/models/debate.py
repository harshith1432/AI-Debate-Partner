from datetime import datetime, timezone
from app.extensions import db

class Debate(db.Model):
    __tablename__ = "debates"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    topic = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(100), default="Custom")
    difficulty = db.Column(db.String(20), default="Intermediate")  # Beginner | Intermediate | Expert
    user_stance = db.Column(db.String(50), default="For")          # For | Against
    ai_stance = db.Column(db.String(50), default="Against")
    status = db.Column(db.String(20), default="active")            # active | completed
    winner = db.Column(db.String(20), nullable=True)               # user | ai | draw
    summary = db.Column(db.Text, nullable=True)
    total_turns = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    ended_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    user = db.relationship("User", back_populates="debates")
    messages = db.relationship("Message", back_populates="debate", cascade="all, delete-orphan")
    scores = db.relationship("Score", back_populates="debate", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "topic": self.topic,
            "category": self.category,
            "difficulty": self.difficulty,
            "user_stance": self.user_stance,
            "ai_stance": self.ai_stance,
            "status": self.status,
            "winner": self.winner,
            "total_turns": self.total_turns,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
        }
