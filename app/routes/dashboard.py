from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user import User
from app.models.debate import Debate
from app.models.score import Score
from app.models.streak import Streak
from app.models.leaderboard import Leaderboard

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_stats():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)

    total_debates = user.debates.count()
    completed = user.debates.filter_by(status="completed").all()
    wins = sum(1 for d in completed if d.winner == "user")
    losses = sum(1 for d in completed if d.winner == "ai")
    draws = sum(1 for d in completed if d.winner == "draw")

    all_scores = user.scores.all()
    # Robust avg_score Calculation with None guards
    total_val = sum((s.total or 0.0) for s in all_scores)
    avg_score = round(total_val / len(all_scores), 1) if all_scores else 0.0

    streak = Streak.query.filter_by(user_id=user_id).first()
    lb = Leaderboard.query.filter_by(user_id=user_id).first()

    return jsonify({
        "user": user.to_dict(),
        "total_debates": total_debates,
        "completed_debates": len(completed),
        "wins": wins,
        "losses": losses,
        "draws": draws,
        "win_rate": round((wins / len(completed)) * 100, 1) if completed and len(completed) > 0 else 0.0,
        "avg_score": avg_score,
        "streak": streak.to_dict() if streak else {"current_streak": 0, "longest_streak": 0},
        "rank": lb.rank if lb else None,
        "total_score": round(lb.total_score or 0.0, 1) if lb else 0.0,
    }), 200


@dashboard_bp.route("/history", methods=["GET"])
@jwt_required()
def get_history():
    user_id = int(get_jwt_identity())
    debates = (
        Debate.query
        .filter_by(user_id=user_id, status="completed")
        .order_by(Debate.created_at.desc())
        .limit(20)
        .all()
    )
    result = []
    for d in debates:
        best_score = max(((s.total or 0.0) for s in d.scores), default=0.0)
        result.append({**d.to_dict(), "best_score": round(best_score, 1)})
    return jsonify({"history": result}), 200


@dashboard_bp.route("/score-chart", methods=["GET"])
@jwt_required()
def score_chart():
    """Return last 30 turns' scores for charting."""
    user_id = int(get_jwt_identity())
    scores = (
        Score.query
        .filter_by(user_id=user_id)
        .order_by(Score.created_at.asc())
        .all()
    )
    chart_data = [
        {"turn": i + 1, 
         "total": s.total or 0.0, 
         "clarity": s.clarity or 0.0,
         "logic": s.logic or 0.0, 
         "evidence": s.evidence or 0.0, 
         "confidence": s.confidence or 0.0}
        for i, s in enumerate(scores[-30:])  # last 30 turns
    ]
    return jsonify({"chart_data": chart_data}), 200
