from storage import load_routes, load_bookings, save_bookings
from booking import (
    ticketbook,
    cancel_ticket,
    view_ticket_or_manifest,
    build_seat_matrix,
    display_seat_map
)
from simulator import run_demand_simulation
from analytics import generate_analytics_and_plots


def disallroutes(routes, bookings):
    print("\n" + "=" * 82)
    print(f"{'ID':<6} | {'Source':<10} | {'Destination':<12} | {'Time':<9} | {'Type':<8} | {'Base Fare':<10} | {'Avail':<7}")
    print("-" * 82)
    for rid, r in routes.items():
        mat = build_seat_matrix(rid, r["rows"], r["cols"], bookings)
        avail = mat.size - int(mat.sum())
        print(
            f"{rid:<6} | {r['source']:<10} | {r['destination']:<12} | {r['departure_time']:<9} | "
            f"{r['bus_type']:<8} | INR {r['base_fare']:<6.0f} | {avail}/{mat.size}"
        )
    print("=" * 82)


def main():
    routes = load_routes()
    bookings = load_bookings()
    last_sim_summary = None

    while True:
        print("\n____________BTRS____________")
        print("1. Bus Routes & Schedules")
        print("2. Inspect Live 2D Seat Matrix")
        print("3. Book a Ticket")
        print("4. Cancel a Ticket (with Refund*)")
        print("5. Search PNR ")
        print("6. Run the Simulation")
        print("7. Revenue & Occupancy Analytics + Charts")
        print("8. Clear Simulated Bookings (Keep Manual Bookings)")
        print("0. Exit")

        choice = input("Select an option (0-8): ").strip()

        if choice == "1":
            disallroutes(routes, bookings)
        elif choice == "2":
            rid = input("Enter Route ID (e.g., R101): ").strip().upper()
            if rid in routes:
                mat = build_seat_matrix(rid, routes[rid]["rows"], routes[rid]["cols"], bookings)
                display_seat_map(routes[rid], mat)
            else:
                print(f"Route '{rid}' not found.")
        elif choice == "3":
            ticketbook(routes, bookings)
        elif choice == "4":
            cancel_ticket(routes, bookings)
        elif choice == "5":
            view_ticket_or_manifest(routes, bookings)
        elif choice == "6":
            try:
                n_req = int(input("Number of simulated requests (default 150): ").strip() or "150")
                c_prob = float(input("Cancellation probability 0.0-0.5 (default 0.15): ").strip() or "0.15")
                if n_req <= 0 or not (0.0 <= c_prob <= 1.0):
                    print("Requests must be >0 & probability between 0.0-1.0.")
                else:
                    last_sim_summary = run_demand_simulation(routes, bookings, n_req, c_prob)
            except ValueError:
                print("Error! Please enter valid numeric simulation number.")
        elif choice == "7":
            generate_analytics_and_plots(routes, bookings, last_sim_summary)
        elif choice == "8":
            bookings[:] = [b for b in bookings if b["source_type"] == "MANUAL"]
            save_bookings(bookings)
            last_sim_summary = None
            print("simulated records clared; manual bookings untouched.")
        elif choice == "0":
            print("Goodbye")
            break
        else:
            print("Error! Enter a number from 0 - 8.")


if __name__ == "__main__":
    main()