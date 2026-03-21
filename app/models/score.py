from datetime import datetime, timezone
from app.extensions import db

class Score(db.Model):
    __tablename__ = "scores"

    id = db.Column(db.Integer, primary_key=True)
    debate_id = db.Column(db.Integer, db.ForeignKey("debates.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    turn_number = db.Column(db.Integer, default=1)
    clarity = db.Column(db.Float, default=0.0)
    logic = db.Column(db.Float, default=0.0)
    evidence = db.Column(db.Float, default=0.0)
    confidence = db.Column(db.Float, default=0.0)
    total = db.Column(db.Float, default=0.0)
    fallacies = db.Column(db.JSON, nullable=True)   # list of detected fallacy names
    improvement = db.Column(db.Text, nullable=True)
    rewritten = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    debate = db.relationship("Debate", back_populates="scores")
    user = db.relationship("User", back_populates="scores")

    def to_dict(self):
        return {
            "id": self.id,
            "debate_id": self.debate_id,
            "turn_number": self.turn_number,
            "clarity": self.clarity,
            "logic": self.logic,
            "evidence": self.evidence,
            "confidence": self.confidence,
            "total": self.total,
            "fallacies": self.fallacies or [],
            "improvement": self.improvement,
            "rewritten": self.rewritten,
        }
