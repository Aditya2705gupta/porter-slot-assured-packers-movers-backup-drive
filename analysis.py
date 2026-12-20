"""Replays the synthetic bookings under each check-in rule (same logic as policy_compare in sql/queries.sql)
and writes app/sim.json, one compact row per booking, so the prototype recomputes in the browser."""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
POLICIES = ["Today", "T-2h check-in", "T-12h + T-2h check-ins"]
ON_TIME_MIN = 30          # loading starts within 30 minutes of the booked slot
DAY = "2026-11-29"        # the busiest day in the sample, a Sunday: the team view lists its bookings
PRICE_1BHK = 2900         # 1 BHK move from ~₹2,900 (porter.in, Greater Noida page, via RESEARCH.md)


def simulate(b: pd.DataFrame, policy: str, lead2_min: int = 120) -> pd.DataFrame:
    """Adds lead_min (when the backup search starts, minutes before the slot; NaN = never) and start_delay_min
    (NaN = cancelled). The move starts with whoever reaches the door first: the first driver or the backup."""
    lead = pd.Series(np.nan, index=b.index)
    if policy != "Today":
        lead[b.checkin_2h == 0] = lead2_min
    if policy == "T-12h + T-2h check-ins":
        lead[b.checkin_12h == 0] = 720
    first = b.driver_delay_min.where(b.driver_showed == 1)
    backup = (b.backup_mins - lead).clip(lower=0)
    delay = pd.concat([first, backup], axis=1).min(axis=1)          # min() skips NaN, like Postgres LEAST
    return b.assign(lead_min=lead, start_delay_min=delay.where(lead.notna(), b.today_start_delay_min))


def summary(s: pd.DataFrame) -> dict:
    on_time = float((s.start_delay_min <= ON_TIME_MIN).mean())   # NaN (cancelled) counts as not on time
    flagged = s.lead_min.notna().astype(float)
    return {
        "moves": len(s),
        "on_time_pct": round(100 * on_time, 1),
        "stranded_per_1000": round(1000 * (1 - on_time), 1),
        "backups_per_1000": round(1000 * flagged.mean(), 1),
        "unneeded_backups_per_1000": round(1000 * float((flagged * (s.driver_showed == 1)).mean()), 1),
    }


def risk_points(b: pd.DataFrame, drivers: pd.DataFrame) -> pd.Series:
    rate = b.driver_id.map(drivers.set_index("driver_id").past_on_time_rate)
    return (np.select([rate < 0.85, rate < 0.9], [2, 1], 0) + (b.pickup_km > 15) + (b.slot_hour <= 8)).astype(int)


def main() -> None:
    b = pd.read_csv(ROOT / "data" / "bookings.csv")
    drivers = pd.read_csv(ROOT / "data" / "drivers.csv")
    results = {p: summary(simulate(b, p)) for p in POLICIES}
    for p, r in results.items():
        print(f"{p:24} {r}")
    today, best = results["Today"], results["T-12h + T-2h check-ins"]
    saved = (today["stranded_per_1000"] - best["stranded_per_1000"])
    print(f"per 1,000 moves: {saved:.1f} households not stranded, ₹{saved * PRICE_1BHK:,.0f} of booking value at ₹{PRICE_1BHK}")

    # Middle option: backup at a missed T-12h only for high-risk bookings (risk points >= 2), T-2h for all.
    high = risk_points(b, drivers) >= 2
    mix = simulate(b, "T-2h check-in")
    early = simulate(b, "T-12h + T-2h check-ins")
    mix = mix.where(~(high & (b.checkin_12h == 0)), early, axis=0)
    print(f"{'T-2h + T-12h for high risk':24} {summary(mix)}")
    for band, lo, hi in [("Low", 0, 0), ("Medium", 1, 1), ("High", 2, 9)]:
        pts = risk_points(b, drivers)
        sel = b[(pts >= lo) & (pts <= hi)]
        print(f"risk {band}: {len(sel)} moves, no-show {100 * (1 - sel.driver_showed.mean()):.1f}%")

    # A/B size: bookings per arm to detect a 3-point rise in on-time starts (two-sided 5%, power 80%).
    p1 = today["on_time_pct"] / 100
    p2 = p1 + 0.03
    n = (1.96 + 0.8416) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
    print(f"A/B: {math.ceil(n)} bookings per arm to detect {100 * p1:.1f}% -> {100 * p2:.1f}%")

    cities = sorted(b.city.unique())
    rows = np.column_stack([
        b.city.map(cities.index), b.driver_showed, b.driver_delay_min.fillna(-1), b.checkin_12h, b.checkin_2h,
        b.backup_mins, b.today_start_delay_min.fillna(-1), risk_points(b, drivers),
    ]).astype(int).tolist()
    (ROOT / "app" / "sim.json").write_text(json.dumps({
        "cities": cities, "weeks": 8, "price": PRICE_1BHK,
        "fields": ["city", "showed", "driver_delay", "ci12", "ci2", "backup_mins", "today_delay", "risk_points"],
        "rows": rows,
        # the team view's table: one busy day of bookings, with ids; "i" points at the booking's row above
        "day": DAY,
        "day_fields": ["i", "booking_id", "slot_hour", "driver_id", "vehicle", "past_on_time_rate", "pickup_km"],
        "day_rows": [[int(i), int(r.booking_id), int(r.slot_hour), int(r.driver_id), r.vehicle, float(r.past_on_time_rate),
                      float(r.pickup_km)] for i, r in b.join(drivers.set_index("driver_id")[["vehicle", "past_on_time_rate"]],
                                                            on="driver_id")[b.move_date == DAY].iterrows()],
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
