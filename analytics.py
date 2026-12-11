import os
import numpy as np
import matplotlib.pyplot as plt


def generate_analytics_and_plots(routes, bookings, sim_summary=None):
    if not routes:
        print("No routes available for analysis.")
        return

    os.makedirs("outputs", exist_ok=True)

    route_ids = list(routes.keys())
    route_labels = [f"{rid}\n({routes[rid]['destination']})" for rid in route_ids]
    revenues = []
    occupancies = []
    confirmed_counts = []
    capacities = []

    all_confirmed_fares = [b["fare_paid"] for b in bookings if b["status"] == "CONFIRMED"]
    total_cancelled = sum(1 for b in bookings if b["status"] == "CANCELLED")
    total_refunded = sum(b["refund_amount"] for b in bookings if b["status"] == "CANCELLED")

    print("\n" + ":" * 78)
    print("ROUTE PERFORMANCE & STATISTICAL SUMMARY")
    print(":" * 78)
    print(f"{'Route':<8} | {'Destination':<12} | {'Booked':<11} | {'Occupancy %':<12} | {'Net Revenue in Rs':<18}")
    print("-" * 78)

    for rid in route_ids:
        r = routes[rid]
        cap = r["rows"] * r["cols"]
        r_bookings = [b for b in bookings if b["route_id"] == rid]

        conf = sum(1 for b in r_bookings if b["status"] == "CONFIRMED")
        net_rev = sum(
            b["fare_paid"] if b["status"] == "CONFIRMED" else (b["fare_paid"] - b["refund_amount"])
            for b in r_bookings
        )
        occ_pct = (conf / cap) * 100 if cap > 0 else 0.0

        revenues.append(round(net_rev, 2))
        occupancies.append(round(occ_pct, 2))
        confirmed_counts.append(conf)
        capacities.append(cap)

        print(f"{rid:<8} | {r['destination']:<12} | {f'{conf}/{cap}':<11} | {occ_pct:<11.1f}% | {net_rev:<18.2f}")

    print("-" * 78)
    total_net_rev = sum(revenues)
    mean_fare = float(np.mean(all_confirmed_fares)) if all_confirmed_fares else 0.0
    std_fare = float(np.std(all_confirmed_fares)) if all_confirmed_fares else 0.0
    avg_occ = float(np.mean(occupancies)) if occupancies else 0.0

    print(f"Total Net Revenue      : INR {total_net_rev:.2f}")
    print(f"Mean Confirmed Fare    : INR {mean_fare:.2f} (Std Dev: INR {std_fare:.2f})")
    print(f"Average Bus Occupancy  : {avg_occ:.2f}%")
    print(f"Cancelled Tickets      : {total_cancelled} (Total Refunded: INR {total_refunded:.2f})")
    print(":" * 78)

    plt.figure(figsize=(8, 5))
    bars = plt.bar(route_labels, revenues, color="#2b6cb0", edgecolor="black")
    plt.title("Net Revenue by Bus Route (INR)", fontsize=13, fontweight="bold")
    plt.xlabel("Route ID & Destination")
    plt.ylabel("Net Revenue (INR)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    for bar, val in zip(bars, revenues):
        plt.text(bar.get_x() + bar.get_width() / 2, val + max(revenues, default=10) * 0.02,
                 f"₹{val:.0f}", ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    chart1_path = os.path.join("outputs", "route_revenue.png")
    plt.savefig(chart1_path, dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    bars2 = plt.bar(route_labels, occupancies, color="#2f855a", edgecolor="black")
    plt.axhline(y=100, color="red", linestyle="--", linewidth=1, label="Max Capacity (100%)")
    plt.title("Seat Occupancy Rate (Load Factor %) by Route", fontsize=13, fontweight="bold")
    plt.xlabel("Route ID & Destination")
    plt.ylabel("Occupancy (%)")
    plt.ylim(0, 115)
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    for bar, val in zip(bars2, occupancies):
        plt.text(bar.get_x() + bar.get_width() / 2, val + 2, f"{val:.1f}%", ha="center", fontsize=9)
    plt.tight_layout()
    chart2_path = os.path.join("outputs", "route_occupancy.png")
    plt.savefig(chart2_path, dpi=150)
    plt.close()

    print(f"\n[Saved] {chart1_path}")
    print(f"[Saved] {chart2_path}")

    if sim_summary and sim_summary.get("revenue_timeline"):
        timeline = sim_summary["revenue_timeline"]
        plt.figure(figsize=(8, 5))
        plt.plot(range(1, len(timeline) + 1), timeline, color="#dd6b20", linewidth=2)
        plt.title("Cumulative Net Revenue Over Simulated Requests", fontsize=13, fontweight="bold")
        plt.xlabel("Simulation Step")
        plt.ylabel("Cumulative Net Revenue (INR)")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        chart3_path = os.path.join("outputs", "simulation_revenue_trend.png")
        plt.savefig(chart3_path, dpi=150)
        plt.close()
        print(f"[Saved] {chart3_path}")