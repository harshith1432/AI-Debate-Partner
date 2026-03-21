import os
import json
import re
import time
import requests as _requests

HF_API_KEY = os.getenv("HF_API_KEY", "")

# Primary + fallback models — Using v0.2 as v0.3 is currently 410 Gone on some endpoints
MODELS = [
    "mistralai/Mistral-7B-Instruct-v0.2",
    "HuggingFaceH4/zephyr-7b-beta",
    "microsoft/Phi-3-mini-4k-instruct",
]

HEADERS = {
    "Authorization": f"Bearer {HF_API_KEY}",
    "Content-Type": "application/json"
}

DIFFICULTY_SETTINGS = {
    "Beginner":     {"max_tokens": 180, "temp": 0.6},
    "Intermediate": {"max_tokens": 280, "temp": 0.75},
    "Expert":       {"max_tokens": 400, "temp": 0.85},
}

FALLACY_PATTERNS = {
    "Ad Hominem": [
        r"\byou (are|seem|look|sound)\b",
        r"\bidiot\b", r"\bstupid\b", r"\bfool\b", r"\bmoron\b",
    ],
    "Strawman": [
        r"\byou (said|claim|think|believe) that .{0,30} (means|implies|is)\b",
        r"\bmisrepresent\b",
    ],
    "Slippery Slope": [
        r"\bif .{0,40} then .{0,40} will (inevitably|certainly|surely)\b",
        r"\bdomino\b",
        r"\bleads to\b.{0,30}\bdestruction\b",
    ],
    "False Cause": [
        r"\bjust because\b",
        r"\bcauses\b.{0,30}\bproves\b",
    ],
    "Appeal to Authority": [
        r"\beveryone knows\b",
        r"\bexperts (all )?say\b",
    ],
    "False Dichotomy": [
        r"\beither .{0,30} or\b",
        r"\bonly two (options|choices|ways)\b",
    ],
}


def _hf_generate(prompt: str, max_tokens: int = 280, temperature: float = 0.75,
                  retries: int = 2) -> str:
    """Call HuggingFace Inference API with retry + fallback."""
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": max_tokens,
            "temperature": temperature,
            "return_full_text": False,
            "do_sample": True,
            "repetition_penalty": 1.15,
        }
    }

    for model in MODELS:
        url = f"https://api-inference.huggingface.co/models/{model}"
        for attempt in range(retries + 1):
            try:
                resp = _requests.post(url, headers=HEADERS, json=payload, timeout=50)
                if resp.status_code == 503:
                    # Model loading — wait and retry
                    try:
                        wait_data = resp.json()
                        wait = wait_data.get("estimated_time", 20)
                    except:
                        wait = 20
                    print(f"[HF] Model {model} loading, waiting {wait:.1f}s...")
                    time.sleep(min(float(wait), 25))
                    continue
                if resp.status_code == 429:
                    print(f"[HF] Rate limited, waiting 10s...")
                    time.sleep(10)
                    continue
                if resp.status_code == 410:
                    print(f"[HF] Model {model} is 410 Gone. Switching model...")
                    break # Break to next model
                
                resp.raise_for_status()
                result = resp.json()
                if isinstance(result, list) and result:
                    text = result[0].get("generated_text", "").strip()
                    if text:
                        # Clean up — remove the prompt echo if present
                        if "[/INST]" in text:
                            text = text.split("[/INST]")[-1].strip()
                        if "<|assistant|>" in text:
                            text = text.split("<|assistant|>")[-1].strip()
                        return text
                elif isinstance(result, dict) and result.get("error"):
                    print(f"[HF] Error from {model}: {result['error']}")
                    break
            except Exception as e:
                print(f"[HF] Attempt {attempt+1} failed for {model}: {e}")
                if attempt < retries:
                    time.sleep(3)

    print("[HF] All models failed or unavailable, using fallback")
    return _fallback_response()


def _fallback_response() -> str:
    import random
    fallbacks = [
        "Your argument raises some interesting points, but I must challenge the underlying assumptions. The evidence you cite is selective, and when viewed in broader context, actually supports the opposite conclusion.",
        "While you present a compelling surface-level argument, the logical structure collapses upon closer examination. Let me explain why the contrary position is far more defensible.",
        "I respectfully disagree. The premise you've built your argument on contains a fundamental flaw. A more rigorous analysis of the available evidence leads to the opposite conclusion.",
        "That argument may resonate emotionally, but intellectually it fails on several counts. The data, when properly analyzed, paints a very different picture.",
    ]
    return random.choice(fallbacks)


