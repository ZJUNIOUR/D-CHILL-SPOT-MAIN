"""Apply restaurant menu changes after validating the Clover export."""

BEVERAGES = {
    "100% Pure Cane Juice", "Drinks Refill 12 Oz", "Drinks Refill 16 Oz",
    "Drinks Refill 32 Oz", "Sour Sop Tea", "Coconut Water",
    "JelliMon 100% Coconut Water", "Can Coconut Water", "Gatorade Small",
    "Gatorade Large", "Fountain Soda Small", "Fountain Soda Large",
    "Mint Tea", "Uncle Waithley's Ginger Beer", "Tropical Delight Juice",
    "Lemonade Medium",
}


def public_categories(item):
    name = item["name"]
    if name in BEVERAGES:
        return ["BEVERAGES"]
    if name == "1/3 Pan Wings":
        return ["Catering"]
    if name in {
        "Food Truck Chicken", "Chicken Meal Food Truck",
        "Tru Juice", "BAK Sodas", "SplashJuice Drink", "Special 12 Oz Drink",
    }:
        return []
    return [c for c in (item["categories"] or ["Other"]) if c != "Food Truck"]
