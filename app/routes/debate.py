from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.debate import Debate
from app.models.message import Message
from app.models.score import Score
from app.services import ai_service
from app.services.streak_service import update_streak
from app.services.leaderboard_service import update_leaderboard

debate_bp = Blueprint("debate", __name__)

PREDEFINED_TOPICS = {
    "Technology": [
        "Artificial Intelligence will eliminate more jobs than it creates",
        "Social media does more harm than good",
        "Cryptocurrency should replace traditional currency",
        "Privacy is more important than national security",
    ],
    "Politics": [
        "Democracy is the best form of government",
        "Universal basic income should be implemented globally",
        "Border restrictions should be eliminated",
        "Capital punishment should be abolished worldwide",
    ],
    "Ethics": [
        "Genetic engineering of humans should be permitted",
        "Animals have the same rights as humans",
        "Euthanasia should be legalized",
        "Corporate social responsibility should be legally mandatory",
    ],
    "Business": [
        "Remote work is more productive than office work",
        "Startups are better workplaces than corporations",
        "Globalization harms developing nations",
        "CEOs are overpaid relative to their contributions",
    ],
}


@debate_bp.route("/topics", methods=["GET"])
def get_topics():
    return jsonify({"topics": PREDEFINED_TOPICS}), 200


@debate_bp.route("/start", methods=["POST"])
@jwt_required()
def start_debate():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    topic = (data.get("topic") or "").strip()
    category = data.get("category", "Custom")
    difficulty = data.get("difficulty", "Intermediate")
    user_stance = data.get("user_stance", "For")

    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    if difficulty not in ["Beginner", "Intermediate", "Expert"]:
        difficulty = "Intermediate"
    if user_stance not in ["For", "Against"]:
        user_stance = "For"

    ai_stance = "Against" if user_stance == "For" else "For"

    debate = Debate(
        user_id=user_id,
        topic=topic,
        category=category,
        difficulty=difficulty,
        user_stance=user_stance,
        ai_stance=ai_stance,
        status="active",
    )
    db.session.add(debate)
    db.session.commit()

    # AI opening statement (uses public function, not private _hf_generate)
    try:
        ai_opening = ai_service.generate_opening(
            topic=topic, ai_stance=ai_stance, difficulty=difficulty
        )
    except Exception as e:
        print(f"[Debate Start] AI opening error: {e}")
        ai_opening = f"I am here to challenge your position that {topic.lower()}. Let the debate begin!"

    ai_msg = Message(debate_id=debate.id, sender="ai", content=ai_opening)
    db.session.add(ai_msg)
    db.session.commit()

    return jsonify({
        "debate": debate.to_dict(),
        "ai_opening": ai_opening,
    }), 201


@debate_bp.route("/message", methods=["POST"])
@jwt_required()
def send_message():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    debate_id = data.get("debate_id")
    user_text = (data.get("message") or "").strip()

    if not debate_id or not user_text:
        return jsonify({"error": "debate_id and message are required"}), 400

    debate = Debate.query.filter_by(id=debate_id, user_id=user_id, status="active").first()
    if not debate:
        return jsonify({"error": "Active debate not found"}), 404

    # Save user message
    user_msg = Message(debate_id=debate.id, sender="user", content=user_text)
    db.session.add(user_msg)
    debate.total_turns = (debate.total_turns or 0) + 1

    # Get full history for AI context
    history = [{"sender": m.sender, "content": m.content} for m in debate.messages]

    # Generate AI counter-argument
    try:
        ai_reply = ai_service.generate_counter_argument(
            topic=debate.topic,
            user_stance=debate.user_stance,
            ai_stance=debate.ai_stance,
            user_message=user_text,
            history=history,
            difficulty=debate.difficulty,
        )
    except Exception as e:
        print(f"[Debate Message] Counter-arg error: {e}")
        ai_reply = "Your argument has merit, but consider this: the opposing viewpoint presents equally compelling evidence that challenges your conclusion."

    # Save AI message
    ai_msg = Message(debate_id=debate.id, sender="ai", content=ai_reply)
    db.session.add(ai_msg)

    # Score user response
    try:
        scores_raw = ai_service.score_response(user_text, debate.topic, debate.difficulty)
    except Exception as e:
        print(f"[Debate Message] Scoring error: {e}")
        scores_raw = {"clarity": 6.0, "logic": 6.0, "evidence": 5.0, "confidence": 6.0, "total": 57.5}

    # Detect fallacies (always local, no AI needed)
    fallacies = ai_service.detect_fallacies(user_text)

    # Improvement suggestions
    try:
        improvement_data = ai_service.improve_argument(user_text, debate.topic)
    except Exception as e:
        print(f"[Debate Message] Improve error: {e}")
        improvement_data = {
            "rewritten": user_text,
            "tips": [
                "Support your claim with specific data or statistics.",
                "State your conclusion clearly at the end.",
                "Anticipate counterarguments and address them proactively."
            ]
        }

    # Save score record
    score = Score(
        debate_id=debate.id,
        user_id=user_id,
        turn_number=debate.total_turns,
        clarity=scores_raw["clarity"],
        logic=scores_raw["logic"],
        evidence=scores_raw["evidence"],
        confidence=scores_raw["confidence"],
        total=scores_raw["total"],
        fallacies=[f["name"] for f in fallacies],
        improvement=str(improvement_data.get("tips", [])),
        rewritten=improvement_data.get("rewritten", ""),
    )
    db.session.add(score)
    db.session.commit()

    return jsonify({
        "ai_response": ai_reply,
        "score": score.to_dict(),
        "fallacies": fallacies,
        "improvement": improvement_data,
        "turn": debate.total_turns,
    }), 200


