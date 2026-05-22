# ============================================================
# FILE: ingredients_data.py (UPDATED VERSION)
# ============================================================

INGREDIENTS = [
    # name,         calories, hygiene, health, taste, cost,  category, karachi_fact, hygiene_tip, water_tip
    ("apple",            52,     9,      9,      8,     5,   "fruit",
     "Apples are commonly sold fresh in Karachi fruit markets like Saddar and Gulshan.",
     "Wash apple before eating even if it looks clean.",
     "Always use clean drinking water for washing fruits."),

    ("banana",           89,     9,      8,      9,     4,   "fruit",
     "Bananas are widely available in Karachi street stalls and markets.",
     "Bananas are usually safe; peel before eating.",
     "No water needed unless washing peel contact."),

    ("orange",           47,     9,      9,      7,     4,   "fruit",
     "Oranges are popular winter fruits in Karachi.",
     "Wash outer skin before peeling to avoid germs.",
     "Use filtered water for washing."),

    ("mango",            60,     8,      8,      10,    5,   "fruit",
     "Sindh and Punjab mangoes are very popular in Karachi summers.",
     "Wash thoroughly before cutting.",
     "Use clean water to remove pesticide residue."),

    ("grapes",           67,     7,      7,      9,     6,   "fruit",
     "Grapes are often sold in open Karachi markets.",
     "Soak in clean water before eating.",
     "Always rinse properly."),

    ("bread",           265,     8,      5,      7,     3,   "grain",
     "Bread is a daily breakfast item in Karachi homes.",
     "Keep covered to avoid dust contamination.",
     "No water required."),

    ("brown_bread",     247,     8,      8,      6,     4,   "grain",
     "Brown bread is gaining popularity in Karachi for health diets.",
     "Store in clean packaging.",
     "No water required."),

    ("rice",            206,     9,      6,      7,     2,   "grain",
     "Rice is a staple food in Karachi households.",
     "Wash rice before cooking.",
     "Use clean water for cooking."),

    ("oats",            389,     9,      9,      5,     3,   "grain",
     "Oats are popular in Karachi breakfast diets.",
     "Store in dry container.",
     "Use filtered water or milk."),

    ("milk",             61,     7,      8,      8,     4,   "dairy",
     "Milk is widely consumed in Karachi tea culture.",
     "Always boil milk before use.",
     "Use safe water for dilution if needed."),

    ("yogurt",           59,     7,      8,      8,     5,   "dairy",
     "Yogurt is commonly eaten with meals in Karachi.",
     "Store refrigerated to avoid bacteria growth.",
     "Use clean utensils."),

    ("cheese",          402,     7,      5,      9,     6,   "dairy",
     "Cheese is used in fast food across Karachi.",
     "Keep refrigerated at all times.",
     "No water required."),

    ("egg",             155,     6,      9,      8,     3,   "protein",
     "Eggs are a common breakfast in Karachi homes.",
     "Wash before cracking if shell is dirty.",
     "Use clean water when boiling."),

    ("chicken",         239,     5,      9,      9,     6,   "protein",
     "Chicken is widely sold in Karachi meat markets.",
     "Wash hands and tools after handling raw chicken.",
     "Use clean water during cooking."),

    ("lentils",         116,     9,      9,      6,     2,   "protein",
     "Lentils are a staple in Karachi households.",
     "Wash before cooking.",
     "Use clean water for boiling."),

    ("peanuts",         567,     8,      7,      9,     3,   "protein",
     "Peanuts are popular snacks in Karachi.",
     "Store in dry place.",
     "No water required."),

    ("tomato",           18,     8,      9,      7,     3,   "vegetable",
     "Tomatoes are widely used in Karachi cooking.",
     "Wash thoroughly before cutting.",
     "Use clean water."),

    ("cucumber",         16,     8,      9,      6,     3,   "vegetable",
     "Cucumbers are commonly eaten in Karachi salads.",
     "Wash peel before slicing.",
     "Use filtered water."),

    ("carrot",           41,     8,      9,      7,     3,   "vegetable",
     "Carrots are used in salads and cooking in Karachi.",
     "Scrub before cutting.",
     "Use clean water."),

    ("spinach",          23,     7,      10,     5,     3,   "vegetable",
     "Spinach is widely cooked in Karachi homes.",
     "Wash thoroughly to remove soil.",
     "Use clean water repeatedly."),

    ("potato",           77,     8,      6,      8,     2,   "vegetable",
     "Potatoes are a staple ingredient in Karachi kitchens.",
     "Wash before peeling.",
     "Use clean water."),

    ("chips",           536,     6,      2,      9,     4,   "junk",
     "Chips are popular street snacks in Karachi.",
     "Check packaging hygiene before eating.",
     "No water required."),

    ("biscuits",        502,     7,      2,      8,     4,   "junk",
     "Biscuits are common tea-time snacks in Karachi.",
     "Store in sealed container.",
     "No water required."),

    ("candy",           394,     8,      1,      9,     4,   "junk",
     "Candy is widely sold in Karachi shops.",
     "Ensure packaging is sealed.",
     "No water required."),

    ("soda",             41,     8,      1,      8,     4,   "junk",
     "Soda drinks are popular in Karachi heat.",
     "Check bottle seal before drinking.",
     "Prefer chilled clean water base."),

    ("juice",            46,     6,      5,      9,     5,   "beverage",
     "Juices are common in Karachi juice stalls.",
     "Prefer freshly prepared juice.",
     "Use filtered water or ice."),

    ("water",             0,    10,     10,      5,     1,   "beverage",
     "Clean water is essential in Karachi due to heat.",
     "Always drink filtered or boiled water.",
     "Ensure filtration before drinking."),

    ("honey",           304,     9,      6,      9,     5,   "condiment",
     "Honey is used in traditional Karachi diets.",
     "Check for purity before use.",
     "No water required."),

    ("salt",              0,     9,      5,      7,     1,   "condiment",
     "Salt is a basic ingredient in Karachi cooking.",
     "Store in dry container.",
     "Use clean water in food prep."),

    ("sugar",           387,     9,      2,      9,     2,   "condiment",
     "Sugar is widely used in Karachi tea culture.",
     "Store in dry sealed jar.",
     "Use clean water when dissolving."),
]

# Column names updated
COLUMNS = [
    "name", "calories", "hygiene_score", "health_score",
    "taste_score", "cost_score", "category",
    "karachi_fact", "hygiene_tip", "water_tip"
]

# -------------------------------------------------------
# Helper: get ingredient dict by name
# -------------------------------------------------------
def get_ingredient(name: str):
    name = name.lower().strip()
    for row in INGREDIENTS:
        if row[0] == name:
            return dict(zip(COLUMNS, row))
    return None

# -------------------------------------------------------
# Helper: get all ingredients as list of dicts
# (like df.to_dict() in your lab)
# -------------------------------------------------------
def get_all_ingredients():
    return [dict(zip(COLUMNS, row)) for row in INGREDIENTS]


# -------------------------------------------------------
# Quick test — run this file directly to check the data
# python ingredients_data.py
# -------------------------------------------------------
if __name__ == "__main__":
    print("=== All ingredients ===")
    for ing in get_all_ingredients():
        print(ing)

    print("\n=== Lookup test: apple ===")
    print(get_ingredient("apple"))

    print("\n=== Lookup test: chips ===")
    print(get_ingredient("chips"))

    print("\n=== Lookup test: unknown ===")
    print(get_ingredient("pizza"))
