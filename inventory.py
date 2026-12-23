"""Shoe Inventory Management System.

Provides a command-line interface to read, view, capture, restock, search,
and calculate total stock values for shoes stored in `inventory.txt`.
"""

from pathlib import Path
from typing import Callable, Optional

INVENTORY_FILE = Path("inventory.txt")
CSV_HEADER = "Country,Code,Product,Cost,Quantity\n"
shoe_list: list["Shoe"] = []


class Shoe:
    """Represent a single shoe product in the inventory."""

    def __init__(
        self,
        country: str,
        code: str,
        product: str,
        cost: float,
        quantity: int,
    ) -> None:
        """Initialize a Shoe instance with product attributes."""
        self.country = country
        self.code = code
        self.product = product
        self.cost = cost
        self.quantity = quantity

    def get_cost(self) -> float:
        """Return the unit cost of the shoe."""
        return self.cost

    def get_quantity(self) -> int:
        """Return the available stock quantity of the shoe."""
        return self.quantity

    def __str__(self) -> str:
        """Return a formatted multi-line summary of the shoe."""
        return (
            "----Product Information----\n"
            f"Country:  {self.country}\n"
            f"Code:     {self.code}\n"
            f"Product:  {self.product}\n"
            f"Cost:     R{self.cost:.2f}\n"
            f"Quantity: {self.quantity}"
        )


def read_shoes_data() -> list[Shoe]:
    """Load shoe records from `inventory.txt` into `shoe_list`.

    Clears existing in-memory data first to avoid duplicates and skips
    blank or malformed lines while reporting their line numbers.

    Returns:
        The populated list of `Shoe` objects.
    """
    shoe_list.clear()
    try:
        with INVENTORY_FILE.open("r", encoding="utf-8") as file:
            next(file, None)  # Skip header row
            for line_num, raw_line in enumerate(file, start=2):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    country, code, product, cost, qty = line.split(",")
                    shoe_list.append(
                        Shoe(
                            country.strip(),
                            code.strip().upper(),
                            product.strip(),
                            float(cost),
                            int(qty),
                        )
                    )
                except ValueError:
                    print(f"Warning: Skipping malformed line {line_num}.")
    except FileNotFoundError:
        print(f"Error: '{INVENTORY_FILE}' was not found.")
    return shoe_list


def save_shoes_data() -> None:
    """Persist all in-memory `Shoe` objects to `inventory.txt`."""
    with INVENTORY_FILE.open("w", encoding="utf-8") as file:
        file.write(CSV_HEADER)
        for shoe in shoe_list:
            file.write(
                f"{shoe.country},{shoe.code},{shoe.product},"
                f"{shoe.cost:.2f},{shoe.quantity}\n"
            )


def prompt_text(prompt: str) -> Optional[str]:
    """Prompt for a non-empty, comma-free string, or None if cancelled."""
    while True:
        value = input(prompt).strip()
        if value.lower() == "cancel":
            return None
        if not value:
            print("Invalid input: field cannot be empty.")
        elif "," in value:
            print("Invalid input: commas are not allowed.")
        else:
            return value


def prompt_sku(existing_shoes: list[Shoe]) -> Optional[str]:
    """Prompt for 5 digits, prepend 'SKU', and enforce uniqueness."""
    existing_codes = {shoe.code.upper() for shoe in existing_shoes}
    while True:
        digits = input("Enter 5-digit product code (or 'cancel'): ").strip()
        if digits.lower() == "cancel":
            return None
        if not (digits.isdigit() and len(digits) == 5):
            print("Invalid code: enter exactly 5 digits (e.g., 12345).")
            continue

        sku = f"SKU{digits}"
        if sku in existing_codes:
            print(f"Duplicate code: {sku} already exists in inventory.")
            continue
        return sku


def prompt_float(prompt: str) -> Optional[float]:
    """Prompt until a valid non-negative float is entered, or None."""
    while True:
        raw = input(prompt).strip()
        if raw.lower() == "cancel":
            return None
        try:
            value = float(raw)
            if value < 0:
                print("Invalid input: cost cannot be negative.")
                continue
            return value
        except ValueError:
            print("Invalid input: enter a valid number (e.g., 1299.99).")


def prompt_int(prompt: str, min_value: int = 0) -> Optional[int]:
    """Prompt until an integer >= `min_value` is entered, or None."""
    while True:
        raw = input(prompt).strip()
        if raw.lower() == "cancel":
            return None
        try:
            value = int(raw)
            if value < min_value:
                print(f"Invalid input: enter a whole number >= {min_value}.")
                continue
            return value
        except ValueError:
            print("Invalid input: enter a whole number.")


