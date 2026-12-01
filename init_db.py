import sqlite3

# Reading the SQL file:
with open("seed.sql", "r", encoding="utf-8") as file:
    sql_script = file.read()

# Creating the database and running SQL file:
connection = sqlite3.connect("restaurant.sqlite")
connection.execute("PRAGMA foreign_keys = ON") # PRAGMA--> tells SQLite to check that,
# the dietary tags and modifications reference real menu IDs.
connection.executescript(sql_script)

# Asking the database to give the saved menu items:
row = connection.execute("SELECT COUNT(*) FROM menu").fetchone()
# --> above: .fetchone(): Grabs that single answer from the database. 
# SQLite returns it as a small list-like bundle (a tuple), such as (5,)
print(f"Menu items saved {row[0]}")

## DIETARY MODIFICATION AND MENU_MODIFICATION UPDATE:

tag_count = connection.execute(
    "SELECT COUNT(*) FROM menu_dietary_tags"
).fetchone()[0]

modification_count = connection.execute(
    "SELECT COUNT(*) FROM menu_modifications"
).fetchone()[0]

print(f"Dietary tags saved: {tag_count}")
print(f"Menu modifications saved: {modification_count}")
connection.close()