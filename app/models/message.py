from datetime import datetime, timezone
from app.extensions import db

class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    debate_id = db.Column(db.Integer, db.ForeignKey("debates.id"), nullable=False, index=True)
    sender = db.Column(db.String(10), nullable=False)  # user | ai
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    debate = db.relationship("Debate", back_populates="messages")

    def to_dict(self):
        return {
            "id": self.id,
            "debate_id": self.debate_id,
            "sender": self.sender,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
