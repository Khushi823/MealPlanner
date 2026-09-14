from fastapi import FastAPI,Query
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from AI_model import recommend_meals_by_ai
import bcrypt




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

        # Decide calorie target according to meal type

        if meal["meal_type"] == "breakfast":
            meal_target_calories = target_calories * 0.25
            meal_target_protein = target_protein * 0.25

        elif meal["meal_type"] == "lunch":
            meal_target_calories = target_calories * 0.35
            meal_target_protein = target_protein * 0.35

        elif meal["meal_type"] == "snack":
            meal_target_calories = target_calories * 0.10
            meal_target_protein = target_protein * 0.10

        elif meal["meal_type"] == "dinner":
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

    return meals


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
    meals = get_meals_by_available_ingredients(
        data.ingredients,
        data.diet
    )

    if not meals:
        return {
            "message": "No suitable meals found with the available ingredients"
        }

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

        "available_ingredients": data.ingredients,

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

def generate_best_meal_plan(
    breakfast_meals,
    lunch_meals,
    snack_meals,
    dinner_meals,
    target_calories,
    target_protein
):

    best_plan = None
    best_score = float("inf")

    for breakfast in breakfast_meals:

        for lunch in lunch_meals:

            for snack in snack_meals:

                for dinner in dinner_meals:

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

                    calorie_difference = abs(
                        total_calories - target_calories
                    )

                    protein_difference = abs(
                        total_protein - target_protein
                    )

                    score = (
                        calorie_difference
                        + (protein_difference * 10)
                    )

                    if score < best_score:

                        best_score = score

                        best_plan = {
                            "breakfast": breakfast,
                            "lunch": lunch,
                            "snack": snack,
                            "dinner": dinner,
                            "total_calories": total_calories,
                            "total_protein": total_protein
                        }

    return best_plan

def generate_ai_meal_plan(
    target_calories,
    target_protein,
    diet
):

    breakfast = recommend_meals_by_ai(
        target_calories * 0.25,
        target_protein * 0.25,
        diet,
        "breakfast"
    )

    lunch = recommend_meals_by_ai(
        target_calories * 0.35,
        target_protein * 0.35,
        diet,
        "lunch"
    )

    snack = recommend_meals_by_ai(
        target_calories * 0.10,
        target_protein * 0.10,
        diet,
        "snack"
    )

    dinner = recommend_meals_by_ai(
        target_calories * 0.30,
        target_protein * 0.30,
        diet,
        "dinner"
    )

    # Check first
    if not breakfast or not lunch or not snack or not dinner:
        return None

    # Calculate actual totals
    total_calories = (
        breakfast[0]["calories"]
        + lunch[0]["calories"]
        + snack[0]["calories"]
        + dinner[0]["calories"]
    )

    total_protein = (
        breakfast[0]["protein"]
        + lunch[0]["protein"]
        + snack[0]["protein"]
        + dinner[0]["protein"]
    )

    return {
        "breakfast": breakfast[0],
        "lunch": lunch[0],
        "snack": snack[0],
        "dinner": dinner[0],
        "total_calories": total_calories,
        "total_protein": total_protein
    }

#meal recommendation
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

    meal_plan = generate_ai_meal_plan(
    target_calories,
    protein_requirement,
    data.diet
    )

    if meal_plan is None:
      return {
        "message": "Could not generate meal plan"
    }

    return {
    "nutrition": {
        "bmr": bmr,
        "daily_calories": daily_calories,
        "target_calories": target_calories,
        "protein_requirement": protein_requirement
    },

    "user": {
        "goal": data.goal,
        "diet": data.diet
    },

    "recommended_meals": {
        "breakfast": meal_plan["breakfast"],
        "lunch": meal_plan["lunch"],
        "snack": meal_plan["snack"],
        "dinner": meal_plan["dinner"],
        "total_calories": meal_plan["total_calories"],
        "total_protein": meal_plan["total_protein"]
    },
    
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