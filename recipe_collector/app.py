import sqlite3
import json
import re
import random
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'recipe-collector-secret-2025'
DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'recipes.db')

# ─────────────────────────────────────────
# DATABASE
# ─────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            image TEXT,
            category TEXT DEFAULT 'Other',
            cuisine TEXT DEFAULT 'International',
            cook_time INTEGER DEFAULT 30,
            difficulty TEXT DEFAULT 'Medium',
            servings INTEGER DEFAULT 4,
            rating REAL DEFAULT 4.5,
            calories INTEGER DEFAULT 350,
            source_url TEXT,
            is_featured INTEGER DEFAULT 0,
            is_trending INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER,
            item TEXT,
            quantity TEXT,
            unit TEXT,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id)
        );

        CREATE TABLE IF NOT EXISTS steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER,
            step_no INTEGER,
            instruction TEXT,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id)
        );

        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER,
            added_at TEXT DEFAULT (datetime('now')),
            UNIQUE(recipe_id)
        );

        CREATE TABLE IF NOT EXISTS saved_recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER,
            saved_at TEXT DEFAULT (datetime('now')),
            UNIQUE(recipe_id)
        );

        CREATE TABLE IF NOT EXISTS meal_plan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT,
            meal_type TEXT,
            recipe_id INTEGER,
            week_start TEXT,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id)
        );

        CREATE TABLE IF NOT EXISTS shopping_list (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT NOT NULL,
            quantity TEXT,
            unit TEXT,
            completed INTEGER DEFAULT 0,
            added_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS nutrition (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER UNIQUE,
            calories INTEGER,
            protein TEXT,
            carbs TEXT,
            fat TEXT,
            fiber TEXT,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id)
        );
    """)
    conn.commit()
    conn.close()

def seed_data():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM recipes")
    count = cur.fetchone()[0]
    if count > 0:
        conn.close()
        return

    recipes = [
        {
            "title": "Creamy Tomato Pasta",
            "description": "A rich and comforting pasta dish with a velvety tomato cream sauce, fresh basil, and parmesan. Ready in 30 minutes!",
            "image": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=600&q=80",
            "category": "Dinner", "cuisine": "Italian", "cook_time": 30,
            "difficulty": "Easy", "servings": 4, "rating": 4.6, "calories": 420,
            "is_featured": 1, "is_trending": 1,
            "ingredients": [
                ("2 cups", "penne pasta"), ("1 can", "crushed tomatoes"),
                ("1 cup", "heavy cream"), ("3 cloves", "garlic"),
                ("1/2 cup", "parmesan cheese"), ("fresh", "basil leaves"),
                ("2 tbsp", "olive oil"), ("to taste", "salt and pepper")
            ],
            "steps": [
                "Cook pasta according to package directions until al dente. Reserve 1/2 cup pasta water.",
                "Heat olive oil in a large pan over medium heat. Sauté minced garlic for 1 minute.",
                "Add crushed tomatoes and simmer for 10 minutes, stirring occasionally.",
                "Pour in heavy cream and stir to combine. Season with salt and pepper.",
                "Add cooked pasta to the sauce, tossing to coat. Add pasta water if needed.",
                "Serve topped with parmesan cheese and fresh basil leaves."
            ],
            "nutrition": (420, "14g", "58g", "16g", "4g")
        },
        {
            "title": "Grilled Lemon Chicken",
            "description": "Juicy grilled chicken marinated in lemon, herbs, and garlic. Light, healthy, and bursting with Mediterranean flavors.",
            "image": "https://images.unsplash.com/photo-1598103442097-8b74394b95c7?w=600&q=80",
            "category": "Lunch", "cuisine": "Mediterranean", "cook_time": 45,
            "difficulty": "Medium", "servings": 4, "rating": 4.8, "calories": 280,
            "is_featured": 1, "is_trending": 1,
            "ingredients": [
                ("4 pieces", "chicken breast"), ("2", "lemons, juiced"),
                ("4 cloves", "garlic, minced"), ("2 tbsp", "olive oil"),
                ("1 tsp", "dried oregano"), ("1 tsp", "dried thyme"),
                ("to taste", "salt and pepper"), ("fresh", "parsley for garnish")
            ],
            "steps": [
                "Mix lemon juice, minced garlic, olive oil, oregano, thyme, salt, and pepper in a bowl.",
                "Marinate chicken breasts in the mixture for at least 30 minutes (or overnight).",
                "Preheat grill to medium-high heat. Oil the grates to prevent sticking.",
                "Grill chicken for 6-7 minutes per side until internal temperature reaches 165°F.",
                "Rest the chicken for 5 minutes before slicing.",
                "Garnish with fresh parsley and lemon slices. Serve with salad or rice."
            ],
            "nutrition": (280, "42g", "4g", "10g", "1g")
        },
        {
            "title": "Fluffy Pancakes",
            "description": "Light, airy, and perfectly golden pancakes with crispy edges. The ultimate weekend breakfast stack!",
            "image": "https://images.unsplash.com/photo-1528207776546-365bb710ee93?w=600&q=80",
            "category": "Breakfast", "cuisine": "American", "cook_time": 20,
            "difficulty": "Easy", "servings": 4, "rating": 4.5, "calories": 310,
            "is_featured": 0, "is_trending": 1,
            "ingredients": [
                ("2 cups", "all-purpose flour"), ("2 tbsp", "sugar"),
                ("2 tsp", "baking powder"), ("1/2 tsp", "baking soda"),
                ("1/2 tsp", "salt"), ("2 cups", "buttermilk"),
                ("2", "large eggs"), ("3 tbsp", "melted butter"),
                ("1 tsp", "vanilla extract")
            ],
            "steps": [
                "Whisk together flour, sugar, baking powder, baking soda, and salt in a large bowl.",
                "In another bowl, mix buttermilk, eggs, melted butter, and vanilla extract.",
                "Pour wet ingredients into dry ingredients and stir until just combined — lumps are okay!",
                "Heat a non-stick skillet over medium heat and lightly grease with butter.",
                "Pour 1/4 cup batter per pancake. Cook until bubbles form on surface, about 2-3 minutes.",
                "Flip and cook for another 1-2 minutes until golden. Serve with maple syrup and berries."
            ],
            "nutrition": (310, "9g", "52g", "8g", "2g")
        },
        {
            "title": "Butter Chicken",
            "description": "Tender chicken in a rich, spiced tomato-butter sauce. This classic Indian curry is aromatic, creamy, and deeply satisfying.",
            "image": "https://images.unsplash.com/photo-1588166524941-3bf61a9c41db?w=600&q=80",
            "category": "Dinner", "cuisine": "Indian", "cook_time": 60,
            "difficulty": "Medium", "servings": 6, "rating": 4.7, "calories": 480,
            "is_featured": 1, "is_trending": 1,
            "ingredients": [
                ("800g", "chicken thighs"), ("1 can", "tomato puree"),
                ("1 cup", "heavy cream"), ("3 tbsp", "butter"),
                ("2 tsp", "garam masala"), ("1 tsp", "turmeric"),
                ("1 tsp", "cumin"), ("1 tsp", "coriander powder"),
                ("1", "onion, diced"), ("4 cloves", "garlic"),
                ("1 inch", "fresh ginger"), ("to taste", "salt")
            ],
            "steps": [
                "Marinate chicken in yogurt, turmeric, and garam masala for 30 minutes.",
                "Cook chicken in a hot pan until charred on the outside. Set aside.",
                "Sauté onions, garlic, and ginger in butter until softened and golden.",
                "Add spices and cook for 1 minute until fragrant.",
                "Add tomato puree and simmer for 15 minutes. Blend until smooth.",
                "Return chicken to pan, add cream, and simmer for 10 minutes. Serve with naan."
            ],
            "nutrition": (480, "38g", "18g", "28g", "3g")
        },
        {
            "title": "Chocolate Brownies",
            "description": "Fudgy, rich, ultra-chocolatey brownies with a crinkly top. The perfect indulgent treat for any occasion.",
            "image": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?w=600&q=80",
            "category": "Desserts", "cuisine": "American", "cook_time": 40,
            "difficulty": "Easy", "servings": 16, "rating": 4.9, "calories": 280,
            "is_featured": 0, "is_trending": 1,
            "ingredients": [
                ("200g", "dark chocolate"), ("150g", "butter"),
                ("200g", "sugar"), ("3", "large eggs"),
                ("1 tsp", "vanilla extract"), ("100g", "all-purpose flour"),
                ("30g", "cocoa powder"), ("1/2 tsp", "salt"),
                ("100g", "chocolate chips")
            ],
            "steps": [
                "Preheat oven to 180°C/350°F. Line a 9x13 inch baking pan with parchment paper.",
                "Melt chocolate and butter together in a double boiler or microwave. Let cool slightly.",
                "Whisk eggs and sugar together vigorously until pale and thick, about 3 minutes.",
                "Fold in the melted chocolate mixture and vanilla extract.",
                "Sift in flour, cocoa, and salt. Fold until just combined. Stir in chocolate chips.",
                "Pour into prepared pan. Bake for 25-30 minutes. Cool completely before cutting."
            ],
            "nutrition": (280, "4g", "38g", "14g", "2g")
        },
        {
            "title": "Caesar Salad",
            "description": "Classic Caesar salad with crispy romaine, house-made dressing, golden croutons, and shaved parmesan.",
            "image": "https://images.unsplash.com/photo-1550304943-4f24f54ddde9?w=600&q=80",
            "category": "Lunch", "cuisine": "American", "cook_time": 15,
            "difficulty": "Easy", "servings": 4, "rating": 4.3, "calories": 180,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("1 large", "romaine lettuce"), ("1/2 cup", "parmesan cheese, shaved"),
                ("2 cups", "croutons"), ("3 tbsp", "Caesar dressing"),
                ("1", "lemon, juiced"), ("1 clove", "garlic"),
                ("black pepper", "to taste")
            ],
            "steps": [
                "Wash and dry romaine lettuce. Tear into bite-sized pieces.",
                "Make croutons: cube day-old bread, toss with olive oil and garlic, toast at 200°C until golden.",
                "Whisk together dressing: garlic, lemon juice, anchovy paste, Worcestershire, mayo, and parmesan.",
                "Toss lettuce with dressing until evenly coated.",
                "Add croutons and half the parmesan, toss gently.",
                "Serve immediately topped with remaining parmesan and freshly cracked black pepper."
            ],
            "nutrition": (180, "8g", "16g", "10g", "3g")
        },
        {
            "title": "Avocado Toast",
            "description": "Trendy, nutritious avocado toast with poached eggs, red pepper flakes, and microgreens on sourdough.",
            "image": "https://images.unsplash.com/photo-1541519227354-08fa5d50c820?w=600&q=80",
            "category": "Breakfast", "cuisine": "American", "cook_time": 15,
            "difficulty": "Easy", "servings": 2, "rating": 4.2, "calories": 320,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("2 slices", "sourdough bread"), ("1 large", "ripe avocado"),
                ("2", "eggs"), ("1 tbsp", "lemon juice"),
                ("red pepper flakes", "to taste"), ("salt and pepper", "to taste"),
                ("handful", "microgreens"), ("everything bagel seasoning", "optional")
            ],
            "steps": [
                "Toast sourdough bread until golden and crispy.",
                "Mash avocado with lemon juice, salt, and pepper in a bowl.",
                "Poach eggs in barely simmering water with a splash of vinegar for 3-4 minutes.",
                "Spread mashed avocado generously on toast.",
                "Top each toast with a poached egg.",
                "Sprinkle with red pepper flakes, microgreens, and everything bagel seasoning."
            ],
            "nutrition": (320, "14g", "28g", "18g", "7g")
        },
        {
            "title": "Mango Smoothie",
            "description": "Tropical mango smoothie blended with coconut milk, banana, and a hint of ginger. Refreshing and energizing!",
            "image": "https://images.unsplash.com/photo-1553530666-ba11a90bb07c?w=600&q=80",
            "category": "Beverages", "cuisine": "Tropical", "cook_time": 5,
            "difficulty": "Easy", "servings": 2, "rating": 4.6, "calories": 220,
            "is_featured": 0, "is_trending": 1,
            "ingredients": [
                ("2 cups", "frozen mango chunks"), ("1", "ripe banana"),
                ("1 cup", "coconut milk"), ("1/2 cup", "orange juice"),
                ("1/2 inch", "fresh ginger"), ("1 tbsp", "honey"),
                ("ice cubes", "as needed")
            ],
            "steps": [
                "Add frozen mango, banana, and fresh ginger to blender.",
                "Pour in coconut milk and orange juice.",
                "Add honey for sweetness and ice cubes for extra thickness.",
                "Blend on high speed for 60 seconds until completely smooth.",
                "Taste and adjust sweetness or consistency as needed.",
                "Pour into glasses and serve immediately with a straw."
            ],
            "nutrition": (220, "3g", "48g", "4g", "4g")
        },
        {
            "title": "Chocolate Chip Cookies",
            "description": "Chewy, gooey, perfectly golden chocolate chip cookies. This foolproof recipe makes the best cookies every time.",
            "image": "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?w=600&q=80",
            "category": "Desserts", "cuisine": "American", "cook_time": 35,
            "difficulty": "Easy", "servings": 24, "rating": 4.8, "calories": 180,
            "is_featured": 0, "is_trending": 1,
            "ingredients": [
                ("2.25 cups", "all-purpose flour"), ("1 tsp", "baking soda"),
                ("1 tsp", "salt"), ("1 cup", "butter, softened"),
                ("3/4 cup", "granulated sugar"), ("3/4 cup", "brown sugar"),
                ("2", "large eggs"), ("2 tsp", "vanilla extract"),
                ("2 cups", "chocolate chips")
            ],
            "steps": [
                "Preheat oven to 375°F. Line baking sheets with parchment paper.",
                "Whisk together flour, baking soda, and salt. Set aside.",
                "Beat butter and both sugars until light and fluffy, about 3 minutes.",
                "Add eggs and vanilla to butter mixture and beat until combined.",
                "Gradually mix in flour mixture. Fold in chocolate chips.",
                "Drop rounded tablespoons onto baking sheets. Bake 9-11 minutes until golden."
            ],
            "nutrition": (180, "2g", "24g", "9g", "1g")
        },
        {
            "title": "Beef Tacos",
            "description": "Authentic Mexican beef tacos with seasoned ground beef, fresh pico de gallo, guacamole, and crunchy tortillas.",
            "image": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=600&q=80",
            "category": "Dinner", "cuisine": "Mexican", "cook_time": 25,
            "difficulty": "Easy", "servings": 4, "rating": 4.5, "calories": 390,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("500g", "ground beef"), ("8", "corn tortillas"),
                ("2 tsp", "cumin"), ("1 tsp", "chili powder"),
                ("1 tsp", "garlic powder"), ("1", "onion, diced"),
                ("2", "tomatoes, diced"), ("1", "lime"),
                ("fresh", "cilantro"), ("sour cream", "for serving"),
                ("1", "avocado")
            ],
            "steps": [
                "Brown ground beef in a skillet over medium-high heat, breaking it up.",
                "Drain excess fat. Add cumin, chili powder, garlic powder, salt, and pepper.",
                "Cook spiced beef for 2 more minutes. Add 1/4 cup water and simmer.",
                "Make pico de gallo: combine diced tomatoes, onion, cilantro, lime juice, and salt.",
                "Warm tortillas in a dry pan or directly on a gas flame.",
                "Assemble tacos: beef, pico de gallo, sliced avocado, and sour cream."
            ],
            "nutrition": (390, "28g", "32g", "16g", "5g")
        },
        {
            "title": "Greek Salad",
            "description": "Fresh Mediterranean Greek salad with crispy cucumbers, juicy tomatoes, Kalamata olives, and creamy feta cheese.",
            "image": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600&q=80",
            "category": "Lunch", "cuisine": "Greek", "cook_time": 10,
            "difficulty": "Easy", "servings": 4, "rating": 4.4, "calories": 150,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("2", "large cucumbers"), ("4", "tomatoes"),
                ("1", "red onion"), ("200g", "feta cheese"),
                ("1 cup", "Kalamata olives"), ("1", "green bell pepper"),
                ("3 tbsp", "olive oil"), ("1 tbsp", "red wine vinegar"),
                ("1 tsp", "dried oregano"), ("salt and pepper", "to taste")
            ],
            "steps": [
                "Chop cucumbers into chunky half-moons. Quarter the tomatoes.",
                "Slice red onion thinly. Chop green pepper into chunks.",
                "Combine vegetables in a large bowl.",
                "Add Kalamata olives and crumble feta cheese on top.",
                "Whisk olive oil, red wine vinegar, oregano, salt, and pepper together.",
                "Pour dressing over salad. Toss gently and serve immediately."
            ],
            "nutrition": (150, "6g", "12g", "10g", "3g")
        },
        {
            "title": "Ramen Noodle Soup",
            "description": "Rich, soul-warming ramen with a deeply flavored broth, tender chashu pork, soft-boiled eggs, and fresh toppings.",
            "image": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=600&q=80",
            "category": "Dinner", "cuisine": "Japanese", "cook_time": 90,
            "difficulty": "Hard", "servings": 4, "rating": 4.9, "calories": 520,
            "is_featured": 1, "is_trending": 1,
            "ingredients": [
                ("4 portions", "ramen noodles"), ("1 litre", "chicken/pork broth"),
                ("400g", "pork belly"), ("4", "soft-boiled eggs"),
                ("4 tbsp", "soy sauce"), ("2 tbsp", "mirin"),
                ("2 tbsp", "sake"), ("2 cloves", "garlic"),
                ("1 inch", "fresh ginger"), ("4", "nori sheets"),
                ("green onions", "for topping"), ("corn", "for topping"),
                ("bamboo shoots", "optional")
            ],
            "steps": [
                "Make chashu: roll pork belly tightly, tie with twine, and braise in soy, mirin, sake, sugar for 2 hours.",
                "Prepare tare: simmer soy sauce, mirin, sake, and sugar until reduced by half.",
                "Make broth: simmer chicken/pork bones with ginger and garlic for at least 4 hours.",
                "Soft-boil eggs: 6.5 minutes in boiling water, then ice bath. Marinate in tare overnight.",
                "Cook ramen noodles according to package. Drain and place in bowls.",
                "Pour hot broth over noodles. Top with sliced chashu, egg, nori, green onions, and corn."
            ],
            "nutrition": (520, "32g", "62g", "14g", "4g")
        },
        {
            "title": "Vegetable Stir Fry",
            "description": "Quick and colorful vegetable stir fry with crispy tofu in a savory garlic-ginger sauce. Healthy and ready in 20 minutes!",
            "image": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&q=80",
            "category": "Dinner", "cuisine": "Asian", "cook_time": 20,
            "difficulty": "Easy", "servings": 4, "rating": 4.3, "calories": 240,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("400g", "firm tofu"), ("2 cups", "broccoli florets"),
                ("1", "red bell pepper"), ("1", "yellow bell pepper"),
                ("2 cups", "snap peas"), ("3 cloves", "garlic"),
                ("1 inch", "fresh ginger"), ("3 tbsp", "soy sauce"),
                ("1 tbsp", "sesame oil"), ("2 tbsp", "vegetable oil"),
                ("1 tsp", "cornstarch"), ("sesame seeds", "for topping")
            ],
            "steps": [
                "Press tofu for 30 minutes to remove excess water. Cut into cubes.",
                "Pan-fry tofu in oil until golden and crispy on all sides. Set aside.",
                "Make sauce: whisk soy sauce, sesame oil, cornstarch, and a splash of water.",
                "Stir-fry garlic and ginger in hot oil for 30 seconds.",
                "Add vegetables and cook on high heat for 4-5 minutes until tender-crisp.",
                "Return tofu to pan, pour sauce over, toss to coat. Top with sesame seeds."
            ],
            "nutrition": (240, "16g", "22g", "10g", "6g")
        },
        {
            "title": "Tiramisu",
            "description": "Classic Italian tiramisu with espresso-soaked ladyfingers, rich mascarpone cream, and a dusting of cocoa powder.",
            "image": "https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=600&q=80",
            "category": "Desserts", "cuisine": "Italian", "cook_time": 30,
            "difficulty": "Medium", "servings": 8, "rating": 4.8, "calories": 380,
            "is_featured": 0, "is_trending": 1,
            "ingredients": [
                ("24", "ladyfinger biscuits"), ("500g", "mascarpone cheese"),
                ("4", "egg yolks"), ("100g", "sugar"),
                ("1 cup", "strong espresso, cooled"), ("2 tbsp", "coffee liqueur"),
                ("1 cup", "heavy cream"), ("cocoa powder", "for dusting"),
                ("dark chocolate shavings", "optional")
            ],
            "steps": [
                "Whisk egg yolks and sugar in a bowl until pale and thick.",
                "Fold in mascarpone cheese until smooth and creamy.",
                "Whip heavy cream to soft peaks. Gently fold into mascarpone mixture.",
                "Mix cooled espresso with coffee liqueur in a shallow dish.",
                "Quickly dip ladyfingers in espresso (don't soak!). Arrange in a single layer.",
                "Spread half the cream over ladyfingers. Repeat layers. Chill 4+ hours. Dust with cocoa."
            ],
            "nutrition": (380, "8g", "34g", "24g", "1g")
        },
        {
            "title": "Banana Bread",
            "description": "Moist, tender banana bread loaded with overripe bananas, walnuts, and warm cinnamon. The ultimate comfort bake.",
            "image": "https://images.unsplash.com/photo-1605338803813-fb0a9e14bb66?w=600&q=80",
            "category": "Breakfast", "cuisine": "American", "cook_time": 75,
            "difficulty": "Easy", "servings": 10, "rating": 4.6, "calories": 260,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("3", "very ripe bananas"), ("1/3 cup", "melted butter"),
                ("3/4 cup", "sugar"), ("1", "egg, beaten"),
                ("1 tsp", "vanilla extract"), ("1 tsp", "baking soda"),
                ("pinch", "salt"), ("1.5 cups", "all-purpose flour"),
                ("1 tsp", "cinnamon"), ("1/2 cup", "walnuts, chopped")
            ],
            "steps": [
                "Preheat oven to 175°C/350°F. Grease a 9x5 inch loaf pan.",
                "Mash bananas in a large bowl until very smooth.",
                "Mix in melted butter, then sugar, egg, and vanilla.",
                "Add baking soda and salt, stir to combine.",
                "Fold in flour and cinnamon until just combined. Do not overmix.",
                "Stir in walnuts. Pour into loaf pan. Bake 60-65 minutes until a skewer comes out clean."
            ],
            "nutrition": (260, "4g", "40g", "10g", "2g")
        },
        {
            "title": "Lentil Soup",
            "description": "Hearty, nutritious lentil soup with warming spices, fresh lemon, and crusty bread. Vegan and incredibly satisfying.",
            "image": "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=600&q=80",
            "category": "Lunch", "cuisine": "Mediterranean", "cook_time": 45,
            "difficulty": "Easy", "servings": 6, "rating": 4.4, "calories": 290,
            "is_featured": 0, "is_trending": 0,
            "ingredients": [
                ("2 cups", "red lentils"), ("1 large", "onion, diced"),
                ("3 cloves", "garlic"), ("2", "carrots, diced"),
                ("1 can", "diced tomatoes"), ("1 litre", "vegetable broth"),
                ("2 tsp", "cumin"), ("1 tsp", "turmeric"),
                ("1 tsp", "paprika"), ("1", "lemon, juiced"),
                ("3 tbsp", "olive oil"), ("fresh parsley", "to garnish")
            ],
            "steps": [
                "Heat olive oil in a large pot. Sauté onion and carrots for 5 minutes until softened.",
                "Add garlic, cumin, turmeric, and paprika. Cook 1 minute until fragrant.",
                "Add rinsed lentils, diced tomatoes, and vegetable broth. Bring to a boil.",
                "Reduce heat and simmer for 25-30 minutes until lentils are very tender.",
                "Use an immersion blender to partially blend for a creamier texture.",
                "Stir in lemon juice. Season with salt and pepper. Garnish with fresh parsley."
            ],
            "nutrition": (290, "18g", "42g", "6g", "16g")
        }
    ]

    for r in recipes:
        cur.execute("""
            INSERT INTO recipes (title, description, image, category, cuisine, cook_time,
                difficulty, servings, rating, calories, is_featured, is_trending)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (r["title"], r["description"], r["image"], r["category"], r["cuisine"],
              r["cook_time"], r["difficulty"], r["servings"], r["rating"], r["calories"],
              r["is_featured"], r["is_trending"]))
        rid = cur.lastrowid

        for qty_unit, item in r["ingredients"]:
            parts = qty_unit.rsplit(' ', 1) if ' ' in qty_unit else (qty_unit, '')
            cur.execute("INSERT INTO ingredients (recipe_id, item, quantity, unit) VALUES (?, ?, ?, ?)",
                        (rid, item, qty_unit, ''))

        for i, step in enumerate(r["steps"], 1):
            cur.execute("INSERT INTO steps (recipe_id, step_no, instruction) VALUES (?, ?, ?)",
                        (rid, i, step))

        cal, prot, carbs, fat, fiber = r["nutrition"]
        cur.execute("""
            INSERT INTO nutrition (recipe_id, calories, protein, carbs, fat, fiber)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (rid, cal, prot, carbs, fat, fiber))

    conn.commit()
    conn.close()

# ─────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────

@app.route('/')
def home():
    conn = get_db()
    cur = conn.cursor()
    popular = cur.execute("SELECT * FROM recipes ORDER BY rating DESC LIMIT 4").fetchall()
    featured = cur.execute("SELECT * FROM recipes WHERE is_featured=1 LIMIT 1").fetchone()
    trending = cur.execute("SELECT * FROM recipes WHERE is_trending=1 ORDER BY rating DESC LIMIT 4").fetchall()
    categories = cur.execute("""
        SELECT category, COUNT(*) as cnt FROM recipes GROUP BY category ORDER BY cnt DESC
    """).fetchall()
    recent = cur.execute("SELECT * FROM recipes ORDER BY id DESC LIMIT 5").fetchall()
    total_recipes = cur.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]
    total_categories = cur.execute("SELECT COUNT(DISTINCT category) FROM recipes").fetchone()[0]
    total_ingredients = cur.execute("SELECT COUNT(DISTINCT item) FROM ingredients").fetchone()[0]
    avg_rating = cur.execute("SELECT ROUND(AVG(rating),1) FROM recipes").fetchone()[0]

    top_ingredients = cur.execute("""
        SELECT item, COUNT(*) as cnt FROM ingredients GROUP BY item ORDER BY cnt DESC LIMIT 6
    """).fetchall()

    conn.close()
    return render_template('home.html',
        popular=popular, featured=featured, trending=trending,
        categories=categories, recent=recent,
        total_recipes=total_recipes, total_categories=total_categories,
        total_ingredients=total_ingredients, avg_rating=avg_rating,
        top_ingredients=top_ingredients,
        cuisines=get_cuisines(), all_categories=get_all_categories()
    )

@app.route('/recipes')
def all_recipes():
    conn = get_db()
    cur = conn.cursor()
    q = request.args.get('q', '')
    category = request.args.get('category', '')
    cuisine = request.args.get('cuisine', '')
    difficulty = request.args.get('difficulty', '')
    sort = request.args.get('sort', 'rating')
    page = int(request.args.get('page', 1))
    per_page = 8

    filters = []
    params = []
    if q:
        filters.append("(r.title LIKE ? OR r.description LIKE ? OR r.cuisine LIKE ?)")
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    if category:
        filters.append("r.category = ?")
        params.append(category)
    if cuisine:
        filters.append("r.cuisine = ?")
        params.append(cuisine)
    if difficulty:
        filters.append("r.difficulty = ?")
        params.append(difficulty)

    where = "WHERE " + " AND ".join(filters) if filters else ""
    sort_map = {'rating': 'r.rating DESC', 'time': 'r.cook_time ASC', 'newest': 'r.id DESC', 'name': 'r.title ASC'}
    order = sort_map.get(sort, 'r.rating DESC')

    total = cur.execute(f"SELECT COUNT(*) FROM recipes r {where}", params).fetchone()[0]
    recipes = cur.execute(f"SELECT r.* FROM recipes r {where} ORDER BY {order} LIMIT ? OFFSET ?",
                          params + [per_page, (page-1)*per_page]).fetchall()

    total_pages = (total + per_page - 1) // per_page
    fav_ids = [r['recipe_id'] for r in cur.execute("SELECT recipe_id FROM favorites").fetchall()]
    saved_ids = [r['recipe_id'] for r in cur.execute("SELECT recipe_id FROM saved_recipes").fetchall()]
    conn.close()

    return render_template('recipes.html',
        recipes=recipes, page=page, total_pages=total_pages, total=total,
        q=q, category=category, cuisine=cuisine, difficulty=difficulty, sort=sort,
        fav_ids=fav_ids, saved_ids=saved_ids,
        all_categories=get_all_categories(), cuisines=get_cuisines()
    )

@app.route('/recipe/<int:recipe_id>')
def recipe_detail(recipe_id):
    conn = get_db()
    cur = conn.cursor()
    recipe = cur.execute("SELECT * FROM recipes WHERE id=?", (recipe_id,)).fetchone()
    if not recipe:
        return render_template('404.html'), 404
    ingredients = cur.execute("SELECT * FROM ingredients WHERE recipe_id=?", (recipe_id,)).fetchall()
    steps = cur.execute("SELECT * FROM steps WHERE recipe_id=? ORDER BY step_no", (recipe_id,)).fetchall()
    nutrition = cur.execute("SELECT * FROM nutrition WHERE recipe_id=?", (recipe_id,)).fetchone()
    similar = cur.execute("SELECT * FROM recipes WHERE category=? AND id!=? LIMIT 3",
                          (recipe['category'], recipe_id)).fetchall()
    is_fav = bool(cur.execute("SELECT 1 FROM favorites WHERE recipe_id=?", (recipe_id,)).fetchone())
    is_saved = bool(cur.execute("SELECT 1 FROM saved_recipes WHERE recipe_id=?", (recipe_id,)).fetchone())

    # track recently viewed
    viewed = session.get('recently_viewed', [])
    if recipe_id not in viewed:
        viewed.insert(0, recipe_id)
        session['recently_viewed'] = viewed[:5]

    conn.close()
    return render_template('recipe_detail.html',
        recipe=recipe, ingredients=ingredients, steps=steps,
        nutrition=nutrition, similar=similar, is_fav=is_fav, is_saved=is_saved
    )

@app.route('/categories')
def categories():
    conn = get_db()
    cur = conn.cursor()
    cats = cur.execute("""
        SELECT category, COUNT(*) as cnt, MAX(image) as img, MIN(rating) as min_r, MAX(rating) as max_r
        FROM recipes GROUP BY category ORDER BY cnt DESC
    """).fetchall()
    conn.close()
    return render_template('categories.html', categories=cats)

@app.route('/category/<cat_name>')
def category_detail(cat_name):
    conn = get_db()
    cur = conn.cursor()
    recipes = cur.execute("SELECT * FROM recipes WHERE category=? ORDER BY rating DESC", (cat_name,)).fetchall()
    conn.close()
    return render_template('category_detail.html', category=cat_name, recipes=recipes)

@app.route('/ingredients')
def ingredients():
    conn = get_db()
    cur = conn.cursor()
    q = request.args.get('q', '')
    if q:
        items = cur.execute("""
            SELECT item, COUNT(*) as cnt FROM ingredients
            WHERE item LIKE ? GROUP BY item ORDER BY cnt DESC
        """, (f'%{q}%',)).fetchall()
    else:
        items = cur.execute("""
            SELECT item, COUNT(*) as cnt FROM ingredients
            GROUP BY item ORDER BY cnt DESC LIMIT 50
        """).fetchall()
    conn.close()
    return render_template('ingredients.html', ingredients=items, q=q)

@app.route('/ingredient/<ing_name>')
def ingredient_detail(ing_name):
    conn = get_db()
    cur = conn.cursor()
    recipes = cur.execute("""
        SELECT DISTINCT r.* FROM recipes r
        JOIN ingredients i ON r.id = i.recipe_id
        WHERE i.item LIKE ?
    """, (f'%{ing_name}%',)).fetchall()
    conn.close()
    return render_template('ingredient_detail.html', ingredient=ing_name, recipes=recipes)

@app.route('/favorites')
def favorites():
    conn = get_db()
    cur = conn.cursor()
    recipes = cur.execute("""
        SELECT r.* FROM recipes r
        JOIN favorites f ON r.id = f.recipe_id
        ORDER BY f.added_at DESC
    """).fetchall()
    conn.close()
    return render_template('favorites.html', recipes=recipes)

@app.route('/saved')
def saved():
    conn = get_db()
    cur = conn.cursor()
    recipes = cur.execute("""
        SELECT r.* FROM recipes r
        JOIN saved_recipes s ON r.id = s.recipe_id
        ORDER BY s.saved_at DESC
    """).fetchall()
    conn.close()
    return render_template('saved.html', recipes=recipes)

@app.route('/meal-planner')
def meal_planner():
    conn = get_db()
    cur = conn.cursor()
    week_start = request.args.get('week', datetime.now().strftime('%Y-%m-%d'))
    plans = cur.execute("""
        SELECT mp.*, r.title, r.image, r.cook_time, r.category
        FROM meal_plan mp
        JOIN recipes r ON mp.recipe_id = r.id
        WHERE mp.week_start = ?
    """, (week_start,)).fetchall()
    all_recipes_list = cur.execute("SELECT id, title, category FROM recipes ORDER BY title").fetchall()
    conn.close()

    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    meal_types = ['Breakfast', 'Lunch', 'Dinner', 'Snack']
    plan_grid = {day: {mt: None for mt in meal_types} for day in days}
    for p in plans:
        if p['day'] in plan_grid and p['meal_type'] in plan_grid[p['day']]:
            plan_grid[p['day']][p['meal_type']] = p

    return render_template('meal_planner.html',
        plan_grid=plan_grid, days=days, meal_types=meal_types,
        week_start=week_start, all_recipes=all_recipes_list
    )

@app.route('/shopping-list')
def shopping_list():
    conn = get_db()
    cur = conn.cursor()
    items = cur.execute("SELECT * FROM shopping_list ORDER BY completed ASC, added_at DESC").fetchall()
    conn.close()
    return render_template('shopping_list.html', items=items)

@app.route('/about')
def about():
    conn = get_db()
    cur = conn.cursor()
    total_recipes = cur.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]
    total_categories = cur.execute("SELECT COUNT(DISTINCT category) FROM recipes").fetchone()[0]
    conn.close()
    return render_template('about.html', total_recipes=total_recipes, total_categories=total_categories)

# ─────────────────────────────────────────
# API ENDPOINTS
# ─────────────────────────────────────────

@app.route('/api/favorite/<int:recipe_id>', methods=['POST'])
def toggle_favorite(recipe_id):
    conn = get_db()
    cur = conn.cursor()
    existing = cur.execute("SELECT 1 FROM favorites WHERE recipe_id=?", (recipe_id,)).fetchone()
    if existing:
        cur.execute("DELETE FROM favorites WHERE recipe_id=?", (recipe_id,))
        action = 'removed'
    else:
        cur.execute("INSERT INTO favorites (recipe_id) VALUES (?)", (recipe_id,))
        action = 'added'
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'action': action})

@app.route('/api/save/<int:recipe_id>', methods=['POST'])
def toggle_save(recipe_id):
    conn = get_db()
    cur = conn.cursor()
    existing = cur.execute("SELECT 1 FROM saved_recipes WHERE recipe_id=?", (recipe_id,)).fetchone()
    if existing:
        cur.execute("DELETE FROM saved_recipes WHERE recipe_id=?", (recipe_id,))
        action = 'removed'
    else:
        cur.execute("INSERT INTO saved_recipes (recipe_id) VALUES (?)", (recipe_id,))
        action = 'added'
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'action': action})

@app.route('/api/meal-plan', methods=['POST'])
def add_meal_plan():
    data = request.json
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM meal_plan WHERE day=? AND meal_type=? AND week_start=?",
                (data['day'], data['meal_type'], data['week_start']))
    if data.get('recipe_id'):
        cur.execute("INSERT INTO meal_plan (day, meal_type, recipe_id, week_start) VALUES (?,?,?,?)",
                    (data['day'], data['meal_type'], data['recipe_id'], data['week_start']))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'})

@app.route('/api/shopping/add', methods=['POST'])
def add_shopping():
    data = request.json
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO shopping_list (item, quantity, unit) VALUES (?,?,?)",
                (data['item'], data.get('quantity', ''), data.get('unit', '')))
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return jsonify({'status': 'ok', 'id': item_id})

@app.route('/api/shopping/toggle/<int:item_id>', methods=['POST'])
def toggle_shopping(item_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE shopping_list SET completed = 1 - completed WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'})

@app.route('/api/shopping/delete/<int:item_id>', methods=['DELETE'])
def delete_shopping(item_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM shopping_list WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'})

@app.route('/api/search/suggestions')
def search_suggestions():
    q = request.args.get('q', '')
    if len(q) < 2:
        return jsonify([])
    conn = get_db()
    cur = conn.cursor()
    results = cur.execute("""
        SELECT title, category, cook_time FROM recipes
        WHERE title LIKE ? OR description LIKE ? LIMIT 5
    """, (f'%{q}%', f'%{q}%')).fetchall()
    conn.close()
    return jsonify([dict(r) for r in results])

@app.route('/api/random-recipe')
def random_recipe():
    conn = get_db()
    cur = conn.cursor()
    r = cur.execute("SELECT id FROM recipes ORDER BY RANDOM() LIMIT 1").fetchone()
    conn.close()
    if r:
        return jsonify({'id': r['id']})
    return jsonify({'id': None})

@app.route('/api/generate-shopping-list/<int:recipe_id>', methods=['POST'])
def generate_shopping_list(recipe_id):
    conn = get_db()
    cur = conn.cursor()
    ingredients = cur.execute("SELECT item, quantity FROM ingredients WHERE recipe_id=?",
                              (recipe_id,)).fetchall()
    added = 0
    for ing in ingredients:
        cur.execute("INSERT INTO shopping_list (item, quantity) VALUES (?,?)",
                    (ing['item'], ing['quantity']))
        added += 1
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'added': added})

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────

def get_cuisines():
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute("SELECT DISTINCT cuisine FROM recipes ORDER BY cuisine").fetchall()
    conn.close()
    return [r['cuisine'] for r in rows]

def get_all_categories():
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute("SELECT DISTINCT category FROM recipes ORDER BY category").fetchall()
    conn.close()
    return [r['category'] for r in rows]

if __name__ == '__main__':
    init_db()
    seed_data()
    app.run(debug=True, port=5000)
