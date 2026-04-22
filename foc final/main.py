"""
main.py
MedStore Pvt. Ltd. - Medicine Wholesale Management System
Entry point. Runs a continuous menu loop until admin exits.
"""

from inventory import load_inventory, display_inventory
from sell import sell_medicine
from purchase import purchase_menu


def print_banner():
    print("\n" + "#" * 50)
    print("#" + " " * 48 + "#")
    print("#" + "  MedStore Pvt. Ltd.".center(48) + "#")
    print("#" + "  Medicine Wholesale Management System".center(48) + "#")
    print("#" + " " * 48 + "#")
    print("#" * 50)


def print_menu():
    print("\n" + "=" * 50)
    print("  MAIN MENU")
    print("=" * 50)
    print("  1. View Inventory")
    print("  2. Sell Medicine (Customer)")
    print("  3. Purchase / Restock Medicine (Supplier)")
    print("  4. Exit")
    print("=" * 50)


def main():
    print_banner()
    medicines = load_inventory()

    if not medicines:
        print("\n  [WARNING] Inventory is empty. Please add medicines via Purchase menu.")

    while True:
        print_menu()
        choice = input("  Enter your choice (1-4): ").strip()

        if choice == '1':
            display_inventory(medicines)

        elif choice == '2':
            medicines = sell_medicine(medicines)

        elif choice == '3':
            medicines = purchase_menu(medicines)

        elif choice == '4':
            print("\n  Exiting MedStore system. Goodbye!")
            print("  All data has been saved.\n")
            break

        else:
            print("  [ERROR] Invalid choice. Please enter a number between 1 and 4.")


if __name__ == "__main__":
    main()
