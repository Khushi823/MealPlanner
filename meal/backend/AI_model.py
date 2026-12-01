
import pandas as pd

from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

from database import get_meal_with_ingredient_from_database


# ==========================================
# LOAD MEALS FROM SQLITE DATABASE
# ==========================================

def load_meals_from_database():

    meals = get_meal_with_ingredient_from_database()

    if not meals:
        raise ValueError("No meals found in SQLite database.")

    df = pd.DataFrame(meals)

    df["diet"] = (
        df["diet"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["meal_type"] = (
        df["meal_type"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({"snack": "snacks"})
    )

    numeric_columns = [
        "calories",
        "protein",
        "carbs",
        "fat"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(
        subset=numeric_columns + ["diet", "meal_type"]
    )

    df = df[
        (df[numeric_columns] >= 0).all(axis=1)
    ].copy()

    if df.empty:
        raise ValueError(
            "No valid meals available for AI recommendations."
        )

    print("Meals loaded from SQLite:", len(df))

    return df


# ==========================================
# LOAD DATABASE DATA
# ==========================================

df = load_meals_from_database()


# ==========================================
# CREATE ENCODER
# ==========================================

encoder = OneHotEncoder(
    sparse_output=False,
    handle_unknown="ignore"
)

encoded_data = encoder.fit_transform(
    df[["diet", "meal_type"]]
)

encoded_df = pd.DataFrame(
    encoded_data,
    columns=encoder.get_feature_names_out(),
    index=df.index
)


# ==========================================
# NUMERICAL FEATURES
# ==========================================

numeric_columns = [
    "calories",
    "protein",
    "carbs",
    "fat"
]

numeric_features = df[numeric_columns]


# ==========================================
# COMBINE FEATURES
# ==========================================

X = pd.concat(
    [
        numeric_features,
        encoded_df
    ],
    axis=1
)


# ==========================================
# FIT SCALER
# ==========================================

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)

print("Encoder fitted successfully")
print("Scaler fitted successfully")


# ==========================================
# AI MEAL RECOMMENDATION FUNCTION
# ==========================================

def recommend_meals_by_ai(
    target_calories,
    target_protein,
    diet,
    meal_type,
    n_recommendations=12
):

    # 1. Normalize meal type

    normalized_meal_type = meal_type.strip().lower()

    if normalized_meal_type == "snack":
        normalized_meal_type = "snacks"

    # 2. Filter by diet and meal type

    filtered_df = df[
        (df["diet"] == diet.strip().lower()) &
        (df["meal_type"] == normalized_meal_type)
    ].copy()

    if filtered_df.empty:
        return []

    # 3. Prepare numerical features

    numeric_features = filtered_df[
        numeric_columns
    ].reset_index(drop=True)

    # 4. Encode filtered meals

    encoded_data = encoder.transform(
        filtered_df[["diet", "meal_type"]]
    )

    encoded_df = pd.DataFrame(
        encoded_data,
        columns=encoder.get_feature_names_out()
    )

    # 5. Combine features

    X_filtered = pd.concat(
        [
            numeric_features,
            encoded_df.reset_index(drop=True)
        ],
        axis=1
    )

    # 6. Scale features

    X_filtered_scaled = scaler.transform(
        X_filtered
    )

    # 7. Create target meal

    target_data = pd.DataFrame([
        {
            "calories": target_calories,
            "protein": target_protein,
            "carbs": filtered_df["carbs"].mean(),
            "fat": filtered_df["fat"].mean(),
            "diet": diet.strip().lower(),
            "meal_type": normalized_meal_type
        }
    ])

    # 8. Encode target

    target_encoded = encoder.transform(
        target_data[["diet", "meal_type"]]
    )

    target_encoded_df = pd.DataFrame(
        target_encoded,
        columns=encoder.get_feature_names_out()
    )

    # 9. Combine target features

    target_X = pd.concat(
        [
            target_data[numeric_columns],
            target_encoded_df
        ],
        axis=1
    )

    # 10. Scale target

    target_X_scaled = scaler.transform(
        target_X
    )

    # 11. Create KNN model

    number_of_neighbors = min(
        n_recommendations,
        len(filtered_df)
    )

    filtered_model = NearestNeighbors(
        n_neighbors=number_of_neighbors,
        metric="euclidean"
    )

    filtered_model.fit(X_filtered_scaled)

    # 12. Find nearest meals

    distances, indices = filtered_model.kneighbors(
        target_X_scaled
    )

    # 13. Return recommendations

    recommendations = []

    for index, distance in zip(
        indices[0],
        distances[0]
    ):

        meal = filtered_df.iloc[index].to_dict()

        meal["distance"] = round(
            float(distance),
            4
        )

        recommendations.append(meal)

    return recommendations


# ==========================================
# TEST AI MODEL
# ==========================================

if __name__ == "__main__":

    result = recommend_meals_by_ai(
        target_calories=400,
        target_protein=20,
        diet="vegetarian",
        meal_type="breakfast",
        n_recommendations=12
    )

    print("\nAI Recommendations")
    print("-------------------")

    for meal in result:

        print(
            meal["name"],
            "| Calories:", meal["calories"],
            "| Protein:", meal["protein"],
            "| Distance:", meal["distance"]
        )

    print("\nTotal recommendations:", len(result))