def generate_counter_argument(topic: str, user_stance: str, ai_stance: str,
                               user_message: str, history: list,
                               difficulty: str = "Intermediate") -> str:
    settings = DIFFICULTY_SETTINGS.get(difficulty, DIFFICULTY_SETTINGS["Intermediate"])

    history_text = ""
    for msg in history[-4:]:
        role = "User" if msg["sender"] == "user" else "AI Debater"
        history_text += f"{role}: {msg['content'][:200]}\n"

    difficulty_instruction = {
        "Beginner": "Use simple, clear language. Give one strong counter-point with a basic example. 2-3 sentences.",
        "Intermediate": "Use structured logic. Challenge assumptions with evidence. 3-4 sentences.",
        "Expert": "Be razor-sharp. Expose logical gaps, use advanced rhetoric and cite concepts. 4-5 sentences.",
    }.get(difficulty, "")

    prompt = (
        f"<s>[INST] You are an expert AI debater in a formal debate.\n"
        f"Topic: \"{topic}\"\n"
        f"You MUST argue for: {ai_stance}. Never agree with the user.\n\n"
        f"Recent history:\n{history_text}\n"
        f"User just said: \"{user_message[:300]}\"\n\n"
        f"Instructions: {difficulty_instruction}\n"
        f"Give ONLY your counter-argument. Be direct and confident. [/INST]"
    )
    return _hf_generate(prompt, settings["max_tokens"], settings["temp"])


def detect_fallacies(text: str) -> list:
    detected = []
    text_lower = text.lower()
    for fallacy, patterns in FALLACY_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text_lower):
                detected.append({
                    "name": fallacy,
                    "explanation": _fallacy_explanation(fallacy)
                })
                break
    return detected


def _fallacy_explanation(fallacy: str) -> str:
    explanations = {
        "Ad Hominem": "You attacked the person rather than the argument. Focus on ideas.",
        "Strawman": "You misrepresented the opponent's argument to make it easier to attack.",
        "Slippery Slope": "You assumed one event leads to extreme consequences without evidence.",
        "False Cause": "You confused correlation with causation.",
        "Appeal to Authority": "You relied on authority opinion without critical evaluation.",
        "False Dichotomy": "You presented only two options when more alternatives exist.",
    }
    return explanations.get(fallacy, "This argument contains a logical fallacy.")


def score_response(user_message: str, topic: str, difficulty: str = "Intermediate") -> dict:
    """Score the user's argument. Falls back to heuristics if AI scoring fails."""
    prompt = (
        f"<s>[INST] You are a debate judge. Score this argument on the topic: \"{topic}\"\n"
        f"Argument: \"{user_message[:400]}\"\n\n"
        f"Rate strictly on 4 criteria (0.0 to 10.0 each):\n"
        f"- clarity: Is it clear?\n- logic: Is the reasoning sound?\n- evidence: Are facts/examples used?\n- confidence: Is it assertive?\n\n"
        f"Respond with ONLY valid JSON, nothing else:\n"
        f"{{\"clarity\": X.X, \"logic\": X.X, \"evidence\": X.X, \"confidence\": X.X}} [/INST]"
    )
    result = _hf_generate(prompt, max_tokens=60, temperature=0.2)
    try:
        json_match = re.search(r'\{[^}]+\}', result)
        if json_match:
            scores = json.loads(json_match.group())
            # Use 0.0 as default for all score parts
            c = min(10.0, max(0.0, float(scores.get("clarity") or 0.0)))
            l = min(10.0, max(0.0, float(scores.get("logic") or 0.0)))
            e = min(10.0, max(0.0, float(scores.get("evidence") or 0.0)))
            cf = min(10.0, max(0.0, float(scores.get("confidence") or 0.0)))
            total = round((c + l + e + cf) / 4 * 10, 1)
            return {"clarity": round(c,1), "logic": round(l,1),
                    "evidence": round(e,1), "confidence": round(cf,1), "total": total}
    except Exception as ex:
        print(f"[Score Parse Error] {ex} | Raw: {result[:200]}")

    # Heuristic fallback
    word_count = len(user_message.split())
    had_numbers = bool(re.search(r'\d+', user_message))
    had_because = bool(re.search(r'\bbecause\b|\bsince\b|\bthus\b|\btherefore\b', user_message.lower()))
    base = min(7.5, 3.5 + word_count * 0.08)
    c = round(base + (0.5 if had_because else 0), 1)
    l = round(base + (0.5 if had_because else -0.3), 1)
    e = round(base + (1.0 if had_numbers else -0.5), 1)
    cf = round(base, 1)
    for v in [c, l, e, cf]:
        v = min(9.9, max(3.0, v))
    total = round((c + l + e + cf) / 4 * 10, 1)
    return {"clarity": c, "logic": l, "evidence": e, "confidence": cf, "total": total}


