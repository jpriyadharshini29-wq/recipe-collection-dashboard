# 🍳 Recipe Collector

A modern, full-featured recipe web application built with Python & Flask.

![Recipe Collector](https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=1200&q=80)

## ✨ Features

- 🔍 **Global Search** — Search by recipe, ingredient, cuisine, category, difficulty
- ❤️ **Favorites** — Save your favourite recipes
- 🔖 **Saved Recipes** — Personal bookmark list
- 📅 **Meal Planner** — Weekly calendar with Breakfast/Lunch/Dinner/Snack slots
- 🛒 **Shopping List** — Auto-generate from any recipe
- 🌙 **Dark Mode** — Full dark/light theme toggle
- 📱 **Responsive** — Works on mobile, tablet, and desktop
- 🥗 **Categories** — Browse by Breakfast, Lunch, Dinner, Desserts, etc.
- 🧄 **Ingredients** — Discover recipes by ingredient
- 📊 **Nutrition Info** — Calories, protein, carbs, fat, fiber per recipe

## 🚀 Quick Start

```bash
git clone <your-repo-url>
cd recipe-collector
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5000** in your browser.

## 📁 Project Structure

```
recipe_collector/
├── app.py               # Flask application + routes + API
├── requirements.txt
├── README.md
├── instance/
│   └── recipes.db       # SQLite database (auto-created)
├── templates/
│   ├── base.html        # Shared layout with sidebar
│   ├── home.html        # Dashboard
│   ├── recipes.html     # All recipes with filters
│   ├── recipe_detail.html
│   ├── categories.html
│   ├── category_detail.html
│   ├── ingredients.html
│   ├── ingredient_detail.html
│   ├── favorites.html
│   ├── saved.html
│   ├── meal_planner.html
│   ├── shopping_list.html
│   ├── about.html
│   └── 404.html
└── static/
    ├── css/main.css
    └── js/main.js
```

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask |
| Database | SQLite (via sqlite3) |
| Frontend | HTML5, CSS3, Vanilla JS |
| Icons | Font Awesome 6 |
| Fonts | Google Fonts (Inter, Playfair Display) |

## 🌐 Deployment

### Render.com (free)

1. Push to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your repo
4. Set **Build Command**: `pip install -r requirements.txt`
5. Set **Start Command**: `gunicorn app:app`
6. Add `gunicorn` to requirements.txt
7. Deploy!

### PythonAnywhere (free)

1. Upload files or clone repo
2. Create a new Web App → Flask
3. Set WSGI file to point to `app.py`
4. Reload

## 📜 License

MIT — free to use and modify.
