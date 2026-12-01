import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
database = os.path.join(BASE_DIR, "meal_planner.db")

def get_connection():
  connection = sqlite3.connect(database)
  connection.row_factory = sqlite3.Row
  return connection

def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    # Users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            height REAL NOT NULL,
            weight REAL NOT NULL,
            activity_level TEXT NOT NULL,
            goal TEXT NOT NULL,
            diet TEXT NOT NULL,
            health_condition TEXT
        )
    """)

    # Recipes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            calories REAL NOT NULL,
            protein REAL NOT NULL,
            carbs REAL NOT NULL,
            fat REAL NOT NULL,
            diet TEXT NOT NULL,
            ingredients TEXT NOT NULL
        )
    """)

    # New authentication table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS signup (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    # Ingredients
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    connection.commit()
    connection.close()


create_tables()


#to store meal with indgredient
def add_meal_with_ingredient(name, meal_type, calories, protein, carbs, fat, diet, ingredients):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO recipes
        (name, meal_type, calories, protein, carbs, fat, diet, ingredients)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        meal_type,
        calories,
        protein,
        carbs,
        fat,
        diet,
        ingredients
    ))

    connection.commit()
    connection.close()


def get_meal_with_ingredient_from_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM recipes")

    recipes = cursor.fetchall()
    connection.close()

    result = []

    for recipe in recipes:
        result.append({
            "id": recipe[0],
            "name": recipe[1],
            "meal_type": recipe[2],
            "calories": recipe[3],
            "protein": recipe[4],
            "carbs": recipe[5],
            "fat": recipe[6],
            "diet": recipe[7],
            "ingredients": recipe[8]
        })

    return result

def add_meals_from_dataset(meals):
    connection = get_connection()
    cursor = connection.cursor()

    for meal in meals:
        cursor.execute("""
            INSERT INTO recipes
            (name, meal_type, calories, protein, carbs, fat, diet, ingredients)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            meal["name"],
            meal["meal_type"],
            meal["calories"],
            meal["protein"],
            meal["carbs"],
            meal["fat"],
            meal["diet"],
            meal["ingredients"]
        ))

    connection.commit()
    connection.close()

def get_meals_by_type(meal_type, diet):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM recipes
        WHERE meal_type = ? AND diet = ?
    """, (meal_type, diet))

    meals = cursor.fetchall()
    connection.close()

    result = []

    for meal in meals:
        result.append({
            "id": meal[0],
            "name": meal[1],
            "meal_type": meal[2],
            "calories": meal[3],
            "protein": meal[4],
            "carbs": meal[5],
            "fat": meal[6],
            "diet": meal[7],
            "ingredients": meal[8]
        })

    return result

def get_meals_by_available_ingredients(available_ingredients, diet):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM recipes
        WHERE LOWER(diet) = LOWER(?)
    """, (diet,))

    meals = cursor.fetchall()
    connection.close()

    # Normalize available ingredients
    available = {
        ingredient.strip().lower()
        for ingredient in available_ingredients
        if ingredient and ingredient.strip()
    }

    result = []

    for meal in meals:

        # Handle missing ingredient data safely
        if not meal[8]:
            continue

        meal_ingredients = {
            ingredient.strip().lower()
            for ingredient in meal[8].split(",")
            if ingredient.strip()
        }

        if not meal_ingredients:
            continue

        matched = meal_ingredients.intersection(available)
        missing = meal_ingredients - available

        match_percentage = (
            len(matched) / len(meal_ingredients)
        ) * 100

        if match_percentage >= 60:

            result.append({
                "id": meal[0],
                "name": meal[1],
                "meal_type": meal[2],
                "calories": meal[3],
                "protein": meal[4],
                "carbs": meal[5],
                "fat": meal[6],
                "diet": meal[7],
                "ingredients": meal[8],
                "match_percentage": round(match_percentage, 2),
                "missing_ingredients": list(missing)
            })

    result.sort(
        key=lambda meal: meal["match_percentage"],
        reverse=True
    )

    return result

# function for signup
def create_signup(username, email, password_hash):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO signup
        (username, email, password_hash)
        VALUES (?, ?, ?)
    """, (username, email, password_hash))

    connection.commit()
    connection.close()

#function for login/checking user from database

def get_signup_user(username):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM signup WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    connection.close()

    return user
