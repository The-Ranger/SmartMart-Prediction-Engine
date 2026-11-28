"""Facts from the training data, shared by the API and the Streamlit site.

This module has no imports so both programs can load it cheaply.
"""

# The data was collected in 2013 and the model was trained on
# Outlet_Age = 2013 - Outlet_Establishment_Year. Do not use the current year.
DATA_YEAR = 2013

ITEM_TYPES = (
    "Baking Goods", "Breads", "Breakfast", "Canned", "Dairy", "Frozen Foods",
    "Fruits and Vegetables", "Hard Drinks", "Health and Hygiene", "Household",
    "Meat", "Others", "Seafood", "Snack Foods", "Soft Drinks", "Starchy Foods",
)
FAT_CONTENTS = ("Low Fat", "Regular")
ITEM_CATEGORIES = ("Food", "Drinks", "Non-Consumable")

_DRINK_TYPES = ("Hard Drinks", "Soft Drinks")
_NON_CONSUMABLE_TYPES = ("Health and Hygiene", "Household", "Others")


def categories_for(item_type):
    """Item categories that occur in the training data for an item type."""
    if item_type == "Dairy":
        return ("Food", "Drinks")
    if item_type in _DRINK_TYPES:
        return ("Drinks",)
    if item_type in _NON_CONSUMABLE_TYPES:
        return ("Non-Consumable",)
    return ("Food",)


def fat_contents_for(item_type, category):
    """Fat content values that occur in the training data.

    Non-consumables, hard drinks and dairy drinks only appear as Low Fat.
    """
    if (
        category == "Non-Consumable"
        or item_type == "Hard Drinks"
        or (item_type == "Dairy" and category == "Drinks")
    ):
        return ("Low Fat",)
    return FAT_CONTENTS


OUTLET_TYPES = ("Grocery Store", "Supermarket Type1", "Supermarket Type2", "Supermarket Type3")
OUTLET_SIZES = ("Small", "Medium", "High")
LOCATION_TIERS = ("Tier 1", "Tier 2", "Tier 3")
# Opening years covered by the training data.
YEAR_RANGE = (1985, 2009)

# The ten stores in train.csv: (type, size, location tier, year established).
# OUT010, OUT017 and OUT045 have no size in the raw data. "Small" is the value
# used for them during training.
OUTLETS = {
    "OUT010": ("Grocery Store", "Small", "Tier 3", 1998),
    "OUT013": ("Supermarket Type1", "High", "Tier 3", 1987),
    "OUT017": ("Supermarket Type1", "Small", "Tier 2", 2007),
    "OUT018": ("Supermarket Type2", "Medium", "Tier 3", 2009),
    "OUT019": ("Grocery Store", "Small", "Tier 1", 1985),
    "OUT027": ("Supermarket Type3", "Medium", "Tier 3", 1985),
    "OUT035": ("Supermarket Type1", "Small", "Tier 2", 2004),
    "OUT045": ("Supermarket Type1", "Small", "Tier 2", 2002),
    "OUT046": ("Supermarket Type1", "Small", "Tier 1", 1997),
    "OUT049": ("Supermarket Type1", "Medium", "Tier 1", 1999),
}
