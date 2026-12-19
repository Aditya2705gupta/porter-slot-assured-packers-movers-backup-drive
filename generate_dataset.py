"""Synthetic Packers & Movers bookings with driver check-ins. Fixed seed, so it reproduces exactly.

Public facts it is shaped to (RESEARCH.md): Porter lists Mumbai, Delhi-NCR, Bengaluru and Hyderabad among its
22 app cities; it aggregates owner-drivers of Tata Ace, Pickup 8ft and Tata 407 trucks; slots are one-hour
windows from 6 AM (research/teardown.md, slot picker). Everything else below is my assumption, not Porter data.
"""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
DATA = Path(__file__).parent / "data"

CITIES = ["Mumbai", "Delhi-NCR", "Bengaluru", "Hyderabad"]
VEHICLES = ["Tata Ace", "Pickup 8ft", "Tata 407"]
START, WEEKS = date(2026, 10, 5), 8

# Assumptions (all of them):
DRIVERS_PER_CITY = 150
BOOKINGS = 12_000
P_CHECKIN_12H = {True: 0.88, False: 0.40}   # driver who will turn up / will not
P_CHECKIN_2H = {True: 0.96, False: 0.20}
CUSTOMER_WAIT_MIN = 45                       # today: the customer waits and chases support before a backup search
GIVE_UP_MIN = 240                            # today: a move not started 4 hours after the slot is cancelled


def _no_show_prob(on_time_rate: float, km: float, hour: int, weekend: bool) -> float:
    # About 7% overall: worse for drivers with a poor record, far from pickup, early slots and weekends.
    z = -3.1 + 9 * (0.9 - on_time_rate) + 0.05 * (km - 8) + (0.5 if hour <= 8 else 0) + (0.3 if weekend else 0)
    return 1 / (1 + math.exp(-z))


def generate(rows: int = BOOKINGS) -> Path:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)

    drivers = []
    for c, city in enumerate(CITIES):
        for i in range(DRIVERS_PER_CITY):
            drivers.append({
                "driver_id": c * 1000 + i + 1,
                "city": city,
                "vehicle": rng.choices(VEHICLES, weights=[5, 3, 2])[0],
                "past_jobs": rng.randint(10, 400),
                "past_on_time_rate": round(min(0.995, max(0.55, rng.betavariate(18, 2))), 3),
            })
    with (DATA / "drivers.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(drivers[0]))
        w.writeheader()
        w.writerows(drivers)

    by_city = {city: [d for d in drivers if d["city"] == city] for city in CITIES}
    days = [START + timedelta(days=d) for d in range(WEEKS * 7)]
    day_weight = [2.2 if d.weekday() >= 5 else 1.0 for d in days]   # moves cluster on weekends
    hours = list(range(6, 19))
    hour_weight = [3, 5, 7, 8, 8, 7, 5, 5, 5, 4, 3, 2, 1]             # 6 AM .. 6 PM slot starts

    out = DATA / "bookings.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["booking_id", "city", "move_date", "slot_hour", "driver_id", "pickup_km", "checkin_12h",
                    "checkin_2h", "driver_showed", "driver_delay_min", "backup_mins", "today_start_delay_min"])
        for b in range(1, rows + 1):
            city = rng.choices(CITIES, weights=[30, 30, 25, 15])[0]
            day = rng.choices(days, weights=day_weight)[0]
            hour = rng.choices(hours, weights=hour_weight)[0]
            weekend = day.weekday() >= 5
            d = rng.choice(by_city[city])
            km = round(min(30.0, rng.lognormvariate(2.0, 0.55)), 1)
            showed = rng.random() >= _no_show_prob(d["past_on_time_rate"], km, hour, weekend)
            ci12 = rng.random() < P_CHECKIN_12H[showed]
            ci2 = rng.random() < P_CHECKIN_2H[showed]
            # Minutes late when he does come (traffic, loading the last job): mostly within the 30-minute grace.
            delay = round(rng.expovariate(1 / 9)) if showed else ""
            # Minutes from starting a backup search to a backup crew at the door; slower in early and weekend slots.
            backup = round(rng.lognormvariate(4.45 + (0.25 if hour <= 9 else 0) + (0.2 if weekend else 0), 0.45))
            if showed:
                today = delay
            else:
                today = CUSTOMER_WAIT_MIN + backup
                today = "" if today > GIVE_UP_MIN else today   # empty = cancelled, never started
            w.writerow([b, city, day.isoformat(), hour, d["driver_id"], km, int(ci12), int(ci2), int(showed),
                        delay, backup, today])
    return out


if __name__ == "__main__":
    print(f"wrote {generate()}")
