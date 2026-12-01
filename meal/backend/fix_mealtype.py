
import sqlite3

conn = sqlite3.connect("meal_planner.db")
cursor = conn.cursor()

# Normalize existing meal categories
cursor.execute("""
    UPDATE recipes
    SET meal_type = 'Breakfast'
    WHERE LOWER(TRIM(meal_type)) = 'breakfast'
""")

cursor.execute("""
    UPDATE recipes
    SET meal_type = 'Lunch'
    WHERE LOWER(TRIM(meal_type)) = 'lunch'
""")

cursor.execute("""
    UPDATE recipes
    SET meal_type = 'Dinner'
    WHERE LOWER(TRIM(meal_type)) = 'dinner'
""")

cursor.execute("""
    UPDATE recipes
    SET meal_type = 'Snacks'
    WHERE LOWER(TRIM(meal_type)) IN ('snack', 'snacks')
""")

conn.commit()

# Verify
cursor.execute("""
    SELECT meal_type, COUNT(*)
    FROM recipes
    GROUP BY meal_type
""")

print("Updated meal distribution:")

for row in cursor.fetchall():
    print(row)

conn.close()
