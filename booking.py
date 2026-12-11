import random
import string
import numpy as np
from storage import save_bookings


BUS_MULTIPLIERS = {
    "Non-AC": 1.0,
    "AC": 1.3,
    "Sleeper": 1.5
}
WINDOW_SURCHARGE = 50.0   
GST_RATE = 0.05           
REFUND_RATE = 0.80        


def generate_pnr(existing_bookings, prefix="PNR"):
    
    existing_pnrs = {b["pnr"] for b in existing_bookings}
    while True:
        digits = "".join(random.choices(string.digits, k=4))
        pnr = f"{prefix}-{digits}"
        if pnr not in existing_pnrs:
            return pnr


def build_seat_matrix(route_id, rows, cols, bookings):
    
    matrix = np.zeros((rows, cols), dtype=int)
    for b in bookings:
        if b["route_id"] == route_id and b["status"] == "CONFIRMED":
            r, c = b["seat_row"], b["seat_col"]
            if 0 <= r < rows and 0 <= c < cols:
                matrix[r, c] = 1
    return matrix


def display_seat_map(route, matrix):
    
    rows, cols = matrix.shape
    aisle_after = cols // 2
    booked_count = int(np.sum(matrix))
    available_count = matrix.size - booked_count

    print(f"\n=== Seat Map: {route['route_id']} ({route['source']} -> {route['destination']}) ===")
    print(f"Bus Type: {route['bus_type']} | Departure: {route['departure_time']}")
    print(f"Available: {available_count}/{matrix.size} | [O] = Open, [X] = Booked\n")

    header = "Row | "
    for c in range(cols):
        if c == aisle_after:
            header += "   "
        header += f" C{c+1} "
    print(header)
    print("-" * len(header))

    for r in range(rows):
        row_str = f"R{r+1:02d} | "
        for c in range(cols):
            if c == aisle_after:
                row_str += "   "
            symbol = "[X]" if matrix[r, c] == 1 else "[O]"
            row_str += f"{symbol} "
        print(row_str)


def calculate_fare(route, seat_col_0idx):
    
    multiplier = BUS_MULTIPLIERS.get(route["bus_type"], 1.0)
    is_window = (seat_col_0idx == 0 or seat_col_0idx == route["cols"] - 1)
    surcharge = WINDOW_SURCHARGE if is_window else 0.0

    subtotal = (route["base_fare"] * multiplier) + surcharge
    total = round(subtotal * (1 + GST_RATE), 2)
    return total, is_window


def validate_seat(matrix, user_row, user_col):
    
    rows, cols = matrix.shape
    r, c = user_row - 1, user_col - 1

    if not (0 <= r < rows and 0 <= c < cols):
        return False, f"Out of bounds! Valid rows: 1-{rows}, Valid columns: 1-{cols}."
    if matrix[r, c] == 1:
        return False, f"Seat R{user_row}-C{user_col} is already occupied."
    return True, "OK"


def ticketbook(routes, bookings):
    
    route_id = input("\nEnter Route ID (e.g., R101 - Kolkata -> Digha, R102 - Kolkata -> Siliguri, R103 - Kolkata ->Asansol, R104 - Kolkata ->Bakkhali, R105 - Kolkata ->Bolpur): ").strip().upper()
    if route_id not in routes:
        print(f"Route '{route_id}' does not exist.")
        return

    route = routes[route_id]
    matrix = build_seat_matrix(route_id, route["rows"], route["cols"], bookings)

    if np.sum(matrix) == matrix.size:
        print("Sorry, this bus is completely full!")
        return

    display_seat_map(route, matrix)

    try:
        user_row = int(input(f"\nSelect Row (1-{route['rows']}): ").strip())
        user_col = int(input(f"Select Column (1-{route['cols']}): ").strip())
    except ValueError:
        print("Row and Column must be valid integers.")
        return

    valid, msg = validate_seat(matrix, user_row, user_col)
    if not valid:
        print(f"{msg}")
        return

    name = input("Passenger Name: ").strip()
    if not name:
        print("Passenger name cannot be empty.")
        return

    try:
        age = int(input("Passenger Age: ").strip())
        if not (1 <= age <= 120):
            print("Enter a valid age between 1 and 120.")
            return
    except ValueError:
        print("Age must be a number.")
        return

    contact = input("10-Digit Contact Number: ").strip()
    if not (contact.isdigit() and len(contact) == 10):
        print("Contact number must be exactly 10 digits.")
        return

    r_idx, c_idx = user_row - 1, user_col - 1
    fare, is_window = calculate_fare(route, c_idx)
    pnr = generate_pnr(bookings, prefix="PNR")

    new_record = {
        "pnr": pnr,
        "route_id": route_id,
        "passenger_name": name,
        "age": age,
        "contact": contact,
        "seat_row": r_idx,
        "seat_col": c_idx,
        "fare_paid": fare,
        "refund_amount": 0.0,
        "status": "CONFIRMED",
        "source_type": "MANUAL"
    }

    bookings.append(new_record)
    save_bookings(bookings)

    seat_type = "Window" if is_window else "Aisle/Inner"
    print("\n" + ":" * 42)
    print("TICKET CONFIRMED, HAPPY JOURNEY")
    print(":" * 42)
    print(f"PNR Number   : {pnr}")
    print(f"Passenger    : {name} (Age: {age})")
    print(f"Route        : {route_id} ({route['source']} -> {route['destination']})")
    print(f"Departure    : {route['departure_time']} | Type: {route['bus_type']}")
    print(f"Seat         : Row {user_row}, Col {user_col} ({seat_type})")
    print(f"Total Fare   : INR {fare:.2f} (incl. 5% GST)")
    print(":" * 42)


