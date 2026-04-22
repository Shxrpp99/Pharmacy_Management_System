"""
purchase.py
Handles restocking medicines from suppliers and adding new medicines.
Supports multiple medicines in one purchase transaction.
"""

import datetime
from inventory import display_inventory, find_medicine, save_inventory, add_new_medicine
from invoice import generate_purchase_invoice


def get_purchase_items(medicines):
    """
    Interactively collects medicines to restock from supplier.
    Returns list of purchase item dicts, or None if cancelled.
    """
    purchase_items = []
    display_inventory(medicines)

    while True:
        print("\n  Enter medicine to restock (or 'done' to finish, 'cancel' to abort):")
        med_input = input("  Medicine name: ").strip()

        if med_input.lower() == 'cancel':
            return None
        if med_input.lower() == 'done':
            if not purchase_items:
                print("  [ERROR] No items added yet.")
                continue
            break

        idx, medicine = find_medicine(medicines, med_input)
        if medicine is None:
            print(f"  [ERROR] Medicine '{med_input}' not found in inventory.")
            print("  Tip: Use 'Add New Medicine' option to add a new medicine first.")
            continue

        print(f"\n  Found: {medicine['name']} | Brand: {medicine['brand']}")
        print(f"  Current Stock: {medicine['quantity']} tablets "
              f"({medicine['quantity'] // medicine['tablets_per_strip']} strips)")
        print(f"  Rate: Rs.{medicine['rate_tablet']:.2f}/tablet | "
              f"Rs.{medicine['rate_strip']:.2f}/strip")

        # Unit type
        while True:
            unit_type = input("  Purchase by (tablet/strip): ").strip().lower()
            if unit_type in ("tablet", "strip"):
                break
            print("  [ERROR] Please enter 'tablet' or 'strip'.")

        # Quantity
        while True:
            try:
                quantity = int(input(f"  Quantity to restock (in {unit_type}s): "))
                if quantity <= 0:
                    print("  [ERROR] Quantity must be greater than 0.")
                    continue
                break
            except ValueError:
                print("  [ERROR] Please enter a valid integer.")

        # Rate (supplier might offer different rate)
        if unit_type == "strip":
            default_rate = medicine['rate_strip']
        else:
            default_rate = medicine['rate_tablet']

        while True:
            try:
                rate_input = input(f"  Purchase rate per {unit_type} (Rs.) [default: {default_rate:.2f}]: ").strip()
                if rate_input == "":
                    rate = default_rate
                else:
                    rate = float(rate_input)
                if rate <= 0:
                    print("  [ERROR] Rate must be a positive number.")
                    continue
                break
            except ValueError:
                print("  [ERROR] Please enter a valid number.")

        tablets_added = quantity if unit_type == "tablet" else quantity * medicine['tablets_per_strip']
        subtotal = rate * quantity

        item = {
            "name": medicine['name'],
            "brand": medicine['brand'],
            "unit_type": unit_type,
            "quantity": quantity,
            "rate": rate,
            "subtotal": round(subtotal, 2),
            "tablets_added": tablets_added,
            "inventory_index": idx
        }
        purchase_items.append(item)

        print(f"  Added: {medicine['name']} x{quantity} {unit_type}(s) = Rs.{subtotal:.2f}")

        add_more = input("\n  Add another medicine to this purchase? (yes/no): ").strip().lower()
        if add_more != 'yes':
            break

    return purchase_items


def restock_medicine(medicines):
    """
    Main restock flow: collect vendor info, get items, update stock, generate note.
    """
    print("\n" + "=" * 50)
    print("         RESTOCK MEDICINE FROM SUPPLIER")
    print("=" * 50)

    vendor_name = input("  Vendor/Supplier Name: ").strip()
    if not vendor_name:
        print("  [ERROR] Vendor name cannot be empty.")
        return medicines

    purchase_items = get_purchase_items(medicines)
    if purchase_items is None:
        print("  [CANCELLED] Purchase transaction cancelled.")
        return medicines

    # Summary
    grand_total = sum(item['subtotal'] for item in purchase_items)

    print("\n" + "-" * 50)
    print("  PURCHASE SUMMARY")
    print("-" * 50)
    for item in purchase_items:
        print(f"  {item['name']} x{item['quantity']} {item['unit_type']}(s) = Rs.{item['subtotal']:.2f}")
    print(f"  Grand Total : Rs.{grand_total:.2f}")
    print("-" * 50)

    confirm = input("  Confirm purchase? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("  [CANCELLED] Purchase not confirmed.")
        return medicines

    # Update inventory
    for item in purchase_items:
        medicines[item['inventory_index']]['quantity'] += item['tablets_added']

    save_inventory(medicines)

    # Generate note
    date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    generate_purchase_invoice(vendor_name, purchase_items, date_str)

    print(f"\n  [SUCCESS] Restock completed. Rs.{grand_total:.2f} total paid to supplier.")
    return medicines


def purchase_menu(medicines):
    """
    Sub-menu for purchase operations: restock existing or add new medicine.
    """
    print("\n" + "=" * 50)
    print("         PURCHASE / RESTOCK MENU")
    print("=" * 50)
    print("  1. Restock Existing Medicine")
    print("  2. Add New Medicine to Inventory")
    print("  3. Back to Main Menu")
    print("=" * 50)

    while True:
        choice = input("  Enter choice (1-3): ").strip()
        if choice == '1':
            medicines = restock_medicine(medicines)
            break
        elif choice == '2':
            medicines = add_new_medicine(medicines)
            break
        elif choice == '3':
            break
        else:
            print("  [ERROR] Please enter 1, 2, or 3.")

    return medicines