def improve_argument(user_message: str, topic: str) -> dict:
    prompt = (
        f"<s>[INST] You are a debate coach. Improve this argument about: \"{topic}\"\n"
        f"Original: \"{user_message[:300]}\"\n\n"
        f"Provide:\n1. A rewritten stronger version (2-3 sentences)\n2. Three specific tips\n\n"
        f"Respond ONLY as valid JSON:\n"
        f"{{\"rewritten\": \"...\", \"tips\": [\"tip1\", \"tip2\", \"tip3\"]}} [/INST]"
    )
    result = _hf_generate(prompt, max_tokens=250, temperature=0.55)
    try:
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            if data.get("rewritten") and data.get("tips"):
                return {"rewritten": data["rewritten"], "tips": data["tips"][:3]}
    except Exception as ex:
        print(f"[Improve Parse Error] {ex}")

    # Heuristic fallback improvement
    words = user_message.split()
    opening = " ".join(words[:8]) if words else user_message
    return {
        "rewritten": (
            f"A stronger opening: '{opening}...' — supported by concrete evidence. "
            f"The data clearly demonstrates that {topic.lower()}, as evidenced by multiple peer-reviewed studies and real-world outcomes."
        ),
        "tips": [
            "Open with a bold, direct claim that states your position immediately.",
            "Back every claim with a specific statistic, study, or real-world example.",
            "End each argument with a clear logical conclusion that ties evidence to your stance."
        ]
    }


def generate_debate_summary(topic: str, user_stance: str, ai_stance: str,
                             messages: list, user_scores: list) -> dict:
    # Use OR 0 guard for score aggregation to prevent NoneType error in division
    valid_scores = [float(s.get("total") or 0.0) for s in user_scores]
    avg_score = (sum(valid_scores) / len(valid_scores)) if valid_scores else 0.0

    history_text = ""
    for msg in messages[-8:]:
        role = "User" if msg["sender"] == "user" else "AI"
        history_text += f"{role}: {msg['content'][:150]}...\n"

    prompt = (
        f"<s>[INST] You are a neutral debate judge. Topic: \"{topic}\"\n"
        f"User argued: {user_stance} | AI argued: {ai_stance}\n"
        f"User avg score: {avg_score:.1f}/100\n\n"
        f"Debate excerpts:\n{history_text}\n"
        f"Provide a final verdict as valid JSON with these exact keys:\n"
        f"winner (\"user\", \"ai\", or \"draw\"), user_summary (string), ai_summary (string), "
        f"user_strengths (list of 2 strings), user_weaknesses (list of 2 strings), "
        f"improvement_plan (list of 3 strings), overall_feedback (string)\n\n"
        f"Respond ONLY with valid JSON. [/INST]"
    )
    result = _hf_generate(prompt, max_tokens=500, temperature=0.45)
    try:
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            winner = data.get("winner", "draw")
            if winner not in ["user", "ai", "draw"]:
                winner = "user" if avg_score >= 60 else "ai"
            data["winner"] = winner
            data["avg_score"] = round(avg_score, 1)
            # Ensure required fields
            if not data.get("improvement_plan"):
                data["improvement_plan"] = _default_improvement_plan()
            if not data.get("user_strengths"):
                data["user_strengths"] = ["Engaged consistently", "Showed logical thinking"]
            if not data.get("user_weaknesses"):
                data["user_weaknesses"] = ["Could use more evidence", "Arguments needed stronger structure"]
            return data
    except Exception as ex:
        print(f"[Summary Parse Error] {ex} | Raw: {result[:300]}")

    # Full fallback summary
    winner = "user" if avg_score >= 60 else ("draw" if avg_score >= 45 else "ai")
    return {
        "winner": winner,
        "avg_score": round(avg_score, 1),
        "user_summary": f"The user argued {user_stance} on '{topic}' with an average score of {avg_score:.1f}/100.",
        "ai_summary": f"The AI consistently argued {ai_stance}, maintaining a logical and structured counter-position throughout.",
        "user_strengths": ["Showed engagement and persistence", "Demonstrated understanding of the topic"],
        "user_weaknesses": ["Arguments could use more specific evidence", "Logical structure could be strengthened"],
        "improvement_plan": _default_improvement_plan(),
        "overall_feedback": f"Great effort! You scored {avg_score:.1f}/100. Keep debating daily to improve your score and streak!"
    }


def _default_improvement_plan():
    return [
        "Research your topic thoroughly — use statistics, studies, and real examples before debating.",
        "Structure each argument as: Claim → Evidence → Reasoning → Conclusion.",
        "Practice confident delivery — avoid hedging words like 'maybe' or 'I think' and state your position boldly."
    ]


def generate_opening(topic: str, ai_stance: str, difficulty: str = "Intermediate") -> str:
    """Generate an AI opening statement for a debate."""
    settings = DIFFICULTY_SETTINGS.get(difficulty, DIFFICULTY_SETTINGS["Intermediate"])
    prompt = (
        f"<s>[INST] You are an expert debater. The debate topic is: \"{topic}\"\n"
        f"You are arguing: {ai_stance}. Give a confident, engaging opening statement.\n"
        f"Keep it to 2-3 sentences. Be direct and assertive. [/INST]"
    )
    result = _hf_generate(prompt, max_tokens=settings["max_tokens"], temperature=settings["temp"])
    if not result or len(result) < 10:
        stance_word = "strongly supports" if ai_stance == "For" else "fundamentally opposes"
        return (
            f"I {stance_word} the position that {topic.lower()}. "
            f"The evidence overwhelmingly favors this stance, and I intend to demonstrate that conclusively. "
            f"I look forward to a rigorous and enlightening debate."
        )
    return result