@debate_bp.route("/end", methods=["POST"])
@jwt_required()
def end_debate():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    debate_id = data.get("debate_id")

    if not debate_id:
        return jsonify({"error": "debate_id is required"}), 400

    debate = Debate.query.filter_by(id=debate_id, user_id=user_id, status="active").first()
    if not debate:
        return jsonify({"error": "Active debate not found"}), 404

    # Gather scores and messages
    all_scores = [s.to_dict() for s in debate.scores]
    all_messages = [{"sender": m.sender, "content": m.content} for m in debate.messages]

    # Generate summary — always returns something (fallback guaranteed)
    try:
        summary_data = ai_service.generate_debate_summary(
            topic=debate.topic,
            user_stance=debate.user_stance,
            ai_stance=debate.ai_stance,
            messages=all_messages,
            user_scores=all_scores,
        )
    except Exception as e:
        print(f"[Debate End] Summary error: {e}")
        avg = (sum(s["total"] for s in all_scores) / len(all_scores)) if all_scores else 50
        winner = "user" if avg >= 60 else ("draw" if avg >= 45 else "ai")
        summary_data = {
            "winner": winner, "avg_score": round(avg, 1),
            "user_summary": f"You argued {debate.user_stance} on '{debate.topic}'.",
            "ai_summary": f"AI argued {debate.ai_stance} consistently.",
            "user_strengths": ["Engaged well", "Clear arguments"],
            "user_weaknesses": ["Could use more evidence", "Needs stronger structure"],
            "improvement_plan": ai_service._default_improvement_plan(),
            "overall_feedback": f"Good debate! You scored {avg:.1f}/100."
        }

    winner = summary_data.get("winner", "draw")
    debate.status = "completed"
    debate.winner = winner
    debate.summary = str(summary_data)
    debate.ended_at = datetime.now(timezone.utc)
    db.session.commit()

    # Update streak and leaderboard
    streak_info = update_streak(user_id)
    avg_score = summary_data.get("avg_score", 0)
    update_leaderboard(user_id, avg_score, winner)

    return jsonify({
        "debate": debate.to_dict(),
        "summary": summary_data,
        "streak": streak_info,
    }), 200


@debate_bp.route("/history", methods=["GET"])
@jwt_required()
def debate_history():
    user_id = int(get_jwt_identity())
    debates = Debate.query.filter_by(user_id=user_id).order_by(Debate.created_at.desc()).limit(20).all()
    return jsonify({"debates": [d.to_dict() for d in debates]}), 200


@debate_bp.route("/<int:debate_id>/messages", methods=["GET"])
@jwt_required()
def get_messages(debate_id):
    user_id = int(get_jwt_identity())
    debate = Debate.query.filter_by(id=debate_id, user_id=user_id).first_or_404()
    messages = [m.to_dict() for m in debate.messages]
    return jsonify({"messages": messages}), 200
