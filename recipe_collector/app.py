import streamlit as st
import sqlite3
import re
import base64


# Configuration

DB_NAME = "recipes.db"
BACKGROUND_IMAGE_PATH = r"C:\Users\Admin\recipe_collector\foody.jpg"

# EXTRA-LARGE UI SETTINGS
RECIPE_IMAGE_WIDTH = 400
BASE_FONT_SIZE = 24



# Utility Functions

def load_image_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def get_db_connection():
    return sqlite3.connect(DB_NAME)


# UI Styling

def apply_global_styles(image_base64):
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpeg;base64,{image_base64}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            border: 15px solid white;
        }}

        .main .block-container {{
            background: rgba(255, 255, 255, 0.25);
            backdrop-filter: blur(8px);
            border-radius: 20px;
            padding: 50px !important;
            margin-top: 40px;
        }}

        html, body, .stApp {{
            font-size: {BASE_FONT_SIZE}px;
        }}

        h1 {{
            font-size: 4rem !important;
        }}

        h2 {{
            font-size: 3.2rem !important;
        }}

        h3 {{
            font-size: 2.6rem !important;
        }}

        p, span, label, li, div {{
            font-size: 1.6rem !important;
            color: white !important;
            text-shadow: 2px 2px 5px rgba(0,0,0,0.7);
        }}

        .stRadio > div {{
            font-size: 1.6rem !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )



# Database Queries

def search_recipes_by_ingredient(cursor, ingredient):
    return cursor.execute(
        """
        SELECT DISTINCT r.id, r.title
        FROM recipes r
        JOIN ingredients i ON r.id = i.recipe_id
        WHERE lower(i.item) LIKE ?
        ORDER BY r.title
        """,
        (f"%{ingredient.lower()}%",)
    ).fetchall()


def get_recipe_details(cursor, recipe_id):
    return cursor.execute(
        """
        SELECT title, image, total_time, servings
        FROM recipes
        WHERE id = ?
        """,
        (recipe_id,)
    ).fetchone()


def get_ingredients(cursor, recipe_id):
    return cursor.execute(
        "SELECT item FROM ingredients WHERE recipe_id = ?",
        (recipe_id,)
    ).fetchall()


def get_steps(cursor, recipe_id):
    return cursor.execute(
        """
        SELECT step_no, instruction
        FROM steps
        WHERE recipe_id = ?
        ORDER BY step_no
        """,
        (recipe_id,)
    ).fetchall()



# UI Rendering

def render_header():
    st.title("🍽️ Recipe Collector Dashboard")
    st.caption("Web Scraping + SQLite + Search (Streamlit)")
    # COUNT NUMBER REMOVED (NO “41” ANYMORE)


def render_search_section(cursor):
    st.subheader("🔍 Search Recipes by Ingredient")

    ingredient = st.text_input(
        "Enter ingredient (e.g. chicken, garlic, rice)"
    )

    if not ingredient:
        return None

    recipes = search_recipes_by_ingredient(cursor, ingredient)

    if not recipes:
        st.warning("No recipes found.")
        return None

    st.success(f"Found {len(recipes)} recipe(s)")

    recipe_map = {title: rid for rid, title in recipes}

    selected_title = st.radio(
        "Select a recipe",
        options=list(recipe_map.keys()),
        index=0
    )

    return recipe_map[selected_title]


def render_recipe_section(cursor, recipe_id):
    recipe = get_recipe_details(cursor, recipe_id)
    if not recipe:
        return

    title, image, total_time, servings = recipe
    st.header(title)

    if image:
        st.image(image, width=RECIPE_IMAGE_WIDTH)

    col1, col2 = st.columns(2)
    if total_time:
        col1.write(f"⏱ {total_time}")
    if servings:
        col2.write(f"🍽 {servings}")

    st.subheader("🧂 Ingredients")
    for ing in get_ingredients(cursor, recipe_id):
        cleaned = re.sub(r"\s+", " ", ing[0]).strip()
        st.write("•", cleaned)

    st.subheader("👨‍🍳 Instructions")
    for step_no, instruction in get_steps(cursor, recipe_id):
        st.write(f"{step_no}. {instruction}")



# Main App

def main():
    st.set_page_config(
        page_title="Recipe Collector Dashboard",
        layout="wide"
    )

    image_base64 = load_image_base64(BACKGROUND_IMAGE_PATH)
    apply_global_styles(image_base64)

    conn = get_db_connection()
    cursor = conn.cursor()

    render_header()

    selected_recipe_id = render_search_section(cursor)
    if selected_recipe_id:
        render_recipe_section(cursor, selected_recipe_id)

    conn.close()


if __name__ == "__main__":
    main()
