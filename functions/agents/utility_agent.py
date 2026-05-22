import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn import tree

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.ingredients_data import get_ingredient, get_all_ingredients

QUALITY_LABELS = {0: "unhealthy", 1: "okay", 2: "great"}

regression_model = None
dt_model = None
trained = False


def _train_models():
    global regression_model, dt_model, trained

    if trained:
        return

    all_ing = get_all_ingredients()

    X = []
    y_reg = []
    y_clf = []

    for ing in all_ing:
        X.append([
            ing["calories"],
            ing["hygiene_score"],
            ing["taste_score"],
            ing["cost_score"]
        ])

        y_reg.append(ing["health_score"])

        if ing["health_score"] >= 8:
            y_clf.append(2)
        elif ing["health_score"] >= 5:
            y_clf.append(1)
        else:
            y_clf.append(0)

    X = np.array(X)
    y_reg = np.array(y_reg)
    y_clf = np.array(y_clf)

    regression_model = LinearRegression()
    regression_model.fit(X, y_reg)

    dt_model = tree.DecisionTreeClassifier()
    dt_model.fit(X, y_clf)

    trained = True


def get_models():
    _train_models()
    return regression_model, dt_model


def score_snack(ingredient_names: list):

    regression_model, dt_model = get_models()

    if not ingredient_names:
        return {"error": "No ingredients provided"}

    details = []
    not_found = []

    for name in ingredient_names:
        ing = get_ingredient(name)
        if ing:
            details.append(ing)
        else:
            not_found.append(name)

    if not details:
        return {"error": "No valid ingredients found"}

    avg_calories = np.mean([d["calories"] for d in details])
    avg_hygiene = np.mean([d["hygiene_score"] for d in details])
    avg_health = np.mean([d["health_score"] for d in details])
    avg_taste = np.mean([d["taste_score"] for d in details])
    avg_cost = np.mean([d["cost_score"] for d in details])

    X_new = np.array([[avg_calories, avg_hygiene, avg_taste, avg_cost]])

    predicted_health = float(regression_model.predict(X_new)[0])
    predicted_health = round(max(0, min(10, predicted_health)), 2)

    quality_code = int(dt_model.predict(X_new)[0])
    quality_label = QUALITY_LABELS.get(quality_code, "okay")

    return {
        "ingredients_used": [d["name"] for d in details],
        "ingredients_unknown": not_found,
        "health_score": round(avg_health, 1),
        "taste_score": round(avg_taste, 1),
        "hygiene_score": round(avg_hygiene, 1),
        "cost_score": round(avg_cost, 1),
        "predicted_health": predicted_health,
        "quality": quality_label,
        "details": details
    }
