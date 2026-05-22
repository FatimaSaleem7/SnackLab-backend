from firebase_admin import firestore

_db = None


def get_db():
    global _db
    if _db is None:
        _db = firestore.client()
    return _db


# ── Snack Sessions ────────────────────────────────────────────────────────────

def save_snack_session(ingredients: list, score_result: dict, user_id: str = None) -> str:
    db = get_db()
    doc_ref = db.collection("snack_sessions").document()
    doc_ref.set({
        "user_id": user_id,
        "ingredients": ingredients,
        "score": score_result,
        "created_at": firestore.SERVER_TIMESTAMP,
    })
    return doc_ref.id


def get_user_snack_history(user_id: str, limit: int = 10) -> list:
    db = get_db()
    docs = (
        db.collection("snack_sessions")
        .where("user_id", "==", user_id)
        .order_by("created_at", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]


# ── Missions ──────────────────────────────────────────────────────────────────

def save_mission(mission: dict, user_id: str = None) -> str:
    db = get_db()
    doc_ref = db.collection("missions").document()
    doc_ref.set({
        "user_id": user_id,
        "mission": mission,
        "completed": False,
        "created_at": firestore.SERVER_TIMESTAMP,
    })
    return doc_ref.id


def get_user_missions(user_id: str) -> list:
    db = get_db()
    docs = (
        db.collection("missions")
        .where("user_id", "==", user_id)
        .stream()
    )
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]


def complete_mission(mission_id: str):
    db = get_db()
    db.collection("missions").document(mission_id).update({
        "completed": True,
        "completed_at": firestore.SERVER_TIMESTAMP,
    })
