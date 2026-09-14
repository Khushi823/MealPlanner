import pandas as pd

from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

from meals_data import meals


# ==========================================
# LOAD DATASET
# ==========================================

df = pd.DataFrame(meals)

print("Number of meals:", len(df))


# ==========================================
# CREATE AND FIT ENCODER
# ==========================================

encoder = OneHotEncoder(sparse_output=False)

encoded_data = encoder.fit_transform(
    df[
        [
            "diet",
            "meal_type"
        ]
    ]
)

encoded_df = pd.DataFrame(
    encoded_data,
    columns=encoder.get_feature_names_out()
)


# ==========================================
# NUMERICAL FEATURES
# ==========================================

numeric_features = df[
    [
        "calories",
        "protein",
        "carbs",
        "fat"
    ]
]


# ==========================================
# COMBINE NUMERICAL + CATEGORICAL FEATURES
# ==========================================

X = pd.concat(
    [
        numeric_features.reset_index(drop=True),
        encoded_df.reset_index(drop=True)
    ],
    axis=1
)


# ==========================================
# CREATE AND FIT SCALER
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
    meal_type
):

    # --------------------------------------
    # 1. Filter meals by diet and meal type
    # --------------------------------------

    filtered_df = df[
        (df["diet"].str.lower() == diet.lower()) &
        (df["meal_type"].str.lower() == meal_type.lower())
    ].copy()

    if filtered_df.empty:
        return []


    # --------------------------------------
    # 2. Get numerical features
    # --------------------------------------

    numeric_features = filtered_df[
        [
            "calories",
            "protein",
            "carbs",
            "fat"
        ]
    ].reset_index(drop=True)


    # --------------------------------------
    # 3. Encode filtered meals
    # --------------------------------------

    encoded_data = encoder.transform(
        filtered_df[
            [
                "diet",
                "meal_type"
            ]
        ]
    )

    encoded_df = pd.DataFrame(
        encoded_data,
        columns=encoder.get_feature_names_out()
    )


    # --------------------------------------
    # 4. Combine features
    # --------------------------------------

    X_filtered = pd.concat(
        [
            numeric_features,
            encoded_df.reset_index(drop=True)
        ],
        axis=1
    )


    # --------------------------------------
    # 5. Scale filtered meals
    # --------------------------------------

    X_filtered_scaled = scaler.transform(
        X_filtered
    )


    # --------------------------------------
    # 6. Create target meal
    # --------------------------------------

    target_carbs = filtered_df["carbs"].mean()

    target_fat = filtered_df["fat"].mean()

    target_data = pd.DataFrame([
        {
            "calories": target_calories,
            "protein": target_protein,
            "carbs": target_carbs,
            "fat": target_fat,
            "diet": diet,
            "meal_type": meal_type
        }
    ])


    # --------------------------------------
    # 7. Encode target
    # --------------------------------------

    target_encoded = encoder.transform(
        target_data[
            [
                "diet",
                "meal_type"
            ]
        ]
    )

    target_encoded_df = pd.DataFrame(
        target_encoded,
        columns=encoder.get_feature_names_out()
    )


    # --------------------------------------
    # 8. Combine target features
    # --------------------------------------

    target_X = pd.concat(
        [
            target_data[
                [
                    "calories",
                    "protein",
                    "carbs",
                    "fat"
                ]
            ].reset_index(drop=True),

            target_encoded_df.reset_index(drop=True)
        ],
        axis=1
    )


    # --------------------------------------
    # 9. Scale target
    # --------------------------------------

    target_X_scaled = scaler.transform(
        target_X
    )


    # --------------------------------------
    # 10. Create KNN model
    # --------------------------------------

    filtered_model = NearestNeighbors(
        n_neighbors=min(3, len(filtered_df)),
        metric="euclidean"
    )


    # --------------------------------------
    # 11. Train KNN on filtered meals
    # --------------------------------------

    filtered_model.fit(
        X_filtered_scaled
    )


    # --------------------------------------
    # 12. Find nearest meals
    # --------------------------------------

    distances, indices = filtered_model.kneighbors(
        target_X_scaled
    )


    # --------------------------------------
    # 13. Get recommendations
    # --------------------------------------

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


    # --------------------------------------
    # 14. Return recommendations
    # --------------------------------------

    return recommendations


# ==========================================
# TEST AI MODEL
# ==========================================

if __name__ == "__main__":

    result = recommend_meals_by_ai(
        target_calories=400,
        target_protein=20,
        diet="vegetarian",
        meal_type="breakfast"
    )

    print("\nAI Recommendations:")
    print("-------------------")

    for meal in result:

        print(
            meal["name"],
            "| Calories:",
            meal["calories"],
            "| Protein:",
            meal["protein"],
            "| Distance:",
            meal["distance"]
        )