def capture_shoes() -> None:
    """Capture a new validated `Shoe` object and save it to disk."""
    print("\n--- Capture Shoe Data (type 'cancel' at any prompt to abort) ---")

    country = prompt_text("Enter the country: ")
    if country is None:
        print("Capture cancelled.")
        return

    code = prompt_sku(shoe_list)
    if code is None:
        print("Capture cancelled.")
        return

    product = prompt_text("Enter the product name: ")
    if product is None:
        print("Capture cancelled.")
        return

    cost = prompt_float("Enter the cost of product (R): ")
    if cost is None:
        print("Capture cancelled.")
        return

    quantity = prompt_int("Enter the quantity of product: ", min_value=0)
    if quantity is None:
        print("Capture cancelled.")
        return

    new_shoe = Shoe(country, code, product, cost, quantity)
    shoe_list.append(new_shoe)
    save_shoes_data()
    print(f"Successfully added '{product}' ({code}) to inventory.")


def view_all() -> None:
    """Display all shoes currently stored in `shoe_list`."""
    if not shoe_list:
        print("No shoes are currently in the inventory.")
        return

    for shoe in shoe_list:
        print(f"{shoe}\n")


def re_stock() -> None:
    """Identify the lowest-quantity shoe and optionally restock it."""
    if not shoe_list:
        print("No shoes are available to restock.")
        return

    lowest_shoe = min(shoe_list, key=lambda shoe: shoe.quantity)
    print(
        f"Lowest stock: {lowest_shoe.product} ({lowest_shoe.code}) "
        f"- Quantity: {lowest_shoe.quantity}"
    )

    choice = input("Restock this product? (Yes/No): ").strip().upper()
    if choice == "NO":
        print(f"No stock added for {lowest_shoe.product}.")
        return
    if choice != "YES":
        print("Invalid input: please enter 'Yes' or 'No'.")
        return

    added_qty = prompt_int(
        "Enter quantity to add (or 'cancel'): ", min_value=1
    )
    if added_qty is None:
        print("Restock cancelled.")
        return

    lowest_shoe.quantity += added_qty
    save_shoes_data()
    print(
        f"Restocked {added_qty} units of {lowest_shoe.product}. "
        f"New total: {lowest_shoe.quantity}."
    )


def search_shoe() -> Optional[Shoe]:
    """Search for a shoe by code and return the `Shoe` object or `None`."""
    if not shoe_list:
        print("Inventory is empty.")
        return None

    query = input("Enter shoe code (e.g., SKU12345 or 12345): ").strip()
    query = query.upper()
    if query.isdigit() and len(query) == 5:
        query = f"SKU{query}"

    for shoe in shoe_list:
        if shoe.code.upper() == query:
            return shoe

    print(f"No shoe found with code: {query}")
    return None


def value_per_item() -> None:
    """Calculate and display total stock value for every shoe."""
    if not shoe_list:
        print("No shoes are currently in the inventory.")
        return

    for index, shoe in enumerate(shoe_list, start=1):
        value = shoe.cost * shoe.quantity
        print(
            f"{index}) {shoe.product} ({shoe.code}): "
            f"{shoe.quantity} @ R{shoe.cost:.2f} = R{value:.2f}"
        )


def highest_qty() -> None:
    """Display the shoe(s) with the highest quantity as on sale."""
    if not shoe_list:
        print("No shoes are available.")
        return

    max_qty = max(shoe.quantity for shoe in shoe_list)
    top_shoes = [shoe for shoe in shoe_list if shoe.quantity == max_qty]
    for shoe in top_shoes:
        print(
            f"Product for sale: {shoe.product} ({shoe.code}) "
            f"- Quantity: {shoe.quantity}"
        )


def reload_data() -> None:
    """Reload data from `inventory.txt` and report the item count."""
    read_shoes_data()
    print(f"Loaded {len(shoe_list)} item(s) from '{INVENTORY_FILE}'.")


def main() -> None:
    """Load initial inventory and run the interactive CLI menu loop."""
    read_shoes_data()

    actions: dict[str, Callable[[], None]] = {
        "1": reload_data,
        "2": view_all,
        "3": capture_shoes,
        "4": re_stock,
        "5": lambda: (
            print(shoe) if (shoe := search_shoe()) is not None else None
        ),
        "6": value_per_item,
        "7": highest_qty,
    }

    menu = (
        "\nWould you like to:\n"
        "1. Read shoe data from inventory file\n"
        "2. View all existing shoe data\n"
        "3. Capture shoe data\n"
        "4. Restock shoe with low quantity\n"
        "5. Search for shoe in the inventory file\n"
        "6. Calculate the value for each item in inventory\n"
        "7. Check which shoe has the highest quantity for sale\n"
        "8. Quit application\n"
        "Enter selection: "
    )

    while True:  # <-- Must be indented 4 spaces inside main()
        choice = input(menu).strip()
        if choice == "8":
            print("Exiting the application.")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid selection. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
