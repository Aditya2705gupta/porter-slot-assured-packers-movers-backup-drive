"""The check-in rule on three hand-made cases that differ from the main data, and SQL = Python on the full data."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))
from analysis import POLICIES, simulate, summary  # noqa: E402
from generate_dataset import generate  # noqa: E402
from helpers import load, run  # noqa: E402


def booking(ci12, ci2, showed, delay, backup, today):
    return {"checkin_12h": ci12, "checkin_2h": ci2, "driver_showed": showed, "driver_delay_min": delay,
            "backup_mins": backup, "today_start_delay_min": today}


def test_everyone_confirms_and_turns_up():
    b = pd.DataFrame([booking(1, 1, 1, 5, 90, 5), booking(1, 1, 1, 20, 200, 20)])
    for p in POLICIES:
        s = summary(simulate(b, p))
        assert s["on_time_pct"] == 100.0 and s["backups_per_1000"] == 0


def test_silent_no_show_is_not_helped():
    # Confirms both times, then does not come: nothing warns us, so the customer waits as today.
    b = pd.DataFrame([booking(1, 1, 0, None, 100, 145)])
    s = simulate(b, "T-12h + T-2h check-ins")
    assert s.start_delay_min.iloc[0] == 145 and s.lead_min.isna().all()


def test_false_alarm_costs_a_backup_not_the_customer():
    # Misses T-12h but turns up 10 minutes late: still on time, one unneeded backup trip counted.
    b = pd.DataFrame([booking(0, 1, 1, 10, 100, 10)])
    s = summary(simulate(b, "T-12h + T-2h check-ins"))
    assert s["on_time_pct"] == 100.0 and s["unneeded_backups_per_1000"] == 1000.0


def test_missed_checkin_no_show_is_rescued():
    b = pd.DataFrame([booking(1, 0, 0, None, 140, 185), booking(1, 0, 0, None, 200, None)])
    s = simulate(b, "T-2h check-in")
    assert list(s.start_delay_min) == [20, 80]   # backup searched from T-2h: 140-120 and 200-120 minutes


def test_sql_matches_python():
    generate()
    load()
    sql = run("policy_compare").set_index("policy")
    b = pd.read_csv(Path(__file__).parent.parent / "data" / "bookings.csv")
    for p in POLICIES:
        py = summary(simulate(b, p))
        for k, v in py.items():
            assert float(sql.loc[p, k]) == v, (p, k)
