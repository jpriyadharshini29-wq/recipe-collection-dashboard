import sqlite3


# Configuration

DB_NAME = "recipes.db"



# Database Setup Functions

def create_recipes_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            total_time TEXT,
            servings TEXT,
            image TEXT,
            source_url TEXT UNIQUE
        );
    """)


def create_ingredients_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER,
            item TEXT,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id)
        );
    """)


def create_steps_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER,
            step_no INTEGER,
            instruction TEXT,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id)
        );
    """)



# Main Execution

def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    create_recipes_table(cursor)
    create_ingredients_table(cursor)
    create_steps_table(cursor)

    conn.commit()
    conn.close()

    print("Database created successfully")


if __name__ == "__main__":
    initialize_database()
