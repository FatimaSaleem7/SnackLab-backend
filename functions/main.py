from flask import Flask, request, jsonify
from flask_cors import CORS
from firebase_functions import https_fn
from firebase_admin import initialize_app

initialize_app()

app = Flask(__name__)
CORS(app)

from db import (
    save_snack_session,
    get_user_snack_history,
    save_mission,
    get_user_missions,
    complete_mission,
)

from agents.utility_agent import score_snack
from agents.ingredient_agent import explain_ingredient, explain_multiple
from agents.menu_agent import (
    suggest_mission,
    bfs_find_healthy_snack,
    astar_find_balanced_snack
)

from gemini.gemini_client import call_gemini
from gemini.prompts import (
    mission_briefing_prompt,
    ingredient_story_prompt,
    utility_feedback_prompt
)

import random
import json
import re


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "SnackLab Backend Running"})


@app.route("/score-snack", methods=["POST"])
def score():
    data = request.get_json() or {}
    result = score_snack(data.get("ingredients", []))
    if "error" not in result:
        doc_id = save_snack_session(
            ingredients=data.get("ingredients", []),
            score_result=result,
            user_id=data.get("user_id")
        )
        result["session_id"] = doc_id
    return jsonify(result), 200


@app.route("/explain-ingredient", methods=["POST"])
def explain():
    data = request.get_json() or {}

    if "name" in data:
        return jsonify(explain_ingredient(data["name"]))

    if "names" in data:
        return jsonify({"results": explain_multiple(data["names"])})

    return jsonify({"error": "Send name or names"}), 400


@app.route("/suggest-mission", methods=["POST"])
def mission():
    data = request.get_json() or {}
    result = suggest_mission(
        past_snacks=data.get("past_snacks", []),
        exclude_mission_ids=data.get("completed_missions", [])
    )
    doc_id = save_mission(
        mission=result.get("mission", {}),
        user_id=data.get("user_id")
    )
    result["mission_doc_id"] = doc_id
    return jsonify(result), 200


@app.route("/user-history", methods=["GET"])
def user_history():
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id query param required"}), 400
    history = get_user_snack_history(user_id, limit=int(request.args.get("limit", 10)))
    return jsonify({"history": history}), 200


@app.route("/user-missions", methods=["GET"])
def user_missions():
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id query param required"}), 400
    return jsonify({"missions": get_user_missions(user_id)}), 200


@app.route("/complete-mission", methods=["POST"])
def mark_complete():
    data = request.get_json() or {}
    mission_id = data.get("mission_id")
    if not mission_id:
        return jsonify({"error": "mission_id required"}), 400
    complete_mission(mission_id)
    return jsonify({"success": True, "mission_id": mission_id}), 200


@app.route("/goal-bfs", methods=["GET"])
def goal_bfs():
    return jsonify(bfs_find_healthy_snack()), 200


@app.route("/goal-astar", methods=["GET"])
def goal_astar():
    return jsonify(astar_find_balanced_snack()), 200


# ======================================================
# FIXED: dynamic-missions (ROBUST VERSION)
# ======================================================

