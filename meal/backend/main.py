from fastapi import FastAPI,Query
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from AI_model import recommend_meals_by_ai
import bcrypt
from itertools import product



from database import (
    add_meal_with_ingredient,
    get_meal_with_ingredient_from_database,
    get_meals_by_type,
    get_meals_by_available_ingredients,
    create_signup,
    get_signup_user
)

from calc import (
    calculate_bmr,
    calculate_daily_calories,
    calories_target_daily,
    calculate_protein_requirement
)

app = FastAPI()

#  CORS 

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5175",
        "http://localhost:5174",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# BASIC ROUTES 

@app.get("/")
def home():
    return {
        "message": "Welcome to my Meal Planner"
    }


@app.get("/about")
def about():
    return {
        "message": "This is an AI-powered meal planner"
    }



# USER DATA


class RecommendMeal(BaseModel):
    height: float = Field(gt=0)
    weight: float = Field(gt=0)
    age: int = Field(gt=0)
    gender: str
    activity_level: str
    goal: str
    diet: str
    


# =========================================================
# MEAL MODEL
# =========================================================

class Meals(BaseModel):
    name: str
    meal_type: str
    calories: float
    protein: float
    carbs: float
    fat: float
    diet: str
    ingredients: str



class KitchenRequest(BaseModel):
    height: float = Field(gt=0)
    weight: float = Field(gt=0)
    age: int = Field(gt=0)
    gender: str
    activity_level: str
    goal: str
    diet: str
    ingredients: list[str]

class SignupRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    username:str
    password:str

def rank_kitchen_meals(meals, target_calories, target_protein):

    for meal in meals:
        # Decide calorie and protein target according to meal type

        if meal["meal_type"].lower() == "breakfast":
            meal_target_calories = target_calories * 0.25
            meal_target_protein = target_protein * 0.25

        elif meal["meal_type"].lower() == "lunch":
            meal_target_calories = target_calories * 0.35
            meal_target_protein = target_protein * 0.35

        elif meal["meal_type"].lower() == "snack":
            meal_target_calories = target_calories * 0.10
            meal_target_protein = target_protein * 0.10

        elif meal["meal_type"].lower() == "dinner":
            meal_target_calories = target_calories * 0.30
            meal_target_protein = target_protein * 0.30

        else:
            meal_target_calories = target_calories
            meal_target_protein = target_protein

        # Nutrition difference

        calorie_difference = abs(
            meal["calories"] - meal_target_calories
        )

        protein_difference = abs(
            meal["protein"] - meal_target_protein
        )

        nutrition_score = (
            calorie_difference
            + (protein_difference * 10)
        )

        # Combine nutrition + ingredient availability

        meal["recommendation_score"] = round(
            nutrition_score - meal["match_percentage"],
            2
        )

    # Lower score = better recommendation

    meals.sort(
        key=lambda meal: meal["recommendation_score"]
    )

    # -----------------------------------
    # SELECT ONE BEST MEAL PER CATEGORY
    # -----------------------------------

    best_meals = {}

    for meal in meals:

        meal_type = meal["meal_type"].lower()

        if meal_type not in best_meals:
            best_meals[meal_type] = meal

    return list(best_meals.values())

DEFAULT_INGREDIENTS = [
    "water",
    "common salt",
    "salt",
    "Cooking oil",
    "turmeric",
    "red chilli powder",
    "cumin seeds",
    "coriander powder",
    "garam masala",
    "spices",
    "sugar",
]

