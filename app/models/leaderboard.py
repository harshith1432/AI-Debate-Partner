from app.extensions import db

class Leaderboard(db.Model):
    __tablename__ = "leaderboard"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False, index=True)
    total_score = db.Column(db.Float, default=0.0)
    total_debates = db.Column(db.Integer, default=0)
    wins = db.Column(db.Integer, default=0)
    losses = db.Column(db.Integer, default=0)
    draws = db.Column(db.Integer, default=0)
    win_rate = db.Column(db.Float, default=0.0)
    rank = db.Column(db.Integer, nullable=True)

    user = db.relationship("User", backref="leaderboard_entry")

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "user_name": self.user.name if self.user else "Unknown",
            "total_score": round(self.total_score, 1),
            "total_debates": self.total_debates,
            "wins": self.wins,
            "losses": self.losses,
            "draws": self.draws,
            "win_rate": round(self.win_rate, 1),
            "rank": self.rank,
            "streak": self.user.streak.current_streak if self.user and self.user.streak else 0,
        }
