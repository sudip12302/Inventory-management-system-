"""Restock flow for the MedStore application.

This module adds stock to existing medicines and generates a restock invoice.
"""

import bill_details
import read
import utils


def process_restock(inventory):
    """Run the restock workflow for existing inventory items."""
    restock_items = []
    while True:
        utils.display_inventory(inventory)

        item_id = utils.select_medicine_by_id(inventory)
        if item_id is None:
            print("Restock cancelled.")
            break

        med_data = inventory[item_id]
        unit_type = utils.read_unit_type("Restock")
        quantity = utils.read_int("Enter quantity: ", minimum=1)

        if unit_type == "tablet":
            unit_price = utils.read_float("Enter rate per tablet: ", default=med_data["price_tablet"], minimum=0.0)
            med_data["stock"] += quantity
            med_data["price_tablet"] = unit_price
        else:
            unit_price = utils.read_float("Enter rate per strip: ", default=med_data["price_strip"], minimum=0.0)
            med_data["stock"] += quantity * med_data["strip_size"]
            med_data["price_strip"] = unit_price

        restock_items.append({
            "name": med_data["name"],
            "brand": med_data["brand"],
            "unit_type": unit_type,
            "quantity": quantity,
            "unit_price": unit_price,
            "strip_size": med_data["strip_size"],
        })

        if input("Add another medicine to this restock? (y/n): ").strip().lower() != "y":
            break

    if restock_items:
        supplier_name = input("Enter supplier/vendor name: ").strip() or "Supplier"
        bill_details.create_restock_invoice(supplier_name, restock_items)
        read.write_inventory(inventory)
    else:
        print("No restock items were entered.")
