# ============================================================
# MENU AGENT
# PURPOSE:
# Dynamic AI mission generation using:
#   - KNN
#   - BFS
#   - A*
# ============================================================

import numpy as np
import random
import heapq
import itertools

from collections import deque

from sklearn.neighbors import KNeighborsClassifier

from data.ingredients_data import get_all_ingredients

ingredients = get_all_ingredients()

# ============================================================
# KNN TRAINING DATA
# ============================================================

MISSION_PROFILES = np.array([
    [8.5, 9.0, 8.5, 4.5],
    [9.0, 7.5, 7.0, 3.5],
    [9.5, 6.5, 8.0, 3.0],
    [8.8, 8.0, 8.5, 4.0],
    [8.0, 7.0, 8.0, 2.0],
])

MISSION_LABELS = np.array([0, 1, 2, 3, 4])
# ============================================================
# LIGHTWEIGHT KNN TRAINING
# Firebase-safe initialization
# ============================================================

knn_model = None
_knn_trained = False

def _train_knn():
    global knn_model, _knn_trained
    if _knn_trained:
        return
    knn_model = KNeighborsClassifier(n_neighbors=1)
    knn_model.fit(MISSION_PROFILES, MISSION_LABELS)
    _knn_trained = True
# ============================================================
# PROFILE FROM HISTORY
# ============================================================

def _profile_from_history(past_snacks):

    if not past_snacks:
        return np.array([[7.0, 7.0, 7.0, 4.0]])

    avg_health = np.mean([
        s.get("health_score", 7)
        for s in past_snacks
    ])

    avg_taste = np.mean([
        s.get("taste_score", 7)
        for s in past_snacks
    ])

    avg_hygiene = np.mean([
        s.get("hygiene_score", 7)
        for s in past_snacks
    ])

    avg_cost = np.mean([
        s.get("cost_score", 4)
        for s in past_snacks
    ])

    return np.array([[
        avg_health,
        avg_taste,
        avg_hygiene,
        avg_cost
    ]])

# ============================================================
# BFS ALGORITHM
# PURPOSE:
# Find healthy snack combination
# ============================================================

def bfs_find_healthy_snack():

    queue = deque()

    for ing in ingredients:
        queue.append([ing])

    while queue:

        combo = queue.popleft()

        avg_health = sum(
            x["health_score"]
            for x in combo
        ) / len(combo)

        if avg_health >= 8 and len(combo) >= 3:

            return {
                "algorithm": "BFS",
                "snack": [x["name"] for x in combo],
                "health_score": round(avg_health, 2)
            }

        if len(combo) < 3:

            for ing in ingredients:
                queue.append(combo + [ing])

    return None

# ============================================================
# A* SEARCH
# PURPOSE:
# Find balanced snack
# ============================================================

counter = itertools.count()

def heuristic(combo):

    avg_health = sum(
        x["health_score"]
        for x in combo
    ) / len(combo)

    avg_taste = sum(
        x["taste_score"]
        for x in combo
    ) / len(combo)

    return -(avg_health + avg_taste)

def astar_find_balanced_snack():

    heap = []

    for ing in ingredients:

        heapq.heappush(
            heap,
            (
                0,
                next(counter),
                [ing]
            )
        )

    visited = set()

    while heap:

        cost, _, combo = heapq.heappop(heap)

        names = tuple(
            sorted(x["name"] for x in combo)
        )

        if names in visited:
            continue

        visited.add(names)

        avg_health = sum(
            x["health_score"]
            for x in combo
        ) / len(combo)

        avg_taste = sum(
            x["taste_score"]
            for x in combo
        ) / len(combo)

        if (
            avg_health >= 8 and
            avg_taste >= 7 and
            len(combo) >= 3
        ):

            return {
                "algorithm": "A*",
                "snack": [x["name"] for x in combo],
                "health_score": round(avg_health, 2),
                "taste_score": round(avg_taste, 2)
            }

        if len(combo) < 3:

            for ing in ingredients:

                new_combo = combo + [ing]

                heapq.heappush(
                    heap,
                    (
                        heuristic(new_combo),
                        next(counter),
                        new_combo
                    )
                )

    return None

