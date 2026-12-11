import random
import numpy as np
from storage import save_bookings
from booking import build_seat_matrix, calculate_fare, generate_pnr, REFUND_RATE

FIRST_NAMES = ["Aarav", "Riya", "Soumya", "Ananya", "Rohan", "Sneha", "Vikram", "Priya", "Arjun", "Meera"]
LAST_NAMES = ["Das", "Sen", "Roy", "Bose", "Ghosh", "Dutta", "Mitra", "Paul", "Chatterjee", "Banerjee"]


def run_demand_simulation(routes, bookings, num_requests=150, cancel_prob=0.15):

    if not routes:
        print("No routes loaded.")
        return None

    route_ids = list(routes.keys())
    weights = [2.0 if rid in ("R101", "R102") else 1.0 for rid in route_ids]

    matrices = {
        rid: build_seat_matrix(rid, r["rows"], r["cols"], bookings)
        for rid, r in routes.items()
    }

    sim_booked = 0
    sim_cancelled = 0
    rejected_requests = 0
    revenue_timeline = []

    running_net_revenue = sum(
        b["fare_paid"] if b["status"] == "CONFIRMED" else (b["fare_paid"] - b["refund_amount"])
        for b in bookings
    )

    for _ in range(num_requests):

        confirmed_pool = [b for b in bookings if b["status"] == "CONFIRMED"]
        if confirmed_pool and random.random() < cancel_prob:
            target = random.choice(confirmed_pool)
            refund = round(target["fare_paid"] * REFUND_RATE, 2)
            target["status"] = "CANCELLED"
            target["refund_amount"] = refund

            rid = target["route_id"]
            matrices[rid][target["seat_row"], target["seat_col"]] = 0

            running_net_revenue -= refund
            sim_cancelled += 1
        else:
            rid = random.choices(route_ids, weights=weights, k=1)[0]
            route = routes[rid]
            mat = matrices[rid]

            open_seats = np.argwhere(mat == 0)
            if len(open_seats) == 0:
                rejected_requests += 1
            else:
                r_idx, c_idx = open_seats[random.randrange(len(open_seats))]
                r_idx, c_idx = int(r_idx), int(c_idx)

                fare, _ = calculate_fare(route, c_idx)
                pnr = generate_pnr(bookings, prefix="SIM")
                passenger = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

                new_rec = {
                    "pnr": pnr,
                    "route_id": rid,
                    "passenger_name": passenger,
                    "age": random.randint(18, 68),
                    "contact": f"98{random.randint(10000000, 99999999)}",
                    "seat_row": r_idx,
                    "seat_col": c_idx,
                    "fare_paid": fare,
                    "refund_amount": 0.0,
                    "status": "CONFIRMED",
                    "source_type": "SIMULATED"
                }

                bookings.append(new_rec)
                mat[r_idx, c_idx] = 1
                running_net_revenue += fare
                sim_booked += 1

        revenue_timeline.append(round(running_net_revenue, 2))

    save_bookings(bookings)

    summary = {
        "num_requests": num_requests,
        "cancel_prob": cancel_prob,
        "sim_booked": sim_booked,
        "sim_cancelled": sim_cancelled,
        "rejected_requests": rejected_requests,
        "revenue_timeline": revenue_timeline
    }

    print("\n" + ":" * 46)
    print("SIMULATION COMPLETE")
    print(":" * 46)
    print(f"Total Simulated Events : {num_requests}")
    print(f"New Bookings Created   : {sim_booked}")
    print(f"Tickets Cancelled      : {sim_cancelled}")
    print(f"Rejected (Bus Full)    : {rejected_requests}")
    print(f"Net Revenue      : INR {running_net_revenue:.2f}")
    print(":" * 46)

    return summary