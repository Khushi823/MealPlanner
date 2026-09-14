from database import get_connection

connection = get_connection()
cursor = connection.cursor()

from database import clear_recipes

clear_recipes()