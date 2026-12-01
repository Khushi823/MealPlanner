
import sqlite3
import pandas as pd
import shutil
import os

# File names
EXCEL_FILE = "cleaned dataset.csv.xlsx"
DATABASE_FILE = "meal_planner.db"

# 1. Check that both files exist
if not os.path.exists(EXCEL_FILE):
    raise FileNotFoundError(f"{EXCEL_FILE} not found")

if not os.path.exists(DATABASE_FILE):
    raise FileNotFoundError(f"{DATABASE_FILE} not found")

# 2. Create a database backup before importing
shutil.copy2(
    DATABASE_FILE,
    "meal_planner_backup.db"
)

print("Database backup created.")

# 3. Read Excel dataset
df = pd.read_excel(EXCEL_FILE)
print(df.columns.tolist())

# 4. Connect to existing SQLite database
conn = sqlite3.connect(DATABASE_FILE)
cursor = conn.cursor()

inserted = 0
skipped = 0
invalid = 0

try:
    
  for _, row in df.iterrows():

    name = str(row["name"]).strip()
    meal_type = str(row["meal_type"]).strip().title()
    diet = str(row["diet"]).strip()
    ingredients = str(row["ingredients"]).strip()

    calories = pd.to_numeric(row["calories"], errors="coerce")
    protein = pd.to_numeric(row["protein"], errors="coerce")
    carbs = pd.to_numeric(row["carbs"], errors="coerce")
    fat = pd.to_numeric(row["fat"], errors="coerce")

    if pd.isna(calories) or pd.isna(protein) or \
       pd.isna(carbs) or pd.isna(fat):
        invalid += 1
        continue

    if meal_type not in {"Breakfast", "Lunch", "Snacks", "Dinner"}:
        invalid += 1
        continue

    cursor.execute("""
        SELECT id FROM recipes
        WHERE name = ?
        AND meal_type = ?
        AND ingredients = ?
        LIMIT 1
    """, (name, meal_type, ingredients))

    if cursor.fetchone():
        skipped += 1
        continue

    cursor.execute("""
        INSERT INTO recipes
        (name, meal_type, calories, protein, carbs, fat, diet, ingredients)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name, meal_type, float(calories),
        float(protein), float(carbs), float(fat),
        diet, ingredients
    ))

    inserted += 1

  conn.commit()

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()

print("\nIMPORT COMPLETED")
print("New recipes inserted:", inserted)
print("Already existing variants skipped:", skipped)
print("Incomplete or invalid records skipped:", invalid)
