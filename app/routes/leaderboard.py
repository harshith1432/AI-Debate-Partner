from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.leaderboard import Leaderboard

leaderboard_bp = Blueprint("leaderboard", __name__)


@leaderboard_bp.route("/", methods=["GET"])
def get_leaderboard():
    entries = (
        Leaderboard.query
        .order_by(Leaderboard.total_score.desc())
        .limit(50)
        .all()
    )
    return jsonify({"leaderboard": [e.to_dict() for e in entries]}), 200


@leaderboard_bp.route("/me", methods=["GET"])
@jwt_required()
def my_rank():
    user_id = int(get_jwt_identity())
    entry = Leaderboard.query.filter_by(user_id=user_id).first()
    if not entry:
        return jsonify({"rank": None, "message": "No debates completed yet"}), 200
    return jsonify(entry.to_dict()), 200
