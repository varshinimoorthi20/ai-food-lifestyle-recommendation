import csv
import random

# Define base items and variations to generate 1000+ unique items
base_foods = [
    {"name": "Oats", "cal": 389, "p": 16.9, "c": 66.3, "f": 6.9, "diet": "veg", "tags": "breakfast, fiber"},
    {"name": "Rice", "cal": 130, "p": 2.7, "c": 28, "f": 0.3, "diet": "veg", "tags": "lunch, dinner, carb"},
    {"name": "Chicken", "cal": 165, "p": 31, "c": 0, "f": 3.6, "diet": "non-veg", "tags": "lunch, dinner, high-protein"},
    {"name": "Paneer", "cal": 265, "p": 18, "c": 5, "f": 20, "diet": "veg", "tags": "lunch, dinner, protein"},
    {"name": "Dal", "cal": 150, "p": 8, "c": 20, "f": 5, "diet": "veg", "tags": "lunch, dinner, protein"},
    {"name": "Salad", "cal": 100, "p": 2, "c": 10, "f": 5, "diet": "vegan", "tags": "snack, side, light"},
    {"name": "Smoothie", "cal": 200, "p": 10, "c": 30, "f": 5, "diet": "veg", "tags": "breakfast, snack"},
    {"name": "Sandwich", "cal": 250, "p": 10, "c": 35, "f": 8, "diet": "veg", "tags": "breakfast, lunch, snack"},
    {"name": "Soup", "cal": 80, "p": 4, "c": 10, "f": 2, "diet": "vegan", "tags": "dinner, light"},
    {"name": "Yogurt", "cal": 60, "p": 10, "c": 4, "f": 0, "diet": "veg", "tags": "snack, breakfast"},
    {"name": "Pasta", "cal": 150, "p": 6, "c": 30, "f": 2, "diet": "veg", "tags": "lunch, dinner"},
    {"name": "Fish", "cal": 180, "p": 22, "c": 0, "f": 10, "diet": "non-veg", "tags": "lunch, dinner, protein"},
    {"name": "Tofu", "cal": 140, "p": 15, "c": 4, "f": 8, "diet": "vegan", "tags": "lunch, dinner, protein"},
    {"name": "Egg", "cal": 155, "p": 13, "c": 1, "f": 11, "diet": "non-veg", "tags": "breakfast, protein"},
    {"name": "Apple", "cal": 52, "p": 0.3, "c": 14, "f": 0.2, "diet": "vegan", "tags": "snack, fruit"},
    {"name": "Banana", "cal": 89, "p": 1.1, "c": 23, "f": 0.3, "diet": "vegan", "tags": "snack, fruit"},
    {"name": "Milk", "cal": 42, "p": 3.4, "c": 5, "f": 1, "diet": "veg", "tags": "snack, drink"},
    {"name": "Dosa", "cal": 168, "p": 4, "c": 29, "f": 4, "diet": "veg", "tags": "breakfast, indian"},
    {"name": "Idli", "cal": 39, "p": 2, "c": 8, "f": 0, "diet": "veg", "tags": "breakfast, indian, light"},
    {"name": "Roti", "cal": 120, "p": 3, "c": 20, "f": 3, "diet": "veg", "tags": "lunch, dinner, indian"},
]

styles = ["Spicy", "Grilled", "Boiled", "Masala", "Herbed", "Roasted", "Fried", "Steam", "Baked", "Curry", "Gravy", "Stir-fry", "Lemon", "Garlic", "Pepper", "Sweet", "Sour", "Savory", "Creamy", "Crispy"]
extras = ["with Mint", "with Peas", "with Corn", "Bowl", "Platter", "Combo", "Wrap", "Roll", "Salad", "Soup", "Stew", "Mix", "Special", "Supreme", "Delight", "Crunch", "Zest", "Blast", "Fusion", "Style"]

def generate_dataset():
    data = []
    seen_names = set()
    
    # 1. Add Base Items First
    for b in base_foods:
        full_name = f"{b['name']} (Standard)"
        data.append([full_name, b['cal'], b['p'], b['c'], b['f'], b['diet'], b['tags']])
        seen_names.add(full_name)

    # 2. Generate Variations
    target = 1050
    while len(data) < target:
        base = random.choice(base_foods)
        style = random.choice(styles)
        extra = random.choice(extras)
        
        # Construct Name
        if random.random() > 0.5:
            name = f"{style} {base['name']} {extra}"
        else:
            name = f"{base['name']} {style} ({extra})"
            
        if name in seen_names:
            continue
            
        # Variate Nutrition (+- 20%)
        factor = random.uniform(0.8, 1.2)
        cal = int(base['cal'] * factor)
        p = round(base['p'] * factor, 1)
        c = round(base['c'] * factor, 1)
        f = round(base['f'] * factor, 1)
        
        data.append([name, cal, p, c, f, base['diet'], base['tags']])
        seen_names.add(name)
        
    # Write to CSV
    with open(r"c:/Users/kumar/OneDrive/Desktop/ai-food-assistant/backend/data/foods.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["food_name", "calories", "protein", "carbs", "fat", "diet_type", "tags"])
        writer.writerows(data)
        
    print(f"Successfully generated {len(data)} items.")

if __name__ == "__main__":
    generate_dataset()
