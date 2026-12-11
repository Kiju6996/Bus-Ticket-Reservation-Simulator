# Bus Ticket Reservation Simulator (BTRS)

**Course:** IT Workshop (PCC CS(AIML)393) — Academic Session 2026–2027  
**Language & Environment:** Python 3.14 (Command-Line Application)

## Overview
The Bus Ticket Reservation Simulator (BTRS) is a modular Python application that models intercity bus seat allocation, dynamic fare calculation, ticket cancellation with partial refunds, and automatic passenger demand simulation. Bus layouts are represented dynamically as 2D NumPy integer matrices (`0` = available, `1` = booked), and all route and transaction records persist in local CSV files.

## Project Structure
```text
Bus_Ticket_Reservation_Simulator/
├── main.py              # Entry point and interactive CLI menu loop
├── storage.py           # CSV file loading, saving, and initialization
├── booking.py           # 2D seat matrix, fare engine, booking, cancellation & lookup
├── simulator.py         # automatic demand and cancellation traffic simulator
├── analytics.py         # Route occupancy/revenue statistics and matplotlib charts
├── data/
│   ├── routes.csv       # Predefined bus routes, schedules, fares, and seat dimensions
│   └── bookings.csv     # Persistent ledger of manual and simulated reservations
├── outputs/             # Auto-generated PNG plots and terminal output evidence
├── requirements.txt     # External Python dependencies
└── README.md            # Setup and execution instructions
