
# import sqlite3

# connection = sqlite3.connect("restaurant.sqlite")

# category = "entree"
# budget_cents = 2000

# # (""") let us write multi-line string in Python
# query = """
# SELECT name, price_cents
# FROM menu
# WHERE category = ? AND price_cents < ? 
# ORDER BY price_cents, name
# """

# rows = connection.execute(query, (category, budget_cents)).fetchall()

# for name, price_cents in rows:
#     print(f"{name}: ${price_cents / 100:.2f}")

# connection.close()

# # Line: 13 ----
# # ? -> pass in values from a customer’s request later on
# # + protects db from accidental syntax errors or security issues (SQL injection)

############ --- ########## --- ######### --- ###########


# Adding FUNCTION: ---->>
import sqlite3

def find_menu_items(category, budget_cents):
    connection = sqlite3.connect("restaurant.sqlite")

    query = """
    SELECT name, price_cents
    FROM menu
    WHERE category = ? AND price_cents < ?
    ORDER BY price_cents, name
    """

    rows = connection.execute(query, (category, budget_cents)).fetchall()
    connection.close()
    return rows

# Search the menu by dietary preference --->>

def find_dietary_items(tag, category, budget_cents):
    connection = sqlite3.connect("restaurant.sqlite")

    query = """
    SELECT m.name, m.price_cents, d.scope
    FROM menu AS m
    JOIN menu_dietary_tags AS d ON m.id = d.menu_id
    WHERE d.tag = ?
      AND m.category = ?
      AND m.price_cents < ?
    ORDER BY m.price_cents, m.name
    """

    rows = connection.execute(query, (tag, category, budget_cents)).fetchall()
    connection.close()
    return rows


###############
# “What changes can I request for the House Burger, and how much do they cost?”

def find_modifications(dish_name):
    connection = sqlite3.connect("restaurant.sqlite")

    query = """
    SELECT mm.modification, mm.extra_cents
    FROM menu AS m
    JOIN menu_modifications AS mm ON m.id = mm.menu_id
    WHERE m.name = ? COLLATE NOCASE
    ORDER BY mm.modification
    """

    rows = connection.execute(query, (dish_name.strip(),)).fetchall()
    connection.close()
    return rows
##########################
 # Checking Allergy information: 
def check_allergen(dish_name, allergen):
    connection = sqlite3.connect("restaurant.sqlite")

    query = """
    SELECT a.ingredient_status, a.cross_contact_status
    FROM menu AS m
    JOIN menu_allergens AS a ON m.id = a.menu_id
    WHERE m.name = ? COLLATE NOCASE
      AND a.allergen = ? COLLATE NOCASE
    """
# above:
## COLLATE NOCASE lets pesto pasta match Pesto Pasta. 
# The two ? placeholders receive the dish name and allergen in order. 

    row = connection.execute(
        query, (dish_name.strip(), allergen.strip())
    ).fetchone()
    connection.close()

    if row is None:
        return {
            "record_found": False,
            "ingredient_status": "unknown",
            "cross_contact_status": "unknown",
        }

    ingredient_status, cross_contact_status = row
    return {
        "record_found": True,
        "ingredient_status": ingredient_status,
        "cross_contact_status": cross_contact_status,
    }






if __name__ == "__main__":
    matches = find_menu_items("entree", 1800)
    print("\nAll entrees under $18: ") 

    for name, price_cents in matches:
        print(f"{name}: ${price_cents / 100: .2f}")

    
    dietary_matches = find_dietary_items("vegetarian", "entree", 2000)
    print("\nVegetarian entrees under $20: ") 

    for name, price_cents, scope in dietary_matches:
        print(f"{name}: ${price_cents / 100:.2f} ({scope})")


    ## MODIFYING EXISTING DISH ---->>>
    dish_name = "House Burger"
    modifications = find_modifications(dish_name)

    print(f"\nDocumented changes for {dish_name}")

    if modifications:
        for modification, extra_cents in modifications:
            cost = (
                "no extra charge"
                if extra_cents == 0
                else f"${extra_cents / 100:.2f} extra"
            )
            print(f"{modification} ({cost})")
    else:
        print("No changes are documented for this dish. Check with staff.")
    
    print(check_allergen("Pesto Pasta", "milk"))
    print(check_allergen("Lemon Sorbet", "peanut"))