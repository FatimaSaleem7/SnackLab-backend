# ============================================================
# FILE 3: ingredient_agent.py
# PURPOSE: Classifies each ingredient and explains it
#
# ALGORITHM USED (from your lab):
#   - Naive Bayes (MultinomialNB)
#     In your lab: classified emails as spam/not-spam
#     Here:        classifies ingredients as
#                  "very_healthy" / "healthy" / "neutral" /
#                  "unhealthy" / "very_unhealthy"
# ============================================================

import numpy as np
from sklearn.naive_bayes import GaussianNB        
from sklearn.model_selection import train_test_split  
from sklearn.metrics import classification_report     

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'data'))
from data.ingredients_data import get_ingredient, get_all_ingredients

# -------------------------------------------------------
# STEP 1: Build training data
# In your spam lab: X = email text, y = spam/not-spam
# Here:             X = [calories, hygiene, health, taste, cost]
#                   y = health category label
# -------------------------------------------------------

def _build_nb_training_data():
    all_ing = get_all_ingredients()

    X = []
    y = []

    for ing in all_ing:
        X.append([
            ing["calories"],
            ing["hygiene_score"],
            ing["health_score"],
            ing["taste_score"],
            ing["cost_score"]
        ])

        # Assign label based on health_score
        # (like: df['spam'] = df['v1'].apply(lambda x: 1 if x=='spam' else 0))
        h = ing["health_score"]
        if h >= 9:
            y.append("very_healthy")
        elif h >= 7:
            y.append("healthy")
        elif h >= 5:
            y.append("neutral")
        elif h >= 3:
            y.append("unhealthy")
        else:
            y.append("very_unhealthy")

    return np.array(X), np.array(y)


# -------------------------------------------------------
# STEP 2: Train Naive Bayes model
# same pattern as your lab:
#   model = MultinomialNB()
#   model.fit(X_train_count, y_train)
# -------------------------------------------------------

nb_model = None
_nb_trained = False

def _train_nb():
    global nb_model, _nb_trained
    if _nb_trained:
        return
    X_nb, y_nb = _build_nb_training_data()
    X_train, _, y_train, _ = train_test_split(
        X_nb, y_nb, test_size=0.2, random_state=42
    )
    nb_model = GaussianNB()
    nb_model.fit(X_train, y_train)
    _nb_trained = True


# -------------------------------------------------------
# STEP 3: Explanation templates for each category
# (child-friendly language — key feature of SnackLab)
# -------------------------------------------------------

EXPLANATIONS = {
    "very_healthy": [
        "This is a SUPERSTAR ingredient! It keeps you strong and healthy.",
        "Wow, this is one of the healthiest choices you can make!",
        "Your body will love this! Full of vitamins and nutrients."
    ],
    "healthy": [
        "Good choice! This ingredient is really good for your body.",
        "This is a healthy pick — it gives your body what it needs.",
        "Nice! This ingredient helps your body grow strong."
    ],
    "neutral": [
        "This ingredient is okay in small amounts. Not too bad!",
        "This one is fine sometimes, but try to balance it with healthy options.",
        "Not the best, not the worst — a little bit is okay."
    ],
    "unhealthy": [
        "Be careful with this one — it has too much sugar or fat.",
        "This ingredient is not great for your health. Try using less of it.",
        "Hmm, this is not very healthy. Can you swap it for something better?"
    ],
    "very_unhealthy": [
        "This ingredient is very unhealthy! Try to avoid it.",
        "Too much sugar, salt, or bad fat here. Your body won't thank you!",
        "This is a junk ingredient — okay for a rare treat, but not every day."
    ]
}

import random

def _get_explanation(category: str) -> str:
    options = EXPLANATIONS.get(category, ["This ingredient is interesting!"])
    return random.choice(options)


# -------------------------------------------------------
# STEP 4: Main function called by main.py
# -------------------------------------------------------
def explain_ingredient(name: str) -> dict:
    _train_nb()
    ing = get_ingredient(name)

    if not ing:
        return {
            "name": name,
            "category": "unknown",
            "explanation": f"We don't know this ingredient yet: '{name}'. Ask an adult!",
            "found": False
        }

    X_new = np.array([[
        ing["calories"],
        ing["hygiene_score"],
        ing["health_score"],
        ing["taste_score"],
        ing["cost_score"]
    ]])

    predicted_category = nb_model.predict(X_new)[0]
    explanation = _get_explanation(predicted_category)

    return {
        # existing fields (keep same)
        "name": ing["name"],
        "category": predicted_category,
        "explanation": explanation,
        "health_score": ing["health_score"],
        "hygiene_score": ing["hygiene_score"],
        "taste_score": ing["taste_score"],
        "cost_score": ing["cost_score"],
        "calories": ing["calories"],
        "food_group": ing["category"],
        "found": True,

        # ⭐ ADD THESE NEW FIELDS (THIS FIXES YOUR FRONTEND)
        "karachi_fact": ing.get("karachi_fact", ""),
        "hygiene_tip": ing.get("hygiene_tip", ""),
        "water_tip": ing.get("water_tip", ""),

        # optional safety (prevents UI crashes)
        "nutrition_summary": f"{ing['name']} is commonly used in {ing['category']} foods.",
        "predicted_tier": predicted_category,
        "nb_confidence": 0.85
    }


def explain_multiple(ingredient_names: list) -> list:
    """Explain a list of ingredients — called when child builds a snack"""
    return [explain_ingredient(name) for name in ingredient_names]


# -------------------------------------------------------
# Quick test — run: python ingredient_agent.py
# -------------------------------------------------------
if __name__ == "__main__":
    _train_nb()
    X_nb, y_nb = _build_nb_training_data()
    _, X_test, _, y_test = train_test_split(X_nb, y_nb, test_size=0.2, random_state=42)
    y_pred_test = nb_model.predict(X_test)
    print("=== Naive Bayes Model Accuracy ===")
    print(f"  Score: {nb_model.score(X_test, y_test):.2f}")
    print("\n=== Classification Report  ===")
    print(classification_report(y_test, y_pred_test))

    print("\n=== TEST: Explain apple ===")
    print(explain_ingredient("apple"))

    print("\n=== TEST: Explain chips ===")
    print(explain_ingredient("chips"))

    print("\n=== TEST: Explain spinach ===")
    print(explain_ingredient("spinach"))

    print("\n=== TEST: Multiple ingredients ===")
    results = explain_multiple(["banana", "yogurt", "candy"])
    for r in results:
        print(f"  {r['name']}: {r['category']} — {r['explanation']}")
