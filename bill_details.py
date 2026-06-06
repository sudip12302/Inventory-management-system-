"""Billing and invoice helpers for the MedStore application.

This module creates invoices for both sales and restock operations.
Each invoice is saved to a uniquely named daily text file.
"""

import glob
import os
from datetime import datetime

# Standard VAT percentage applied to all invoices.
VAT_RATE = 0.13


def _unique_filename(prefix):
    """Generate a unique daily filename for invoices.

    The invoice name uses the current date and adds a sequential number
    so multiple invoices on the same day do not overwrite each other.
    """
    today = datetime.now().strftime('%Y-%m-%d')
    if prefix == 'sales_invoice':
        file_prefix = 'bill'
    elif prefix == 'restock_invoice':
        file_prefix = 'restock'
    else:
        file_prefix = prefix

    pattern_prefix = f"{file_prefix}_{today}_"
    existing = [f for f in os.listdir('.') if f.startswith(pattern_prefix) and f.endswith('.txt')]

    sequence_numbers = []
    for filename in existing:
        try:
            number_str = os.path.splitext(filename)[0].rsplit('_', 1)[1]
            sequence_numbers.append(int(number_str))
        except (IndexError, ValueError):
            pass

    next_number = max(sequence_numbers, default=0) + 1
    return f"{file_prefix}_{today}_{next_number:03d}.txt"


def calculate_discounted_pricing(med_data, unit_type, quantity):
    """Calculate unit price and discount for a sale.

    Discount is applied only when the quantity is equivalent to 2 or more strips.
    For strip sales: 5% off if quantity >= 2 strips.
    For tablet sales: discount full strips at 5% if total tablets >= 2 * strip_size.
    """
    strip_size = med_data['strip_size']
    if unit_type == 'strip':
        original_unit_price = med_data['price_strip']
        original_total = original_unit_price * quantity
        if quantity >= 2:
            effective_unit_price = original_unit_price * 0.95
            discount_amount = (original_unit_price - effective_unit_price) * quantity
        else:
            effective_unit_price = original_unit_price
            discount_amount = 0
        return effective_unit_price, discount_amount, original_unit_price, original_total

    original_unit_price = med_data['price_tablet']
    if quantity >= 2 * strip_size:
        full_strips = quantity // strip_size
        remaining_tablets = quantity - full_strips * strip_size
        original_total = full_strips * med_data['price_strip'] + remaining_tablets * med_data['price_tablet']
        discounted_strip_value = full_strips * med_data['price_strip'] * 0.95
        remaining_value = remaining_tablets * med_data['price_tablet']
        total_value = discounted_strip_value + remaining_value
        effective_unit_price = total_value / quantity
        discount_amount = full_strips * med_data['price_strip'] * 0.05
    else:
        original_total = original_unit_price * quantity
        effective_unit_price = original_unit_price
        discount_amount = 0
    return effective_unit_price, discount_amount, original_unit_price, original_total


def _save_invoice(filename, lines):
    """Write invoice text lines to a file and confirm save.

    Returns the filename that was written.
    """
    with open(filename, "w") as f:
        f.writelines(lines)
    print(f"\nInvoice saved to {filename}")
    return filename


def calculate_bill(items):
    """Calculate invoice totals for a list of sale or restock items."""
    original_subtotal = sum(
        item.get("original_total", item.get("original_unit_price", item["unit_price"]) * item["quantity"])
        for item in items
    )
    discounted_subtotal = sum(item["unit_price"] * item["quantity"] for item in items)
    discount_amount = sum(item.get("discount_amount", 0) for item in items)
    vat = discounted_subtotal * VAT_RATE
    net_amount = discounted_subtotal + vat
    return original_subtotal, discounted_subtotal, vat, net_amount, discount_amount