@app.route("/dynamic-missions", methods=["POST"])
def dynamic_missions():

    data = request.get_json() or {}

    past_snacks = data.get("past_snacks", [])
    completed = data.get("completed_missions", [])

    missions = []

    def safe_json(ai_text):
        """clean Gemini JSON safely"""
        clean = re.sub(r"```json|```", "", ai_text or "").strip()
        return json.loads(clean)

    # ==================================================
    # 1. KNN + GEMINI
    # ==================================================
    try:
        knn_result = suggest_mission(
            past_snacks=past_snacks,
            exclude_mission_ids=completed
        )

        prompt1 = mission_briefing_prompt(knn_result["mission"])
        ai1 = call_gemini(prompt1, temperature=1.0)

        obj1 = safe_json(ai1)

        missions.append({
            **obj1,
            "id": random.randint(1000, 9999),
            "algorithm": "KNN + Gemini",
            "recommended": True,
            "bgColor": "#FFF8D6",
            "accentColor": "#F5B700"
        })

    except Exception as e:
        print("KNN ERROR:", e)

    # ==================================================
    # 2. BFS
    # ==================================================
    try:
        bfs_result = bfs_find_healthy_snack()

        prompt2 = f"""
        Create a fun healthy snack mission.

        Inspired by:
        {bfs_result}

        Return JSON:
        {{
          "title": "...",
          "description": "...",
          "goal": "...",
          "difficulty": "easy/medium/hard",
          "emoji": "🍎",
          "reason": "...",
          "story": "..."
        }}
        """

        ai2 = call_gemini(prompt2, temperature=1.0)
        obj2 = safe_json(ai2)

        missions.append({
            **obj2,
            "id": random.randint(10000, 19999),
            "algorithm": "BFS",
            "bgColor": "#E8F5E9",
            "accentColor": "#43A047"
        })

    except Exception as e:
        print("BFS ERROR:", e)

    # ==================================================
    # 3. A*
    # ==================================================
    try:
        astar_result = astar_find_balanced_snack()

        prompt3 = f"""
        Create a balanced snack challenge.

        Inspired by:
        {astar_result}

        Return JSON:
        {{
          "title": "...",
          "description": "...",
          "goal": "...",
          "difficulty": "medium",
          "emoji": "⚡",
          "reason": "...",
          "story": "..."
        }}
        """

        ai3 = call_gemini(prompt3, temperature=1.0)
        obj3 = safe_json(ai3)

        missions.append({
            **obj3,
            "id": random.randint(20000, 29999),
            "algorithm": "A*",
            "bgColor": "#E3F2FD",
            "accentColor": "#1E88E5"
        })

    except Exception as e:
        print("A* ERROR:", e)

    # 🔥 IMPORTANT FIX: NEVER RETURN EMPTY
    if not missions:
        missions = [{
            "id": 1,
            "title": "Fruit Starter Mission",
            "description": "Build a simple healthy fruit snack",
            "goal": "Pick any 2 fruits",
            "difficulty": "easy",
            "emoji": "🍌",
            "reason": "Fallback mission",
            "story": "System fallback mission",
            "algorithm": "fallback",
            "bgColor": "#FFF8D6",
            "accentColor": "#F5B700",
            "recommended": True
        }]

    return jsonify({"missions": missions}), 200


@app.route("/gemini-mission", methods=["POST"])
def gemini_mission():

    data = request.get_json() or {}

    result = suggest_mission(
        past_snacks=data.get("past_snacks", []),
        exclude_mission_ids=data.get("completed_missions", [])
    )

    prompt = mission_briefing_prompt(result["mission"])
    story = call_gemini(prompt, temperature=0.8)

    return jsonify({
        "mission": result["mission"],
        "reason": result["reason"],
        "story": story
    }), 200


@app.route("/gemini-ingredient", methods=["POST"])
def gemini_ingredient():

    data = request.get_json() or {}
    basic = explain_ingredient(data.get("name"))

    if not basic.get("found"):
        return jsonify(basic)

    story = call_gemini(
        ingredient_story_prompt(basic),
        temperature=0.7
    )

    return jsonify({
        "ingredient": basic,
        "story": story
    }), 200


@app.route("/gemini-feedback", methods=["POST"])
def gemini_feedback():

    data = request.get_json() or {}

    result = score_snack(data.get("ingredients", []))

    if "error" in result:
        return jsonify(result), 400

    feedback = call_gemini(
        utility_feedback_prompt(
            ingredients=result["ingredients_used"],
            health_score=result["health_score"],
            quality=result["quality"]
        ),
        temperature=0.7
    )

    return jsonify({
        "score": result,
        "feedback": feedback
    }), 200

 # firebase wrapper
@https_fn.on_request()
def snacklab(req: https_fn.Request):
    with app.request_context(req.environ):
        return app.full_dispatch_request()

 #run local

if __name__ == "__main__":
    app.run(debug=True, port=5000)
