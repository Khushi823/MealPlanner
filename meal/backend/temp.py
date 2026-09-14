import sqlite3
connection = sqlite3.connect("meal_planner.db")
cursor = connection.cursor()

cursor.execute("""
ALTER TABLE meals
ADD COLUMN meal_type TEXT
""")

connection.commit()
connection.close()

print("meal added successfully")