"""Inventory file input/output helpers for MedStore."""

import utils


def write_inventory(inventory):
    """Save the inventory dictionary back to the inventory file."""
    try:
        with open(utils.INVENTORY_FILE, "w") as file:
            for med_id, data in inventory.items():
                file.write(
                    f"{med_id}, {data['name']}, {data['brand']}, {data['stock']}, {data['price_tablet']:.2f}, {data['price_strip']:.2f}, {data['strip_size']}\n"
                )
    except OSError as exc:
        print(f"Unable to write inventory file: {exc}")


def read_inventory():
    """Load the inventory from the inventory file into a dictionary."""
    inventory = {}
    try:
        with open(utils.INVENTORY_FILE, "r") as file:
            for line in file:
                parts = line.strip().split(", ")
                if len(parts) == 7:
                    med_id = parts[0]
                    name = parts[1]
                    brand = parts[2]
                    stock = int(parts[3])
                    price_tablet = float(parts[4])
                    price_strip = float(parts[5])
                    strip_size = int(parts[6])
                else:
                    # Ignore any lines that do not have the expected format.
                    continue
                inventory[med_id] = utils.create_medicine_entry(
                    med_id,
                    name,
                    brand,
                    stock,
                    strip_size,
                    price_tablet,
                    price_strip,
                )
    except FileNotFoundError:
        print(f"Inventory file not found at: {utils.INVENTORY_FILE}")
    return inventory



