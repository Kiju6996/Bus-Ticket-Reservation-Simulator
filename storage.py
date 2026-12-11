import csv
import os

ROUTES_FILE = os.path.join("data", "routes.csv")
BOOKINGS_FILE = os.path.join("data", "bookings.csv")

BOOKING_FIELDS = [
    "pnr", "route_id", "passenger_name", "age", "contact",
    "seat_row", "seat_col", "fare_paid", "refund_amount",
    "status", "source_type"
]


def ensure_storage():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(BOOKINGS_FILE):
        with open(BOOKINGS_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=BOOKING_FIELDS)
            writer.writeheader()


def load_routes():
    routes = {}
    try:
        with open(ROUTES_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["base_fare"] = float(row["base_fare"])
                row["rows"] = int(row["rows"])
                row["cols"] = int(row["cols"])
                routes[row["route_id"]] = row
    except FileNotFoundError:
        print(f"{ROUTES_FILE} not found. Please create it first.")
    except Exception as e:
        print(f"Failed to read routes: {e}")
    return routes


def load_bookings():
    ensure_storage()
    bookings = []
    try:
        with open(BOOKINGS_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["age"] = int(row["age"])
                row["seat_row"] = int(row["seat_row"])
                row["seat_col"] = int(row["seat_col"])
                row["fare_paid"] = float(row["fare_paid"])
                row["refund_amount"] = float(row["refund_amount"])
                bookings.append(row)
    except Exception as e:
        print(f"Failed to read bookings: {e}")
    return bookings


def save_bookings(bookings):
    
    ensure_storage()
    try:
        with open(BOOKINGS_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=BOOKING_FIELDS)
            writer.writeheader()
            writer.writerows(bookings)
    except Exception as e:
        print(f"Failed to save bookings: {e}")