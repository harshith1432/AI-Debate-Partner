from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.user import User
from app.models.debate import Debate
from app.models.leaderboard import Leaderboard
from functools import wraps

admin_bp = Blueprint("admin", __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route("/users", methods=["GET"])
@admin_required
def get_users():
    users = User.query.order_by(User.created_at.desc()).all()
    result = []
    for u in users:
        data = u.to_dict(include_stats=True)
        lb = Leaderboard.query.filter_by(user_id=u.id).first()
        data["rank"] = lb.rank if lb else None
        data["total_score"] = lb.total_score if lb else 0
        result.append(data)
    return jsonify({"users": result, "total": len(result)}), 200


@admin_bp.route("/users/<int:user_id>", methods=["DELETE"])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == "admin":
        return jsonify({"error": "Cannot delete admin users"}), 403
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": f"User {user.email} deleted"}), 200


@admin_bp.route("/users/<int:user_id>/ban", methods=["POST"])
@admin_required
def ban_user(user_id):
    user = User.query.get_or_404(user_id)
    user.role = "banned"
    db.session.commit()
    return jsonify({"message": f"User {user.email} banned"}), 200


@admin_bp.route("/analytics", methods=["GET"])
@admin_required
def analytics():
    total_users = User.query.count()
    total_debates = Debate.query.count()
    completed = Debate.query.filter_by(status="completed").count()
    active = Debate.query.filter_by(status="active").count()
    total_scores = db.session.execute(
        db.select(db.func.avg(Leaderboard.total_score))
    ).scalar()
    return jsonify({
        "total_users": total_users,
        "total_debates": total_debates,
        "completed_debates": completed,
        "active_debates": active,
        "avg_platform_score": round(total_scores or 0, 1),
    }), 200