@app.post("/recommend-meals/kitchen")
def recommend_kitchen_meals(data: KitchenRequest):

    # 1. Calculate BMR
    bmr = calculate_bmr(
        data.height,
        data.weight,
        data.age,
        data.gender
    )

    # 2. Calculate daily calories
    daily_calories = calculate_daily_calories(
        bmr,
        data.activity_level
    )

    # 3. Calculate target calories according to goal
    target_calories = calories_target_daily(
        daily_calories,
        data.goal
    )

    # 4. Calculate protein requirement
    protein_requirement = calculate_protein_requirement(
        data.weight,
        data.goal,
        data.activity_level
    )

    # 5. Find meals using available kitchen ingredients

    user_ingredients = [
    ingredient.strip().lower()
    for ingredient in data.ingredients
    if ingredient and ingredient.strip()
]

    default_ingredients = [
    ingredient.strip().lower()
    for ingredient in DEFAULT_INGREDIENTS
    ]

    available_ingredients = list(set(
    user_ingredients + default_ingredients
    ))

    meals = get_meals_by_available_ingredients(
    available_ingredients,
    data.diet
    )
    # 6. Rank meals according to nutrition
    meals = rank_kitchen_meals(
        meals,
        target_calories,
        protein_requirement
    )

    # 7. Return recommendation
    return {
        "nutrition": {
            "bmr": bmr,
            "daily_calories": daily_calories,
            "target_calories": target_calories,
            "protein_requirement": protein_requirement
        },

        "user_preferences": {
            "goal": data.goal,
            "diet": data.diet,
            "activity_level": data.activity_level
        },

        "available_ingredients": available_ingredients,

        "recommended_meals": meals
    }

# =========================================================
# ADD MEAL
# =========================================================

@app.post("/meals")
def create_meal(meal: Meals):

    add_meal_with_ingredient(
        meal.name,
        meal.meal_type,
        meal.calories,
        meal.protein,
        meal.carbs,
        meal.fat,
        meal.diet,
        meal.ingredients
    )

    return {
        "message": "Meal added successfully",
        "meal": meal
    }


# =========================================================
# GET ALL MEALS
# =========================================================

@app.get("/meals")
def get_all_meals():

    meals = get_meal_with_ingredient_from_database()

    if not meals:
        return {
            "message": "No meals found"
        }

    return meals


# =========================================================
# RECOMMEND MEALS
# =========================================================


# =========================================================
# GENERATE AND RANK FOUR COMPLETE AI MEAL PLANS
# =========================================================

def generate_ai_meal_plans(
    target_calories,
    target_protein,
    diet
):

    # 1. Retrieve 12 KNN candidates per category

    breakfast_meals = recommend_meals_by_ai(
        target_calories * 0.25,
        target_protein * 0.25,
        diet,
        "breakfast",
        n_recommendations=12
    )

    lunch_meals = recommend_meals_by_ai(
        target_calories * 0.35,
        target_protein * 0.35,
        diet,
        "lunch",
        n_recommendations=12
    )

    snack_meals = recommend_meals_by_ai(
        target_calories * 0.10,
        target_protein * 0.10,
        diet,
        "snacks",
        n_recommendations=12
    )

    dinner_meals = recommend_meals_by_ai(
        target_calories * 0.30,
        target_protein * 0.30,
        diet,
        "dinner",
        n_recommendations=12
    )

    # 2. Check whether all categories have candidates

    if not all([
        breakfast_meals,
        lunch_meals,
        snack_meals,
        dinner_meals
    ]):
        return []

    # 3. Generate all possible complete combinations

    all_combinations = product(
        breakfast_meals,
        lunch_meals,
        snack_meals,
        dinner_meals
    )

    ranked_plans = []

    # 4. Calculate nutrition and rank each combination

    for breakfast, lunch, snack, dinner in all_combinations:

        total_calories = (
            breakfast["calories"]
            + lunch["calories"]
            + snack["calories"]
            + dinner["calories"]
        )

        total_protein = (
            breakfast["protein"]
            + lunch["protein"]
            + snack["protein"]
            + dinner["protein"]
        )

        total_carbs = (
            breakfast["carbs"]
            + lunch["carbs"]
            + snack["carbs"]
            + dinner["carbs"]
        )

        total_fat = (
            breakfast["fat"]
            + lunch["fat"]
            + snack["fat"]
            + dinner["fat"]
        )

        # Relative nutritional differences.
        # Calories receive 70% weight and protein 30%.

        calorie_difference = (
            abs(total_calories - target_calories)
            / max(target_calories, 1)
        )

        protein_difference = (
            abs(total_protein - target_protein)
            / max(target_protein, 1)
        )

        nutrition_score = (
            0.70 * calorie_difference
            + 0.30 * protein_difference
        )

        # Use KNN distances as a small tie-breaker.
        average_knn_distance = sum(
            meal.get("distance", 0)
            for meal in [breakfast, lunch, snack, dinner]
        ) / 4

        final_score = (
            nutrition_score
            + (0.001 * average_knn_distance)
        )

        plan = {
            "breakfast": breakfast,
            "lunch": lunch,
            "snack": snack,
            "dinner": dinner,

            "total_calories": round(total_calories, 2),
            "total_protein": round(total_protein, 2),
            "total_carbs": round(total_carbs, 2),
            "total_fat": round(total_fat, 2),

            "score": round(final_score, 6)
        }

        ranked_plans.append(plan)

    # 5. Sort: lowest score means closest to daily targets

    ranked_plans.sort(
        key=lambda plan: plan["score"]
    )

    # 6. Select four distinct complete combinations

    selected_plans = []
    seen_combinations = set()

    for plan in ranked_plans:

        combination_key = (
            plan["breakfast"]["id"],
            plan["lunch"]["id"],
            plan["snack"]["id"],
            plan["dinner"]["id"]
        )

        if combination_key in seen_combinations:
            continue

        seen_combinations.add(combination_key)

        plan["plan_number"] = len(selected_plans) + 1

        selected_plans.append(plan)

        if len(selected_plans) == 4:
            break

    return selected_plans



