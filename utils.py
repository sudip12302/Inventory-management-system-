"""Utility helpers for MedStore inventory and user interaction."""

import os

# Store the inventory file in the same folder as this module.
INVENTORY_FILE = os.path.join(os.path.dirname(__file__), "Inventory.txt")


def create_medicine_entry(medicine_id, name, brand, stock, strip_size, price_tablet, price_strip):
    """Create a medicine dictionary with a consistent structure."""
    return {
        "id": medicine_id,
        "name": name,
        "brand": brand,
        "stock": stock,
        "strip_size": strip_size,
        "price_tablet": price_tablet,
        "price_strip": price_strip
    }


def generate_unique_medicine_id(inventory):
    """Generate a new numeric medicine ID that does not clash with existing IDs."""
    if not inventory:
        return "1"
    try:
        max_id = max(int(med_id) for med_id in inventory.keys())
        return str(max_id + 1)
    except (ValueError, AttributeError):
        # Fall back to a simple count if IDs are non-numeric.
        return str(len(inventory) + 1)


def read_int(user_input, minimum=0):
    """Prompt until the user enters a valid integer greater than or equal to minimum."""
    while True:
        value = input(user_input).strip()
        if not value.isdigit():
            print("Please enter a valid number.")
            continue
        number = int(value)
        if number < minimum:
            print(f"Please enter a value greater than or equal to {minimum}.")
            continue
        return number


def read_float(user_input, default=None, minimum=0.0):
    """Prompt until the user enters a valid float value."""
    while True:
        value = input(user_input).strip()
        if value == "":
            return default
        try:
            number = float(value)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if number < minimum:
            print(f"Please enter a value greater than or equal to {minimum}.")
            continue
        return number


def read_unit_type(action_name):
    """Ask the user to choose between strip and tablet unit types."""
    while True:
        unit_type = input(f"{action_name} (s for strip, t for tablet): ").strip().lower()
        if unit_type in ("s", "strip", "strips"):
            return "strip"
        if unit_type in ("t", "tablet", "tablets"):
            return "tablet"
        print("Enter 's' for strip or 't' for tablet.")


def is_low_stock(stock, strip_size):
    """Return True when a medicine's stock is considered low."""
    if stock <= 0:
        return False
    low_stock_limit = max(10, strip_size * 2)
    return stock <= low_stock_limit


def filter_medicines(inventory, search_term=None, include_out_of_stock=False):
    """Return a filtered list of medicines based on search term and stock status."""
    medicines = []
    for med_id, data in inventory.items():
        if not include_out_of_stock and data["stock"] <= 0:
            continue
        if search_term and search_term.lower() not in data["name"].lower():
            continue
        medicines.append((med_id, data))
    return medicines


def display_medicine_options(medicine_list):
    """Display a list of medicines for the user to choose from."""
    if not medicine_list:
        print("No matching medicines available.")
        return

    print("\nAvailable medicine options:")
    for idx, (med_id, data) in enumerate(medicine_list, start=1):
        print(f"[{idx}] {data['name']}", end="  ")
    print("\n")


def select_medicine_by_id(inventory):
    """Let the user select a medicine by ID or by searching with a substring."""
    while True:
        user_input = input("Enter medicine ID to select directly, search term to filter, or 'a' to show all: ").strip()
        if user_input.lower() == "a":
            search_term = None
        elif user_input in inventory:
            return user_input
        elif user_input.isalpha():
            search_term = user_input
        else:
            print("Invalid input. Enter a valid medicine ID, search term to filter, or 'a' to show all.")
            continue

        medicine_list = filter_medicines(inventory, search_term)
        if not medicine_list:
            print("No available medicines found for that search.")
            continue

        display_medicine_options(medicine_list)

        selection = input("Enter medicine ID or list number to select, 's' to search again, or 'c' to cancel: ").strip()
        if selection.lower() == "s":
            continue
        if selection.lower() == "c":
            return None
        if selection in inventory:
            return selection
        if selection.isdigit():
            selected_number = int(selection)
            if 1 <= selected_number <= len(medicine_list):
                return medicine_list[selected_number - 1][0]

        print("Invalid medicine selection. Please enter a valid ID or number.")


def display_inventory(inventory):
    """Print current inventory details with pricing and stock status."""
    print("\nAvailable Medicines:")
    print(f"{'ID':<8} {'Medicine':<30} {'Brand':<18} {'Stock':<8} {'Tabs/Strip':<12} {'Tablet Price':<14} {'Strip Price':<14} {'Status':<12}")
    print("-" * 130)
    low_stock_entries = []
    for med_id, data in inventory.items():
        if data["stock"] <= 0:
            status = "Out of Stock"
        elif is_low_stock(data["stock"], data["strip_size"]):
            status = "Low Stock"
            low_stock_entries.append(data)
        else:
            status = "Available"
        print(
            f"{med_id:<8.8} {data['name']:<30.30} {data['brand']:<18.18} {data['stock']:<8} {data['strip_size']:<12} "
            f"{data['price_tablet']:<14.2f} {data['price_strip']:<14.2f} {status:<12}"
        )
    print("-" * 126)
    if low_stock_entries:
        print("ALERT: Low stock on the following medicines:")
        for entry in low_stock_entries:
            print(f" - {entry['name']} ({entry['stock']} units remaining)")
    print("\n")
