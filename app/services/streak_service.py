from datetime import date, timedelta, datetime, timezone
from app.extensions import db


def update_streak(user_id: int) -> dict:
    """Update user's streak after a debate. Returns current streak info."""
    from app.models.streak import Streak

    today = date.today()
    streak = Streak.query.filter_by(user_id=user_id).first()

    if not streak:
        streak = Streak(
            user_id=user_id,
            current_streak=1,
            longest_streak=1,
            last_debate_date=today,
        )
        db.session.add(streak)
    else:
        # Use defensive guards for current_streak
        current = streak.current_streak or 0
        
        if streak.last_debate_date is None:
            streak.current_streak = 1
        elif streak.last_debate_date == today:
            # Already debated today, no change
            pass
        elif streak.last_debate_date == today - timedelta(days=1):
            # Consecutive day — extend streak
            streak.current_streak = current + 1
        else:
            # Missed a day — reset streak
            streak.current_streak = 1

        streak.last_debate_date = today
        streak.longest_streak = max(streak.longest_streak or 0, streak.current_streak or 0)
        streak.updated_at = datetime.now(timezone.utc)

    db.session.commit()
    return streak.to_dict()
