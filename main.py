"""
SMART CANTEEN QUEUE MANAGEMENT
Course: Computational Thinking and Programming (2026CSAE100)

This program implements the seven options listed in the submitted project PDF:
1. Add Order
2. View Current Queue
3. Check Order Status
4. Serve Next Order
5. Cancel Order
6. Queue Summary
7. Exit

Data is stored in canteen_orders.csv in the same folder as this Python file.
No third-party packages are required.

EXPERIENTIAL ACTIVITIES 3–7 (course activity mapping):
Activity 3 – Problem Decomposition Workshop:
The program is divided into focused functions for loading, saving, adding, viewing,
checking, serving, cancelling, and summarising orders.

Activity 4 – Card Sorting and Efficiency Comparison:
The pending-order list preserves First-In-First-Out (FIFO) sequence. The program
filters pending records without rearranging them, so the earliest pending order
is served first. This implementation demonstrates ordered queue processing;
it does not implement or benchmark multiple sorting algorithms.

Activity 5 – Decision Tree Design:
Input validation and the menu/status conditions form decision branches that
determine whether an order is accepted, rejected, served, cancelled, or displayed.

Activity 6 – Object Modelling and Class Design:
Each order is represented as a structured dictionary containing attributes such
as order_id, name, item, quantity, status, time, served_time, and wait. Functions
operate on these order records. This version uses dictionaries, not custom classes.

Activity 7 – Data Interpretation and Data Storytelling:
The queue summary counts total, pending, completed, and cancelled orders and
classifies queue load as LOW, MODERATE, or HIGH. These values support a concise
interpretation of current canteen demand.
"""

import csv
import os
import tempfile
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "canteen_orders.csv")
# Estimated preparation time for one unit of each menu item (in minutes).
PREPARATION_TIMES = {
    "burger": 10,
    "pizza": 15,
    "samosa": 5,
    "pasta": 12,
    "french fries": 7,
    "momos": 10,
    "noodles": 10,
    "sushi": 15,
    "hot coffee": 4,
    "cold coffee": 6,
    "tea": 3,
    "green tea": 4,
    "matcha": 6,
}

CSV_FIELDS = [
    "order_id",
    "name",
    "item",
    "quantity",
    "status",
    "time",
    "served_time",
    "wait",
]

VALID_STATUSES = ("Pending", "Completed", "Cancelled")


