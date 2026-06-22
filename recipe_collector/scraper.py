import requests
import sqlite3
import time

# Configuration

DB_NAME = "recipes.db"
MAX_CATEGORIES = 4
MAX_MEALS_PER_CATEGORY = 8
MAX_INGREDIENTS = 20
REQUEST_DELAY = 1

CATEGORIES_URL = "https://www.themealdb.com/api/json/v1/1/categories.php"
MEALS_BY_CATEGORY_URL = "https://www.themealdb.com/api/json/v1/1/filter.php?c={}"
MEAL_DETAILS_URL = "https://www.themealdb.com/api/json/v1/1/lookup.php?i={}"



# Network Utility

def safe_get(url, retries=3, timeout=10):
    """Safely perform GET request with retry handling"""
    for attempt in range(retries):
        try:
            return requests.get(url, timeout=timeout)
        except requests.exceptions.RequestException:
            print(f"⚠ Network issue ({attempt + 1}/{retries}) → retrying...")
            time.sleep(2)
    return None



# Database Utilities

def connect_db(db_name):
    return sqlite3.connect(db_name)


def insert_recipe(cursor, title, image, source_url):
    cursor.execute(
        """
        INSERT OR IGNORE INTO recipes
        (title, total_time, servings, image, source_url)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, "Not specified", "Not specified", image, source_url)
    )

    cursor.execute(
        "SELECT id FROM recipes WHERE source_url = ?",
        (source_url,)
    )
    row = cursor.fetchone()
    return row[0] if row else None


def insert_ingredients(cursor, recipe_id, meal):
    for i in range(1, MAX_INGREDIENTS + 1):
        ingredient = meal.get(f"strIngredient{i}")
        measure = meal.get(f"strMeasure{i}")

        if ingredient and ingredient.strip():
            item = f"{measure.strip()} {ingredient.strip()}".strip().lower()
            cursor.execute(
                "INSERT INTO ingredients (recipe_id, item) VALUES (?, ?)",
                (recipe_id, item)
            )


def insert_steps(cursor, recipe_id, instructions):
    steps = instructions.split(". ")
    for step_no, step in enumerate(steps, start=1):
        cursor.execute(
            "INSERT INTO steps (recipe_id, step_no, instruction) VALUES (?, ?, ?)",
            (recipe_id, step_no, step.strip())
        )



# Scraping Logic

def fetch_categories():
    response = safe_get(CATEGORIES_URL)
    if not response:
        print("Cannot reach TheMealDB API.")
        exit()
    return response.json().get("categories", [])


def fetch_meals_by_category(category_name):
    response = safe_get(MEALS_BY_CATEGORY_URL.format(category_name))
    if not response:
        return []
    return response.json().get("meals") or []


def fetch_meal_details(meal_id):
    response = safe_get(MEAL_DETAILS_URL.format(meal_id))
    if not response:
        return None
    meals = response.json().get("meals")
    return meals[0] if meals else None


# Main Execution Flow

def main():
    conn = connect_db(DB_NAME)
    cursor = conn.cursor()

    categories = fetch_categories()
    print(f"🍽 Categories found: {len(categories)}")

    added_recipes = 0

    for category in categories[:MAX_CATEGORIES]:
        category_name = category["strCategory"]
        print(f"\nCategory: {category_name}")

        meals = fetch_meals_by_category(category_name)

        for meal in meals[:MAX_MEALS_PER_CATEGORY]:
            meal_id = meal["idMeal"]
            details = fetch_meal_details(meal_id)

            if not details:
                print("Skipping meal (API issue)")
                continue

            title = details["strMeal"]
            image = details["strMealThumb"]
            source_url = f"https://www.themealdb.com/meal/{meal_id}"

            recipe_id = insert_recipe(cursor, title, image, source_url)
            if not recipe_id:
                continue

            insert_ingredients(cursor, recipe_id, details)
            insert_steps(cursor, recipe_id, details["strInstructions"])

            conn.commit()
            added_recipes += 1
            time.sleep(REQUEST_DELAY)

    conn.close()
    print(f"\n Successfully added {added_recipes} recipes")
    print("Scraping finished safely")


if __name__ == "__main__":
    main()
