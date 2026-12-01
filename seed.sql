CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0)
);

INSERT OR IGNORE INTO menu (id, name, category, description, price_cents)
VALUES
    (1, 'Tomato Basil Soup', 'starter', 'Roasted tomato soup with toasted sourdough.', 750),
    (2, 'Crispy Brussels Sprouts', 'starter', 'Roasted sprouts with balsamic glaze and lemon.', 1050),
    (3, 'Chicken Wings', 'starter', 'Eight Buffalo or barbecue wings with ranch.', 1350),
    (4, 'Spinach Artichoke Dip', 'starter', 'Warm spinach and artichoke dip with tortilla chips.', 1150),
    (5, 'Garden Salad', 'salad', 'Mixed greens, cucumber, tomatoes, and house vinaigrette.', 950),
    (6, 'Chicken Caesar Salad', 'salad', 'Romaine, grilled chicken, Parmesan, and croutons.', 1495),
    (7, 'Harvest Grain Bowl', 'salad', 'Farro, sweet potatoes, chickpeas, kale, and lemon dressing.', 1395),
    (8, 'House Burger', 'sandwich', 'Beef patty with cheddar, pickles, house sauce, and fries.', 1595),
    (9, 'Black Bean Burger', 'sandwich', 'Black bean patty with pickled onions, chipotle mayo, and fries.', 1495),
    (10, 'Grilled Chicken Sandwich', 'sandwich', 'Grilled chicken, lettuce, tomato, herb mayo, and fries.', 1525),
    (11, 'Turkey Club', 'sandwich', 'Turkey, bacon, lettuce, tomato, and mayo on sourdough.', 1450),
    (12, 'Grilled Salmon', 'entree', 'Salmon with lemon butter, roasted potatoes, and seasonal vegetables.', 2395),
    (13, 'Shrimp Tacos', 'entree', 'Three shrimp tacos with cabbage slaw, lime crema, and black beans.', 1795),
    (14, 'Grilled Chicken Plate', 'entree', 'Lemon-herb chicken with rice pilaf and roasted carrots.', 1795),
    (15, 'Pesto Pasta', 'entree', 'Penne with basil pesto, cherry tomatoes, and Parmesan.', 1695),
    (16, 'Mushroom Risotto', 'entree', 'Arborio rice with cremini mushrooms, herbs, and Parmesan.', 1850),
    (17, 'Braised Short Ribs', 'entree', 'Slow-braised beef with mashed potatoes and pan gravy.', 2595),
    (18, 'Sesame Noodles', 'entree', 'Noodles with sesame-soy sauce, scallions, carrots, and cabbage.', 1495),
    (19, 'Crispy Fries', 'side', 'Skin-on fries with sea salt.', 550),
    (20, 'Roasted Carrots', 'side', 'Roasted carrots with olive oil and parsley.', 650),
    (21, 'Rice Pilaf', 'side', 'Seasoned long-grain rice with herbs.', 550),
    (22, 'Chocolate Cake', 'dessert', 'Layered chocolate cake with chocolate frosting.', 850),
    (23, 'Lemon Sorbet', 'dessert', 'Two scoops of lemon sorbet.', 650),
    (24, 'Apple Crisp', 'dessert', 'Warm baked apples with oat crumble and vanilla ice cream.', 825),
    (25, 'Unsweetened Iced Tea', 'drink', 'Fresh-brewed black tea served over ice.', 325),
    (26, 'House Lemonade', 'drink', 'Lemonade made with lemon juice and cane sugar.', 450),
    (27, 'Sparkling Water', 'drink', 'Chilled bottled sparkling water.', 395);

-----------------------------------------------------------------------------------------------
--- RESERVATION --->>>
-- Purpose: Giving the voice agent data to answer a second question: 
-- “Do you have room for four at 7 p.m.?”

CREATE Table if Not Exists reservations (
    id integer primary key,
    guest_name text not null,
    reservation_date text not null,
    reservation_time text not null,
    party_size integer not null check (party_size > 0),
    status text not null check (status IN ('confirmed', 'cancelled'))

);

INSERT OR IGNORE INTO reservations (
    id, guest_name, reservation_date, reservation_time, party_size, status
)