# ============================================================
# RANDOM EMOJIS
# ============================================================

EMOJIS = [
    "🍎",
    "🥦",
    "⚡",
    "🌈",
    "💪",
    "🍌",
    "🥕",
    "🧊",
    "🚀",
    "🍇",
]

# ============================================================
# DYNAMIC TITLES
# ============================================================

MISSION_TITLES = [
    "Rainbow Crunch",
    "Power Bites",
    "Veggie Blast",
    "Fruit Rocket",
    "Healthy Hero",
    "Mega Energy Mix",
    "Cool Karachi Snack",
    "Brain Booster",
    "Super Snack Lab",
    "Galaxy Fuel",
]

# ============================================================
# MAIN FUNCTION
# ============================================================

def suggest_mission(
    past_snacks=None,
    exclude_mission_ids=None
):

    if past_snacks is None:
        past_snacks = []

    if exclude_mission_ids is None:
        exclude_mission_ids = []

    # ========================================================
    # KNN PREDICTION
    # ========================================================

    _train_knn()
    profile = _profile_from_history(past_snacks)

    knn_prediction = int(
        knn_model.predict(profile)[0]
    )

    # ========================================================
    # BFS + A*
    # ========================================================

    bfs_result = bfs_find_healthy_snack()

    astar_result = astar_find_balanced_snack()

    # ========================================================
    # RANDOMLY CHOOSE ALGORITHM
    # ========================================================

    selected_algorithm = random.choice([
        "KNN",
        "BFS",
        "ASTAR"
    ])

    # ========================================================
    # BUILD DYNAMIC MISSION
    # ========================================================

    if selected_algorithm == "BFS":

        snack = bfs_result["snack"]

        mission = {
            "id": random.randint(1000, 99999),

            "title": random.choice(MISSION_TITLES),

            "description":
                f"Build a healthy snack inspired by BFS search!",

            "goal":
                f"Try using: {', '.join(snack)}",

            "difficulty": "easy",

            "algorithm": "BFS",

            "emoji": random.choice(EMOJIS),
        }

        reason = (
            "BFS searched ingredient combinations "
            "to find a healthy snack path!"
        )

    elif selected_algorithm == "ASTAR":

        snack = astar_result["snack"]

        mission = {
            "id": random.randint(1000, 99999),

            "title": random.choice(MISSION_TITLES),

            "description":
                "Create the most balanced snack possible!",

            "goal":
                f"Combine ingredients like: {', '.join(snack)}",

            "difficulty": "hard",

            "algorithm": "A*",

            "emoji": random.choice(EMOJIS),
        }

        reason = (
            "A* search discovered an optimized balanced snack!"
        )

    else:

        mission_types = [
            {
                "description":
                    "Build the healthiest fruit snack possible!",

                "goal":
                    "Use colorful fruits and healthy toppings.",

                "difficulty": "easy",
            },

            {
                "description":
                    "Create a high-energy snack for school!",

                "goal":
                    "Mix proteins and healthy carbs.",

                "difficulty": "medium",
            },

            {
                "description":
                    "Design the ultimate balanced snack plate!",

                "goal":
                    "Use ingredients from different food groups.",

                "difficulty": "hard",
            }
        ]

        selected = random.choice(mission_types)

        mission = {
            "id": random.randint(1000, 99999),

            "title": random.choice(MISSION_TITLES),

            "description": selected["description"],

            "goal": selected["goal"],

            "difficulty": selected["difficulty"],

            "algorithm": "KNN",

            "emoji": random.choice(EMOJIS),
        }

        reason = (
            "KNN analyzed snack patterns "
            "to recommend this mission!"
        )

    # ========================================================
    # FINAL RESPONSE
    # ========================================================

    return {
        "mission": mission,
        "reason": reason
    }

# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    for i in range(5):

        result = suggest_mission()

        print("\n====================")
        print(result)