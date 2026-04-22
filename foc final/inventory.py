"""
inventory.py
Handles reading, writing, displaying, and searching the medicines inventory.
"""

INVENTORY_FILE = "medicines.txt"


def load_inventory():
    """
    Reads medicines.txt and returns a list of medicine dictionaries.
    Format per line: name, brand, quantity(tablets), rate_tablet, rate_strip, tablets_per_strip
    """
    medicines = []
    try:
        with open(INVENTORY_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 6:
                    print(f"  [WARNING] Skipping malformed line: {line}")
                    continue
                try:
                    medicine = {
                        "name": parts[0],
                        "brand": parts[1],
                        "quantity": int(parts[2]),       # in tablets
                        "rate_tablet": float(parts[3]),
                        "rate_strip": float(parts[4]),
                        "tablets_per_strip": int(parts[5])
                    }
                    medicines.append(medicine)
                except ValueError:
                    print(f"  [WARNING] Skipping line with invalid numbers: {line}")
    except FileNotFoundError:
        print(f"  [ERROR] Inventory file '{INVENTORY_FILE}' not found. Starting with empty inventory.")
    return medicines


def save_inventory(medicines):
    """
    Writes the current medicines list back to medicines.txt.
    """
    with open(INVENTORY_FILE, "w") as f:
        for m in medicines:
            line = f"{m['name']},{m['brand']},{m['quantity']},{m['rate_tablet']},{m['rate_strip']},{m['tablets_per_strip']}\n"
            f.write(line)


def display_inventory(medicines):
    """
    Prints the inventory in a formatted table.
    """
    if not medicines:
        print("\n  No medicines in inventory.")
        return

    print("\n" + "=" * 90)
    print(f"  {'MedStore Pvt. Ltd. - Medicine Inventory':^86}")
    print("=" * 90)
    print(f"  {'#':<4} {'Medicine Name':<25} {'Brand':<20} {'Stock(Tabs)':<12} {'Rate/Tab':<10} {'Rate/Strip':<12} {'Tabs/Strip'}")
    print("-" * 90)
    for i, m in enumerate(medicines, 1):
        strips_available = m['quantity'] // m['tablets_per_strip']
        print(f"  {i:<4} {m['name']:<25} {m['brand']:<20} {m['quantity']:<12} "
              f"Rs.{m['rate_tablet']:<8.2f} Rs.{m['rate_strip']:<10.2f} {m['tablets_per_strip']} "
              f"  ({strips_available} strips)")
    print("=" * 90)


def find_medicine(medicines, search):
    """
    Searches for a medicine by name (case-insensitive partial match).
    Returns (index, medicine_dict) or (None, None).
    """
    search = search.strip().lower()
    for i, m in enumerate(medicines):
        if search in m['name'].lower():
            return i, m
    return None, None


def add_new_medicine(medicines):
    """
    Prompts admin to enter a new medicine and adds it to inventory.
    Returns updated medicines list.
    """
    print("\n--- Add New Medicine to Inventory ---")
    name = input("  Medicine Name: ").strip()
    if not name:
        print("  [ERROR] Medicine name cannot be empty.")
        return medicines

    # Check duplicate
    idx, existing = find_medicine(medicines, name)
    if existing and existing['name'].lower() == name.lower():
        print(f"  [ERROR] '{name}' already exists in inventory. Use Restock to update quantity.")
        return medicines

    brand = input("  Brand Name: ").strip()
    if not brand:
        print("  [ERROR] Brand name cannot be empty.")
        return medicines

    try:
        quantity = int(input("  Initial Stock (in tablets): "))
        if quantity < 0:
            raise ValueError
    except ValueError:
        print("  [ERROR] Quantity must be a positive integer.")
        return medicines

    try:
        rate_tablet = float(input("  Rate per Tablet (Rs.): "))
        if rate_tablet <= 0:
            raise ValueError
    except ValueError:
        print("  [ERROR] Rate per tablet must be a positive number.")
        return medicines

    try:
        tablets_per_strip = int(input("  Tablets per Strip: "))
        if tablets_per_strip <= 0:
            raise ValueError
    except ValueError:
        print("  [ERROR] Tablets per strip must be a positive integer.")
        return medicines

    try:
        rate_strip = float(input(f"  Rate per Strip (Rs.) [suggested: {rate_tablet * tablets_per_strip:.2f}]: "))
        if rate_strip <= 0:
            raise ValueError
    except ValueError:
        print("  [ERROR] Rate per strip must be a positive number.")
        return medicines

    new_medicine = {
        "name": name,
        "brand": brand,
        "quantity": quantity,
        "rate_tablet": rate_tablet,
        "rate_strip": rate_strip,
        "tablets_per_strip": tablets_per_strip
    }
    medicines.append(new_medicine)
    save_inventory(medicines)
    print(f"\n  [SUCCESS] '{name}' by {brand} added to inventory.")
    return medicines
