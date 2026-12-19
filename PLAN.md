# Plan: slot check-ins and an automatic backup driver for Packers & Movers

## Who uses it at Porter
- **Packers & Movers category and ops team:** owns slot completion, refunds and ratings. Uses the team view to
  pick the check-in rule and see how many moves it saves and how many backup trips it costs.
- **The customer:** a household that has packed and booked a one-hour slot. Uses the booking status card.

## The one question
If the assigned driver has to confirm the booking at T-12h and T-2h, and a backup search starts the moment a
check-in is missed, how many more moves start within 30 minutes of the booked slot, and what does it cost
in backup trips?

## Data model (synthetic, fixed seed, `generate_dataset.py`)
- `drivers.csv`: driver_id, city, vehicle, past_jobs, past_on_time_rate (share of past slots reached on time).
- `bookings.csv`: booking_id, city, move_date, slot_hour, driver_id, pickup_km (driver to pickup),
  checkin_12h, checkin_2h (did the driver confirm), driver_showed (reached within 30 min of the slot start),
  driver_delay_min (when he showed), backup_mins (minutes from starting a backup search to a backup at the
  door), today_start_delay_min (what happens today: the customer waits, chases support, then a backup is found;
  empty if the move was cancelled).
- 4 cities named in RESEARCH.md (Mumbai, Delhi-NCR, Bengaluru, Hyderabad), 8 weeks. All rates are my
  assumptions and are written at the top of the generator.

## Analysis
- **SQL (`sql/queries.sql`)**: today's slot outcomes by city; the check-in signal (no-show rate by
  check-in pattern); the policy comparison (today, T-2h check-in only, T-12h + T-2h) with on-time share,
  stranded households and backup trips; the rule-based risk bands; backup search time by slot hour.
- **Python (`analysis.py`)**: the same policy rule in pandas (`simulate()`), checked against the SQL by a test;
  writes `app/sim.json` (one compact row per booking) so the prototype recomputes in the browser.
- **Risk score (AI variant, rules first):** points for low past on-time rate, long distance to pickup and an
  early-morning slot. Check that it separates no-show rates before anyone trains a model.

## The prototype screen (`app/index.html`)
- Customer view: the booking status card in a Porter-style phone, stepped through the moving day (night
  before, T-2h, backup found, slot time). "Today's app" versus "With check-ins". States: driver confirmed,
  driver has not confirmed (backup search on), backup assigned with a revised time.
- Team view: city, policy and second check-in time controls; on-time share, stranded households per 1,000
  moves, backup trips, booking value protected for a pilot city; risk bands; "Check the numbers" links.

## Three test scenarios that differ from the main data (`tests/test_analysis.py`)
1. Every driver confirms and turns up: the policy changes nothing and sends no backup.
2. Silent no-show: the driver confirms both times and then does not come: the policy cannot help.
3. False alarm: the driver misses the T-12h check-in but turns up on time: the move is on time either way
   and one unneeded backup trip is counted.

## Headline number
For a pilot city running 1,000 moves a month: on-time starts today versus with T-12h + T-2h check-ins, the
households a month not stranded, and that times ₹2,900 (1 BHK starting price, RESEARCH.md) as booking value
protected. Filled in from `analysis.py` output.
