from sklearn.neighbors import NearestNeighbors
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from meals_data import meals
from sklearn.preprocessing import StandardScaler


# Load dataset
df = pd.DataFrame(meals)

print("Number of meals:", len(df))


# Numerical features
numeric_features = df[
    [
        "calories",
        "protein",
        "carbs",
        "fat"
    ]
]


# Categorical features
encoder = OneHotEncoder(sparse_output=False)

encoded_data = encoder.fit_transform(
    df[
        [
            "diet",
            "meal_type"
        ]
    ]
)


# Convert encoded data to DataFrame
encoded_df = pd.DataFrame(
    encoded_data,
    columns=encoder.get_feature_names_out()
)


# Combine features
X = pd.concat(
    [
        numeric_features.reset_index(drop=True),
        encoded_df.reset_index(drop=True)
    ],
    axis=1
)


print("\nFinal features:")
print(X)


# Scale features
scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)


print("\nScaled features:")
print(X_scaled)

# Create KNN model
model = NearestNeighbors(
    n_neighbors=3,
    metric="euclidean"
)

# Train KNN model
model.fit(X_scaled)

print("\nKNN model trained successfully")
