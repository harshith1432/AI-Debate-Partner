from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.debate import Debate
from app.models.score import Score

share_bp = Blueprint("share", __name__)


@share_bp.route("/card/<int:debate_id>", methods=["GET"])
@jwt_required()
def share_card(debate_id):
    user_id = int(get_jwt_identity())
    debate = Debate.query.filter_by(id=debate_id, user_id=user_id).first_or_404()

    scores = debate.scores
    avg_score = round(sum(s.total for s in scores) / len(scores), 1) if scores else 0
    out_of = 100

    return jsonify({
        "debate_id": debate.id,
        "topic": debate.topic,
        "difficulty": debate.difficulty,
        "winner": debate.winner,
        "user_stance": debate.user_stance,
        "avg_score": avg_score,
        "out_of": out_of,
        "total_turns": debate.total_turns,
        "share_text": f"I scored {avg_score}/{out_of} in an AI Debate on '{debate.topic}' — Can you beat me? 🔥",
        "date": debate.ended_at.strftime("%B %d, %Y") if debate.ended_at else "",
    }), 200