def cancel_ticket(routes, bookings):
    
    pnr = input("\nEnter PNR to cancel (e.g., PNR-1234): ").strip().upper()
    for b in bookings:
        if b["pnr"] == pnr:
            if b["status"] == "CANCELLED":
                print(f"[Notice] Ticket {pnr} is already cancelled.")
                return

            refund = round(b["fare_paid"] * REFUND_RATE, 2)
            fee = round(b["fare_paid"] - refund, 2)
            b["status"] = "CANCELLED"
            b["refund_amount"] = refund
            save_bookings(bookings)

            print("\nCANCELLATION DONE")
            print(f"PNR              : {pnr}")
            print(f"Passenger        : {b['passenger_name']}")
            print(f"Original Fare    : INR {b['fare_paid']:.2f}")
            print(f"Cancellation Fee : INR {fee:.2f} (20%)")
            print(f"Refund Amount    : INR {refund:.2f}")
            return

    print(f"No booking found with the given PNR '{pnr}'.")


def view_ticket_or_manifest(routes, bookings):
    
    choice = input("\nSearch by (1) PNR or (2) Route Manifest? Enter 1/2: ").strip()

    if choice == "1":
        pnr = input("Enter PNR: ").strip().upper()
        for b in bookings:
            if b["pnr"] == pnr:
                r_info = routes.get(b["route_id"], {})
                print(f"\nPNR: {b['pnr']} | Status: {b['status']} | Source: {b['source_type']}")
                print(f"Passenger: {b['passenger_name']} (Age {b['age']}, Ph: {b['contact']})")
                print(f"Route: {b['route_id']} ({r_info.get('source', '?')} -> {r_info.get('destination', '?')})")
                print(f"Seat: R{b['seat_row']+1}-C{b['seat_col']+1} | Fare: INR {b['fare_paid']:.2f} | Refund: INR {b['refund_amount']:.2f}")
                return
        print(f"PNR '{pnr}' not found.")

    elif choice == "2":
        route_id = input("Enter Route ID: ").strip().upper()
        if route_id not in routes:
            print(f"Route '{route_id}' not found.")
            return
        route_bookings = [b for b in bookings if b["route_id"] == route_id and b["status"] == "CONFIRMED"]
        print(f"\n--- Passenger Manifest for {route_id} ({len(route_bookings)} Confirmed) ---")
        if not route_bookings:
            print("No confirmed bookings on this route")
            return
        print(f"{'PNR':<10} | {'Seat':<7} | {'Passenger Name':<20} | {'Age':<4} | {'Fare (INR)':<10}")
        print("-" * 62)
        for b in sorted(route_bookings, key=lambda x: (x["seat_row"], x["seat_col"])):
            seat_label = f"R{b['seat_row']+1}-C{b['seat_col']+1}"
            print(f"{b['pnr']:<10} | {seat_label:<7} | {b['passenger_name']:<20} | {b['age']:<4} | {b['fare_paid']:<10.2f}")
    else:
        print("Invalid option, pls try another!")