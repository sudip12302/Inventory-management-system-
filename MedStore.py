"""Entry point for the MedStore application.

This module provides the main menu, sale operations, and the ability to add
new medicines to the inventory.
"""

import read
import bill_details
import restock
import utils


def process_sale(inventory):
    """Handle the customer sale workflow."""
    sale_items = []
    while True:
        utils.display_inventory(inventory)

        selected_id = utils.select_medicine_by_id(inventory)
        if selected_id is None:
            print("Sale cancelled.")
            break

        if selected_id not in inventory:
            print(f"Medicine ID {selected_id} is not available.")
            continue

        med_data = inventory[selected_id]
        if med_data["stock"] <= 0:
            print(f"{med_data['name']} is currently out of stock.")
            continue

        print(f"Selected: {med_data['name']} ({med_data['brand']})")
        print(f"Available Stock: {med_data['stock']} tablets")
        print(f"Tablet Price: {med_data['price_tablet']:.2f}, Strip Price: {med_data['price_strip']:.2f} (Strips: {med_data['strip_size']} tablets)")

        unit_type = utils.read_unit_type("Sell")
        if unit_type == "tablet":
            max_qty = med_data["stock"]
        else:
            max_qty = med_data["stock"] // med_data["strip_size"]

        if max_qty <= 0:
            print("No stock available for that unit type.")
            continue

        print(f"Available quantity: {max_qty}")
        quantity = utils.read_int("Enter quantity: ", minimum=1)
        if quantity > max_qty:
            print(f"Not enough stock. Available: {max_qty}")
            continue

        unit_price, discount_amount, original_price, original_total = bill_details.calculate_discounted_pricing(
            med_data,
            unit_type,
            quantity,
        )

        sale_items.append({
            "name": med_data["name"],
            "brand": med_data["brand"],
            "unit_type": unit_type,
            "quantity": quantity,
            "unit_price": unit_price,
            "original_unit_price": original_price,
            "original_total": original_total,
            "discount_amount": discount_amount,
            "strip_size": med_data["strip_size"],
        })

        if unit_type == "tablet":
            inventory[selected_id]["stock"] -= quantity
        else:
            inventory[selected_id]["stock"] -= quantity * med_data["strip_size"]

        read.write_inventory(inventory)
        print(f"Updated stock for {med_data['name']}: {inventory[selected_id]['stock']} units remaining.")
        utils.display_inventory(inventory)

        if input("Add another medicine to this sale? (y/n): ").strip().lower() != "y":
            break

    if sale_items:
        customer_name = input("Enter customer name: ").strip() or "Customer"
        customer_phone = input("Enter customer phone: ").strip() or "N/A"
        bill_details.create_sales_invoice(customer_name, customer_phone, sale_items)
    else:
        print("No sale items were entered.")


def add_new_medicine(inventory):
    """Add a new medicine record to the inventory."""
    print("\nAdd New Medicine")
    while True:
        med_id = input("Enter unique medicine ID (or press Enter to auto-generate): ").strip().upper()
        if med_id == "":
            med_id = utils.generate_unique_medicine_id(inventory)
        if med_id in inventory:
            print("That medicine ID already exists. Please choose a different ID.")
            if input("Try again? (y/n): ").strip().lower() != "y":
                return None
            continue

        name = input("Enter medicine name: ").strip()
        if not name:
            print("Medicine name cannot be empty.")
            continue
        if any(data["name"].lower() == name.lower() for data in inventory.values()):
            print("A medicine with this name already exists.")
            if input("Do you want to enter a different name? (y/n): ").strip().lower() != "y":
                return None
            continue

        brand = input("Enter brand/company name: ").strip() or "Unknown"
        stock = utils.read_int("Enter opening stock (tablets): ", minimum=0)
        strip_size = utils.read_int("Enter tablets per strip: ", minimum=1)
        price_tablet = utils.read_float("Enter tablet rate: ", default=0.0, minimum=0.0)
        price_strip = utils.read_float("Enter strip rate: ", default=0.0, minimum=0.0)

        inventory[med_id] = utils.create_medicine_entry(
            med_id,
            name,
            brand,
            stock,
            strip_size,
            price_tablet,
            price_strip,
        )
        read.write_inventory(inventory)
        print(f"Medicine '{name}' added with ID {med_id}.")
        return med_id


def main():
    """Start the main menu loop for the application."""
    inventory = read.read_inventory()
    if inventory is None:
        return

    while True:
        print("\nMedStore Pvt. Ltd. - Main Menu")
        print("1. Add new medicine")
        print("2. Sell medicines")
        print("3. Restock medicines")
        print("4. Show inventory")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_new_medicine(inventory)
        elif choice == "2":
            process_sale(inventory)
        elif choice == "3":
            restock.process_restock(inventory)
        elif choice == "4":
            utils.display_inventory(inventory)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Please choose a valid option.")


if __name__ == "__main__":
    main() 