import sqlite3


# Configuration

DB_NAME = "recipes.db"



# Database Query Logic

def search_recipes_by_ingredient(ingredient):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    query = """
        SELECT DISTINCT r.title
        FROM recipes r
        JOIN ingredients i ON r.id = i.recipe_id
        WHERE i.item LIKE ?
    """

    rows = cursor.execute(
        query,
        (f"%{ingredient}%",)
    ).fetchall()

    conn.close()
    return rows


# User Interaction

def main():
    ingredient = input("Enter ingredient to search: ").lower()
    results = search_recipes_by_ingredient(ingredient)

    if not results:
        print(" No recipes found")
        return

    print(" Recipes found:")
    for row in results:
        print("-", row[0])


if __name__ == "__main__":
    main()
