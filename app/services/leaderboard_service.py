from app.extensions import db


def update_leaderboard(user_id: int, score_total: float, winner: str = None) -> None:
    """Update (or create) a user's leaderboard entry after a debate."""
    from app.models.leaderboard import Leaderboard

    entry = Leaderboard.query.filter_by(user_id=user_id).first()
    if not entry:
        entry = Leaderboard(user_id=user_id)
        db.session.add(entry)

    # Use explicit or 0 guards to prevent NoneType errors from NULL entries
    entry.total_score = (entry.total_score or 0.0) + score_total
    entry.total_debates = (entry.total_debates or 0) + 1

    if winner == "user":
        entry.wins = (entry.wins or 0) + 1
    elif winner == "ai":
        entry.losses = (entry.losses or 0) + 1
    else:
        entry.draws = (entry.draws or 0) + 1

    # Fix division and comparison errors
    total = entry.total_debates or 1
    wins = entry.wins or 0
    if (entry.total_debates or 0) > 0:
        entry.win_rate = round((wins / total) * 100, 1)

    db.session.commit()
    _recalculate_ranks()


def _recalculate_ranks():
    """Recalculate ranks for all leaderboard entries."""
    from app.models.leaderboard import Leaderboard
    entries = Leaderboard.query.order_by(
        Leaderboard.total_score.desc(),
        Leaderboard.win_rate.desc()
    ).all()
    for i, entry in enumerate(entries, start=1):
        entry.rank = i
    db.session.commit()
