
import sqlite3

conn = sqlite3.connect("meal_planner.db")
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM recipes")
print("Total recipes:", cursor.fetchone()[0])

cursor.execute("""
    SELECT meal_type, COUNT(*)
    FROM recipes
    GROUP BY meal_type
""")

print("\nMeal distribution:")

for row in cursor.fetchall():
    print(row)

conn.close()