# =========================================================
# PERSONALIZED AI MEAL RECOMMENDATION
# =========================================================

@app.post("/recommend-meals")
def recommend_meals(data: RecommendMeal):

    # 1. Calculate BMR

    bmr = calculate_bmr(
        data.height,
        data.weight,
        data.age,
        data.gender
    )

    # 2. Calculate daily calorie requirement

    daily_calories = calculate_daily_calories(
        bmr,
        data.activity_level
    )

    # 3. Calculate target calories according to goal

    target_calories = calories_target_daily(
        daily_calories,
        data.goal
    )

    # 4. Calculate protein requirement

    protein_requirement = calculate_protein_requirement(
        data.weight,
        data.goal,
        data.activity_level
    )

    # 5. Generate four complete meal plans

    meal_plans = generate_ai_meal_plans(
        target_calories,
        protein_requirement,
        data.diet
    )

    # 6. Handle unavailable meal categories

    if not meal_plans:
        return {
            "message": "Could not generate meal plans. "
                       "Check whether all meal categories "
                       "have meals for this diet."
        }

    # 7. Return response

    return {
        "nutrition": {
            "bmr": round(bmr, 2),
            "daily_calories": round(daily_calories, 2),
            "target_calories": round(target_calories, 2),
            "protein_requirement": round(protein_requirement, 2)
        },

        "user": {
            "goal": data.goal,
            "diet": data.diet
        },

        "total_plans": len(meal_plans),

        "plans": meal_plans
    }

#signup route

@app.post("/signup")
def signup(data: SignupRequest):

    password_hash = bcrypt.hashpw(
        data.password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:
        create_signup(
            data.username,
            data.email,
            password_hash
        )

        return {
            "message": "Account created successfully"
        }

    except Exception as e:
        print("Signup error:", e)

        return {
            "message": "Username or email already exists"
        }

@app.post("/login")
def login(data: LoginRequest):

    user = get_signup_user(data.username)

    if not user:
        return {
            "message": "Invalid username or password"
        }

    password_match = bcrypt.checkpw(
        data.password.encode("utf-8"),
        user["password_hash"].encode("utf-8")
    )

    if not password_match:
        return {
            "message": "Invalid username or password"
        }

    return {
        "message": "Login successful",
        "username": user["username"],
        "email": user["email"]
    }