VALUES
    (1, 'Demo Guest A', '2030-06-15', '19:00', 4, 'confirmed'),
    (2, 'Demo Guest B', '2030-06-15', '19:00', 6, 'confirmed'),
    (3, 'Demo Guest C', '2030-06-15', '19:00', 2, 'cancelled'),
    (4, 'Demo Guest D', '2030-06-15', '19:30', 3, 'confirmed');

-----------------------------------------------------------------------------------------------
--- ALLERGY ---->>>
-- Agent take notes on allergy:
CREATE TABLE IF NOT EXISTS menu_allergens (
    menu_id INTEGER NOT NULL REFERENCES menu(id),
    allergen TEXT NOT NULL,
    ingredient_status TEXT NOT NULL
        CHECK (ingredient_status IN ('contains', 'not_listed', 'unknown')),
    cross_contact_status TEXT NOT NULL
        CHECK (cross_contact_status IN ('possible', 'not_identified', 'unknown')),
    PRIMARY KEY (menu_id, allergen) 
-->> A composite primary key: combination of "dish + allergen" must be unique
);

-- Fictional kitchen records for testing the voice agent.
INSERT OR IGNORE INTO menu_allergens (
    menu_id, allergen, ingredient_status, cross_contact_status
)
VALUES
    (15, 'milk', 'contains', 'unknown'),             -- Pesto Pasta
    (18, 'sesame', 'contains', 'unknown'),           -- Sesame Noodles
    (19, 'wheat', 'not_listed', 'possible'),         -- Crispy Fries
    (23, 'milk', 'not_listed', 'not_identified'),     -- Lemon Sorbet
    (23, 'sesame', 'unknown', 'unknown');            -- Lemon Sorbet

-- ingredient_status: 'not_listed' rather than 'allergen-free' -> as I'm not sure whether it has allergy!
-- cross_contact_status: tracks shared fryer/preperatory step or, exposure 
---- Crispy Fries don't list wheat as an ingredient ('not_listed'), 
------ but cross-contact is 'possible' through Shared Fryer

-----------------------------------------------------------------------------------------------
-- DIETARY OPTIONS ---->>>>
-- Dietary options documented by my fictional restaurant.
CREATE TABLE IF NOT EXISTS menu_dietary_tags (
    menu_id INTEGER NOT NULL REFERENCES menu(id),
    tag TEXT NOT NULL,
    scope TEXT NOT NULL,
    PRIMARY KEY (menu_id, tag)
);

INSERT OR IGNORE INTO menu_dietary_tags (menu_id, tag, scope)
VALUES
    (5, 'vegetarian', 'whole dish'),        -- Garden Salad
    (7, 'vegan', 'whole dish'),             -- Harvest Grain Bowl
    (7, 'vegetarian', 'whole dish'),        -- Harvest Grain Bowl
    (9, 'vegetarian', 'whole dish'),        -- Black Bean Burger
    (12, 'seafood', 'salmon'),             -- Grilled Salmon
    (13, 'seafood', 'shrimp'),             -- Shrimp Tacos
    (14, 'halal', 'chicken sourcing only'), -- Grilled Chicken Plate
    (16, 'vegetarian', 'whole dish'),       -- Mushroom Risotto
    (20, 'vegan', 'whole dish'),            -- Roasted Carrots
    (20, 'vegetarian', 'whole dish');       -- Roasted Carrots

-----------------------------------------------------------------------------------------------
--- MENU MODIFICATIONS ---->>>
-- Dish changes the kitchen offers and their extra cost in cents.
CREATE TABLE IF NOT EXISTS menu_modifications (
    menu_id INTEGER NOT NULL REFERENCES menu(id),
    modification TEXT NOT NULL,
    extra_cents INTEGER NOT NULL CHECK (extra_cents >= 0),
    PRIMARY KEY (menu_id, modification)
);

INSERT OR IGNORE INTO menu_modifications (menu_id, modification, extra_cents)
VALUES
    (5, 'dressing on the side', 0),         -- Garden Salad
    (8, 'swap fries for garden salad', 200), -- House Burger
    (9, 'no pickled onions', 0),             -- Black Bean Burger
    (12, 'lemon butter on the side', 0);     -- Grilled Salmon