def create_sales_invoice(customer_name, customer_phone, items, filename=None):
    """Create, print, and save a sales invoice."""
    if filename is None:
        filename = _unique_filename("sales_invoice")

    original_subtotal, discounted_subtotal, vat, net_amount, discount_amount = calculate_bill(items)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("=" * 104 + "\n")
    lines.append("                      MEDSTORE PVT. LTD. - SALES INVOICE\n")
    lines.append("=" * 104 + "\n")
    lines.append(f"Customer Name : {customer_name}\n")
    lines.append(f"Customer Phone: {customer_phone}\n")
    lines.append(f"Date/Time     : {timestamp}\n")
    lines.append("-" * 104 + "\n")
  
    lines.append(f"{'Medicine':25} {'Brand':18} {'Unit':8} {'Qty':>6} {'Rate':>12} {'Rate/Tab':>12} {'Tabs/Strip':>11} {'Amount':>12}\n")
    lines.append("-" * 111 + "\n")

    for item in items:
        discount_marker = " *" if item.get("discount_amount", 0) > 0 else ""
        amount = item["unit_price"] * item["quantity"]
        if item["unit_type"] == "strip":
            rate_display = f"{item['unit_price']:.2f}"
            rate_tab_display = f"{item['unit_price'] / item['strip_size']:.2f}"
        else:
            rate_display = f"{item['unit_price']:.2f}"
            rate_tab_display = "-"
        lines.append(
            f"{item['name'][:25]:25} {item['brand'][:18]:18} {item['unit_type']:<8} {item['quantity']:>6} {rate_display:>12} {rate_tab_display:>12} {item['strip_size']:>11} {amount:>12.2f}{discount_marker}\n"
        )

    lines.append("-" * 104 + "\n")
    if discount_amount > 0:
        lines.append(f"{'Original subtotal:':<75} {original_subtotal:<18.2f}\n")
        lines.append(f"{'Discount total:':<75} {discount_amount:<18.2f}\n")
    lines.append(f"{'Subtotal:':<75} {discounted_subtotal:<18.2f}\n")
    lines.append(f"{'VAT (13%):':<75} {vat:<18.2f}\n")
    lines.append(f"{'Net amount:':<75} {net_amount:<18.2f}\n")
    lines.append("=" * 104 + "\n")
    lines.append("Thank you for choosing MedStore Pvt. Ltd.\n")
    lines.append("=" * 84 + "\n")

    print("\n" + "".join(lines))
    return _save_invoice(filename, lines)


def create_restock_invoice(supplier_name, items, filename=None):
    """Create, print, and save a restock invoice."""
    if filename is None:
        filename = _unique_filename("restock_invoice")

    subtotal = sum(item["unit_price"] * item["quantity"] for item in items)
    vat = subtotal * VAT_RATE
    net_amount = subtotal + vat
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("=" * 104 + "\n")
    lines.append("                    MEDSTORE PVT. LTD. - RESTOCK INVOICE\n")
    lines.append("=" * 104 + "\n")
    lines.append(f"Supplier/Vendor: {supplier_name}\n")
    lines.append(f"Date/Time     : {timestamp}\n")
    lines.append("-" * 104 + "\n")
    lines.append(f"{'Medicine':25} {'Brand':18} {'Unit':8} {'Qty':6} {'Rate':10} {'Rate/Tab':10} {'Tabs/Strip':11} {'Amount':12}\n")
    lines.append("-" * 116 + "\n")

    for item in items:
        amount = item["unit_price"] * item["quantity"]
        
        lines.append(
            f"{item['name'][:25]:25} {item['brand'][:18]:18} {item['unit_type']:<8} {item['quantity']:<6} {item['unit_price']:<10.2f} {item['unit_price']:<10.2f} {item['strip_size']:<11} {amount:<12.2f}\n"
        )

    lines.append("-" * 104 + "\n")
    lines.append(f"{'Subtotal:':<75} {subtotal:<18.2f}\n")
    lines.append(f"{'VAT (13%):':<75} {vat:<18.2f}\n")
    lines.append(f"{'Net amount:':<75} {net_amount:<18.2f}\n")
    lines.append("=" * 104 + "\n")
    lines.append("Stock has been updated in Inventory.txt.\n")
    lines.append("=" * 84 + "\n")

    print("\n" + "".join(lines))
    return _save_invoice(filename, lines)