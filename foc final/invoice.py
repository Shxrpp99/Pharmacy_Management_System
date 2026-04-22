"""
invoice.py
Generates sell invoices and purchase notes as .txt files with unique filenames.
"""

import os
import datetime

SELL_INVOICE_DIR = "sell_invoices"
PURCHASE_INVOICE_DIR = "purchase_invoices"


def ensure_dirs():
    """Creates invoice directories if they don't exist."""
    os.makedirs(SELL_INVOICE_DIR, exist_ok=True)
    os.makedirs(PURCHASE_INVOICE_DIR, exist_ok=True)


def unique_filename(prefix, directory):
    """
    Generates a unique filename using timestamp.
    Example: sell_20240422_153045.txt
    """
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(directory, f"{prefix}_{timestamp}.txt")


def generate_sell_invoice(customer_name, items, date):
    """
    Generates a customer sale invoice as a .txt file.

    items: list of dicts with keys:
        name, brand, unit_type ('tablet'/'strip'), quantity,
        rate, discount_amount, subtotal
    """
    ensure_dirs()
    filepath = unique_filename("sell", SELL_INVOICE_DIR)

    total_discount = sum(item['discount_amount'] for item in items)
    grand_total = sum(item['subtotal'] for item in items)

    with open(filepath, "w") as f:
        f.write("=" * 60 + "\n")
        f.write(f"{'MedStore Pvt. Ltd.':^60}\n")
        f.write(f"{'VAT Invoice / Sale Receipt':^60}\n")
        f.write("=" * 60 + "\n")
        f.write(f"  Customer Name : {customer_name}\n")
        f.write(f"  Date          : {date}\n")
        f.write(f"  Invoice File  : {os.path.basename(filepath)}\n")
        f.write("-" * 60 + "\n")
        f.write(f"  {'Medicine':<22} {'Brand':<15} {'Unit':<8} {'Qty':<6} {'Rate':>8} {'Disc':>8} {'Total':>8}\n")
        f.write("-" * 60 + "\n")

        for item in items:
            f.write(
                f"  {item['name']:<22} {item['brand']:<15} {item['unit_type']:<8} "
                f"{item['quantity']:<6} {item['rate']:>8.2f} {item['discount_amount']:>8.2f} {item['subtotal']:>8.2f}\n"
            )

        f.write("-" * 60 + "\n")
        f.write(f"  {'Total Discount':>50} : Rs. {total_discount:.2f}\n")
        f.write(f"  {'Grand Total':>50} : Rs. {grand_total:.2f}\n")
        f.write("=" * 60 + "\n")
        f.write(f"  Thank you for your purchase!\n")
        f.write("=" * 60 + "\n")

    print(f"\n  [INVOICE SAVED] {filepath}")
    return filepath


def generate_purchase_invoice(vendor_name, items, date):
    """
    Generates a supplier restock note as a .txt file.

    items: list of dicts with keys:
        name, brand, unit_type ('tablet'/'strip'), quantity, rate, subtotal
    """
    ensure_dirs()
    filepath = unique_filename("purchase", PURCHASE_INVOICE_DIR)

    grand_total = sum(item['subtotal'] for item in items)

    with open(filepath, "w") as f:
        f.write("=" * 60 + "\n")
        f.write(f"{'MedStore Pvt. Ltd.':^60}\n")
        f.write(f"{'Purchase / Restock Note':^60}\n")
        f.write("=" * 60 + "\n")
        f.write(f"  Vendor/Supplier : {vendor_name}\n")
        f.write(f"  Date            : {date}\n")
        f.write(f"  Note File       : {os.path.basename(filepath)}\n")
        f.write("-" * 60 + "\n")
        f.write(f"  {'Medicine':<22} {'Brand':<15} {'Unit':<8} {'Qty':<6} {'Rate':>8} {'Total':>8}\n")
        f.write("-" * 60 + "\n")

        for item in items:
            f.write(
                f"  {item['name']:<22} {item['brand']:<15} {item['unit_type']:<8} "
                f"{item['quantity']:<6} {item['rate']:>8.2f} {item['subtotal']:>8.2f}\n"
            )

        f.write("-" * 60 + "\n")
        f.write(f"  {'Grand Total':>50} : Rs. {grand_total:.2f}\n")
        f.write("=" * 60 + "\n")
        f.write(f"  Stock updated successfully.\n")
        f.write("=" * 60 + "\n")

    print(f"\n  [NOTE SAVED] {filepath}")
    return filepath
