import sqlite3

from database import get_connection, add_meals_from_dataset
from meals_data import meals


connection = get_connection()
cursor = connection.cursor()

# Remove old recipes
cursor.execute("DELETE FROM recipes")

connection.commit()
connection.close()


# Add the current dataset
add_meals_from_dataset(meals)

print(f"{len(meals)} meals added successfully")