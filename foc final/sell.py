"""
sell.py
Handles selling medicines to customers.
Supports: per tablet / per strip sales, multiple medicines per transaction,
          5% discount on 2+ strips of same medicine.
"""

import datetime
from inventory import display_inventory, find_medicine, save_inventory
from invoice import generate_sell_invoice

STRIP_DISCOUNT_RATE = 0.05   # 5% discount
MIN_STRIPS_FOR_DISCOUNT = 2  # discount applies when buying 2 or more strips


def calculate_item_cost(medicine, unit_type, quantity):
    """
    Calculates cost, discount, and subtotal for a single medicine line item.

    Returns dict with: rate, discount_amount, subtotal
    """
    discount_amount = 0.0

    if unit_type == "strip":
        rate = medicine['rate_strip']
        gross = rate * quantity
        if quantity >= MIN_STRIPS_FOR_DISCOUNT:
            discount_amount = gross * STRIP_DISCOUNT_RATE
        subtotal = gross - discount_amount
    else:  # tablet
        rate = medicine['rate_tablet']
        gross = rate * quantity
        subtotal = gross

    return {
        "rate": rate,
        "discount_amount": round(discount_amount, 2),
        "subtotal": round(subtotal, 2)
    }


def get_sale_items(medicines):
    """
    Interactively collects medicines the customer wants to buy.
    Supports multiple medicines in one transaction.
    Returns list of sale item dicts, or None if cancelled.
    """
    sale_items = []
    display_inventory(medicines)

    while True:
        print("\n  Enter medicine to sell (or 'done' to finish, 'cancel' to abort):")
        med_input = input("  Medicine name: ").strip()

        if med_input.lower() == 'cancel':
            return None
        if med_input.lower() == 'done':
            if not sale_items:
                print("  [ERROR] No items added yet.")
                continue
            break

        idx, medicine = find_medicine(medicines, med_input)
        if medicine is None:
            print(f"  [ERROR] Medicine '{med_input}' not found in inventory.")
            continue

        print(f"\n  Found: {medicine['name']} | Brand: {medicine['brand']}")
        print(f"  Stock: {medicine['quantity']} tablets "
              f"({medicine['quantity'] // medicine['tablets_per_strip']} strips)")
        print(f"  Rate: Rs.{medicine['rate_tablet']:.2f}/tablet | "
              f"Rs.{medicine['rate_strip']:.2f}/strip ({medicine['tablets_per_strip']} tabs/strip)")

        # Unit type
        while True:
            unit_type = input("  Sell by (tablet/strip): ").strip().lower()
            if unit_type in ("tablet", "strip"):
                break
            print("  [ERROR] Please enter 'tablet' or 'strip'.")

        # Quantity
        while True:
            try:
                quantity = int(input(f"  Quantity (in {unit_type}s): "))
                if quantity <= 0:
                    print("  [ERROR] Quantity must be greater than 0.")
                    continue
                break
            except ValueError:
                print("  [ERROR] Please enter a valid integer.")

        # Stock check
        tablets_needed = quantity if unit_type == "tablet" else quantity * medicine['tablets_per_strip']
        if tablets_needed > medicine['quantity']:
            available = medicine['quantity'] if unit_type == "tablet" else medicine['quantity'] // medicine['tablets_per_strip']
            print(f"  [ERROR] Insufficient stock. Available: {available} {unit_type}(s).")
            continue

        # Calculate cost
        cost_info = calculate_item_cost(medicine, unit_type, quantity)

        item = {
            "name": medicine['name'],
            "brand": medicine['brand'],
            "unit_type": unit_type,
            "quantity": quantity,
            "rate": cost_info['rate'],
            "discount_amount": cost_info['discount_amount'],
            "subtotal": cost_info['subtotal'],
            "tablets_needed": tablets_needed,
            "inventory_index": idx
        }
        sale_items.append(item)

        # Show item summary
        disc_note = f" (5% strip discount: -Rs.{cost_info['discount_amount']:.2f})" if cost_info['discount_amount'] > 0 else ""
        print(f"  Added: {medicine['name']} x{quantity} {unit_type}(s) = Rs.{cost_info['subtotal']:.2f}{disc_note}")

        add_more = input("\n  Add another medicine? (yes/no): ").strip().lower()
        if add_more != 'yes':
            break

    return sale_items


def sell_medicine(medicines):
    """
    Main sell flow: collect customer info, get items, update stock, generate invoice.
    """
    print("\n" + "=" * 50)
    print("         SELL MEDICINE TO CUSTOMER")
    print("=" * 50)

    customer_name = input("  Customer Name: ").strip()
    if not customer_name:
        print("  [ERROR] Customer name cannot be empty.")
        return medicines

    sale_items = get_sale_items(medicines)
    if sale_items is None:
        print("  [CANCELLED] Sale transaction cancelled.")
        return medicines

    # Summary
    grand_total = sum(item['subtotal'] for item in sale_items)
    total_discount = sum(item['discount_amount'] for item in sale_items)

    print("\n" + "-" * 50)
    print("  SALE SUMMARY")
    print("-" * 50)
    for item in sale_items:
        print(f"  {item['name']} x{item['quantity']} {item['unit_type']}(s) = Rs.{item['subtotal']:.2f}", end="")
        if item['discount_amount'] > 0:
            print(f" (discount: Rs.{item['discount_amount']:.2f})", end="")
        print()
    print(f"  Total Discount : Rs.{total_discount:.2f}")
    print(f"  Grand Total    : Rs.{grand_total:.2f}")
    print("-" * 50)

    confirm = input("  Confirm sale? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("  [CANCELLED] Sale not confirmed.")
        return medicines

    # Update inventory
    for item in sale_items:
        medicines[item['inventory_index']]['quantity'] -= item['tablets_needed']

    save_inventory(medicines)

    # Generate invoice
    date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    generate_sell_invoice(customer_name, sale_items, date_str)

    print(f"\n  [SUCCESS] Sale completed. Rs.{grand_total:.2f} total.")
    return medicines