def current_timestamp():
    """Return the current date and time in a readable format."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_orders():
    """Load orders from CSV. Return an empty list if the file does not exist."""
    orders = []

    if not os.path.exists(DATA_FILE):
        return orders

    try:
        with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                return orders

            required_fields = set(CSV_FIELDS)
            if not required_fields.issubset(set(reader.fieldnames)):
                print("Warning: CSV file has an unexpected format. Starting with an empty order list.")
                return orders

            for row in reader:
                try:
                    order = {
                        "order_id": int(row["order_id"]),
                        "name": row["name"].strip(),
                        "item": row["item"].strip(),
                        "quantity": int(row["quantity"]),
                        "status": row["status"].strip(),
                        "time": row["time"],
                        "served_time": row["served_time"],
                        "wait": int(row["wait"]),
                    }

                    if (
                        order["order_id"] > 0
                        and order["quantity"] > 0
                        and order["status"] in VALID_STATUSES
                    ):
                        orders.append(order)
                except (ValueError, TypeError, KeyError):
                    # Skip an invalid row without losing other valid records.
                    continue

    except (OSError, csv.Error) as error:
        print("Error reading saved orders:", error)
        return []

    return orders


def save_orders(orders):
    """Save all orders to CSV using a temporary file to reduce partial-write risk."""
    directory = os.path.dirname(DATA_FILE)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            dir=directory,
            delete=False,
            suffix=".tmp",
        ) as temp_file:
            temp_path = temp_file.name
            writer = csv.DictWriter(temp_file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(orders)

        os.replace(temp_path, DATA_FILE)
        return True

    except (OSError, csv.Error) as error:
        print("Error saving order data:", error)
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return False


def next_order_id(orders):
    """Generate the next unique order number."""
    if not orders:
        return 1
    return max(order["order_id"] for order in orders) + 1


# EXPERIENTIAL ACTIVITY 4 – Card Sorting and Efficiency Comparison
# Keep pending orders in their existing arrival sequence (FIFO). Filtering does
# not sort or reorder records; it preserves the queue order for fair serving.
def get_pending_orders(orders):
    """Return pending orders in their original first-in-first-out order."""
    return [order for order in orders if order["status"] == "Pending"]


def calculate_waiting_time(pending_orders, position):
    """Estimate wait by adding preparation times up to this FIFO queue position."""
    if position <= 0:
        return 0
    return sum(
        PREPARATION_TIMES[order["item"].lower()] * order["quantity"]
        for order in pending_orders[:position]
    )


# EXPERIENTIAL ACTIVITY 5 – Decision Tree Design
# The validation branches below decide whether the order can proceed:
# valid name -> valid menu item -> positive quantity -> save the order.
# EXPERIENTIAL ACTIVITY 6 – Object Modelling and Class Design
# A dictionary below represents one Order record and stores its attributes.
def add_order_record(orders, name, item, quantity):
    """
    Validate and add an order.
    Returns (order, error_message). On success, error_message is an empty string.
    """
    name = name.strip()
    item = item.strip()

    if not name:
        return None, "Student name cannot be empty."
    if not item:
        return None, "Food item cannot be empty."

    item_key = item.lower()
    if item_key not in PREPARATION_TIMES:
        return None, "Please select a food item from the available menu."
    item = item_key

    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        return None, "Quantity must be a positive whole number."

    pending = get_pending_orders(orders)
    order_id = next_order_id(orders)
    wait = calculate_waiting_time(pending + [{"item": item, "quantity": quantity}], len(pending) + 1)

    order = {
        "order_id": order_id,
        "name": name,
        "item": item,
        "quantity": quantity,
        "status": "Pending",
        "time": current_timestamp(),
        "served_time": "",
        "wait": wait,
    }

    orders.append(order)

    if not save_orders(orders):
        orders.pop()
        return None, "The order could not be saved. Please try again."

    return order, ""


def find_order(orders, order_id):
    """Find an order using its queue number."""
    for order in orders:
        if order["order_id"] == order_id:
            return order
    return None


def add_order(orders):
    """Collect and validate input, then add a new order."""
    print("\n--- ADD ORDER ---")
    name = input("Student name: ").strip()
    print("\n--- AVAILABLE MENU ---")
    for number, (food, minutes) in enumerate(PREPARATION_TIMES.items(), start=1):
        print(f"{number}. {food.title()} ({minutes} min per unit)")

    item_choice = input("Enter food item name or menu number: ").strip()
    if item_choice.isdigit():
        menu_items = list(PREPARATION_TIMES)
        choice_number = int(item_choice)
        if 1 <= choice_number <= len(menu_items):
            item = menu_items[choice_number - 1]
        else:
            print("Invalid menu number. Please choose an item from the menu.")
            return
    else:
        item = item_choice

    try:
        quantity = int(input("Quantity: "))
    except ValueError:
        print("Please enter a valid positive quantity.")
        return

    order, error = add_order_record(orders, name, item, quantity)

    if error:
        print(error)
        return

    print("Order placed successfully. Your queue number is", order["order_id"])
    print("Estimated waiting time: about", order["wait"], "minutes.")


def view_queue(orders):
    """Display all pending orders and calculate current wait from queue position."""
    print("\n--- CURRENT QUEUE ---")
    pending = get_pending_orders(orders)

    if not pending:
        print("The queue is currently empty.")
        return

    print(
        f"{'No.':<6}"
        f"{'Name':<18}"
        f"{'Item':<20}"
        f"{'Qty':<5}"
        f"Est. Wait"
    )
    print("-" * 65)

    for position, order in enumerate(pending, start=1):
        wait = calculate_waiting_time(pending, position)
        print(
            f"{order['order_id']:<6}"
            f"{order['name'][:17]:<18}"
            f"{order['item'][:19]:<20}"
            f"{order['quantity']:<5}"
            f"{wait} min"
        )

    print("\nWaiting time is estimated from each item's preparation time and quantity.")


def check_order_status(orders):
    """Find and display the current status of a requested order."""
    print("\n--- CHECK ORDER STATUS ---")

    try:
        order_id = int(input("Enter queue number: "))
        if order_id <= 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid positive queue number.")
        return

    order = find_order(orders, order_id)

    if order is None:
        print("Order not found.")
        return

    print("Order status:", order["status"])

    if order["status"] == "Pending":
        pending = get_pending_orders(orders)
        position = next(
            index
            for index, pending_order in enumerate(pending, start=1)
            if pending_order["order_id"] == order_id
        )
        wait = calculate_waiting_time(pending, position)
        print("Queue position:", position)
        print("Estimated waiting time: about", wait, "minutes.")

    elif order["status"] == "Completed":
        print("Completed at:", order["served_time"])

    elif order["status"] == "Cancelled":
        print("This order has been cancelled.")


def serve_next_order_record(orders):
    """Complete the first pending order and save the change."""
    pending = get_pending_orders(orders)

    if not pending:
        return None, "There are no pending orders."

    order = pending[0]
    old_status = order["status"]
    old_served_time = order["served_time"]

    order["status"] = "Completed"
    order["served_time"] = current_timestamp()

    if not save_orders(orders):
        order["status"] = old_status
        order["served_time"] = old_served_time
        return None, "The order update could not be saved."

    return order, ""


def serve_next_order(orders):
    """Serve the first order in the pending queue."""
    print("\n--- SERVE NEXT ORDER ---")
    order, error = serve_next_order_record(orders)

    if error:
        print(error)
        return

    print(
        f"Order {order['order_id']} for {order['name']} "
        f"({order['item']}, quantity {order['quantity']}) is completed."
    )


def cancel_order_record(orders, order_id):
    """Cancel an order only if it exists and is still pending."""
    order = find_order(orders, order_id)

    if order is None:
        return False, "Order not found."
    if order["status"] != "Pending":
        return False, "Only pending orders can be cancelled."

    old_status = order["status"]
    order["status"] = "Cancelled"

    if not save_orders(orders):
        order["status"] = old_status
        return False, "The cancellation could not be saved."

    return True, "Order " + str(order_id) + " has been cancelled."


def cancel_order(orders):
    """Collect an order number and cancel that pending order."""
    print("\n--- CANCEL ORDER ---")

    try:
        order_id = int(input("Enter queue number: "))
        if order_id <= 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid positive queue number.")
        return

    success, message = cancel_order_record(orders, order_id)
    print(message)


# EXPERIENTIAL ACTIVITY 7 – Data Interpretation and Data Storytelling
# Aggregate the order records into counts and interpret pending demand
# using LOW, MODERATE, and HIGH queue categories.
def get_queue_summary(orders):
    """Return counts and the queue-level category."""
    total = len(orders)
    pending = sum(1 for order in orders if order["status"] == "Pending")
    completed = sum(1 for order in orders if order["status"] == "Completed")
    cancelled = sum(1 for order in orders if order["status"] == "Cancelled")

    if pending >= 5:
        level = "HIGH"
    elif pending >= 3:
        level = "MODERATE"
    else:
        level = "LOW"

    return {
        "total": total,
        "pending": pending,
        "completed": completed,
        "cancelled": cancelled,
        "queue_level": level,
    }


def queue_summary(orders):
    """Display total, pending, completed and cancelled order counts."""
    summary = get_queue_summary(orders)

    print("\n--- QUEUE SUMMARY ---")
    print("Total orders    :", summary["total"])
    print("Pending orders  :", summary["pending"])
    print("Completed orders:", summary["completed"])
    print("Cancelled orders:", summary["cancelled"])
    print("Queue level     :", summary["queue_level"])


# EXPERIENTIAL ACTIVITY 3 – Problem Decomposition Workshop
# The main function coordinates smaller, independently defined modules.
def main():
    """Run the seven-option menu until the user chooses Exit."""
    orders = load_orders()

    while True:
        print("\n" + "=" * 55)
        print("        SMART CANTEEN QUEUE MANAGEMENT")
        print("=" * 55)
        print("1. Add Order")
        print("2. View Current Queue")
        print("3. Check Order Status")
        print("4. Serve Next Order")
        print("5. Cancel Order")
        print("6. Queue Summary")
        print("7. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_order(orders)
        elif choice == "2":
            view_queue(orders)
        elif choice == "3":
            check_order_status(orders)
        elif choice == "4":
            serve_next_order(orders)
        elif choice == "5":
            cancel_order(orders)
        elif choice == "6":
            queue_summary(orders)
        elif choice == "7":
            print("Thank you for using Smart Canteen Queue Management.")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 7.")


if __name__ == "__main__":
    main()
