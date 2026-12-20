# Backup driver before the moving day breaks

An independent project on **Porter**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by Porter.

**Live prototype:** https://porter-slot-assured-packers-movers.vercel.app  ·  **Report:** [report/report.pdf](report/report.pdf)

> Synthetic data, generated to match public facts. Findings are illustrative, not the company's real numbers.

## Problem

Packers & Movers is a booked-slot service. When the assigned driver goes quiet on moving day, the customer
finds out only after the slot has passed, and the whole day breaks, not just one trip. Porter's app reviews
name driver no-shows in Packers & Movers and unresolved support complaints as pain themes
([Google Play listing](https://play.google.com/store/apps/details?id=com.theporter.android.customerapp)).
Porter says it has served 1.5 crore+ customers and has 30 lakh+ monthly customers
([Google Play listing](https://play.google.com/store/apps/details?id=com.theporter.android.customerapp),
[EQMint](https://eqmint.com/porter-turns-profitable-in-fy25/)), so even a small no-show rate strands many households.

In the app (my walk-through, [research/teardown.md](research/teardown.md)), the slot picker says slots "may
vary" and "our partners will coordinate with you". The only promise about a late partner is an FAQ answer:
"we'll immediately find another Partner", with no time limit and nothing on the booking itself.

## The customer

A household that has packed, maybe taken leave and booked the society lift, with a 12 PM slot.

1. Books a one-hour slot and pays upfront. The price is clear.
2. The night before and on the morning, the booking says only that a partner is assigned.
3. An hour before, the driver calls to "adjust" the slot, then stops answering.
4. The slot passes. Nothing in the app says what is happening.
5. The customer opens chat support, a scripted bot, and tries again and again.

> "booked your movers and packers service for 12 PM. On the day of moving, the driver called an hour before
> and asked us to adjust our slot... it has been 3 hours, and the driver is neither arriving nor answering
> calls. I contacted chat support 3 times, but the issue remains unresolved."
> ([Google Play review](https://play.google.com/store/apps/details?id=com.theporter.android.customerapp))

> "hate the customer service!!!! its been 5 days!! that i have raised the complaint and still not resolved"
> ([Google Play review](https://play.google.com/store/apps/details?id=com.theporter.android.customerapp))

It hurts at step 4: the customer is the first to learn the driver is not coming, and has nowhere to go but chat.

## Product thinking

- **Why this first:** it is the worst moment in the journey. One failure costs the whole booking (1 BHK moves
  start around ₹2,900, [porter.in](https://porter.in/packers-and-movers/greater-noida)) plus support time, in a
  category where trust drives repeat bookings and referrals.
- **Success metric:** share of moves where loading starts within 30 minutes of the booked slot.
- **Guardrail:** backup trips per 1,000 moves, and the share of them that were unneeded (the first driver came
  anyway). Backups use supply in peak slots, so this must stay within what ops can afford.
- **Smallest version worth shipping:** driver check-ins at T-12h and T-2h, a booking card that shows the
  check-in status in plain words, and a backup search plus customer message when the T-2h check-in is missed.
- **Trade-off:** a backup at every missed T-12h check-in saves the most moves, but 146.3 of its 212.8 backup
  trips per 1,000 moves are unneeded. A missed T-12h check-in alone is a weak signal (6.9% no-shows when the
  driver then confirms at T-2h). So: backup at T-2h for everyone, and at T-12h only for high-risk bookings.
- **What to test next:** whether a reminder call at a missed T-12h check-in turns more of those drivers into
  confirmed ones, and whether a stated credit for late starts changes ratings and repeat bookings.

## Business questions

- How often does the driver not turn up, and what happens to the customer today?
- Does a missed check-in warn us early enough to find a backup?
- Which check-in rule saves the most moves for the fewest extra backup trips?
- Can a simple rule pick out the risky bookings before any model is trained?

## Findings

All from 12,000 synthetic bookings over 8 weeks in Mumbai, Delhi-NCR, Bengaluru and Hyderabad.

1. **89.5% of moves start on time today.** Drivers did not turn up for 7.2% of bookings; those customers
   waited 150 minutes on average for a backup, and 0.8% of all moves were cancelled.
2. **A missed check-in is a strong warning.** Drivers who missed both check-ins failed to turn up 91.4% of the
   time, and they account for 51.8% of all no-shows. Drivers who confirmed both times failed 0.7% of the time.
   Those 66 "silent" no-shows (7.6%) are the ones check-ins cannot catch.
3. **Check-ins with a backup search lift on-time starts to 96.1%.** Stranded moves fall from 104.8 to 39.0
   per 1,000. A T-2h check-in alone gets 94.1% (59.3 stranded) with 93.8 backup trips per 1,000.
4. **The middle rule keeps most of the gain at 60% of the backup trips.** Backup at T-2h, plus T-12h only for
   high-risk bookings: 95.1% on time, 48.8 stranded, 128.2 backup trips (65.0 unneeded) per 1,000, against
   212.8 (146.3 unneeded) for backing up every missed T-12h check-in.
5. **A rules-first risk score separates no-shows.** No-show rate 3.5% in the low band, 6.0% medium, 13.2% high.
6. **Early slots are where backups are hard.** For 6 to 9 AM slots the median backup takes 117 to 124 minutes
   and 28 to 33% take too long to be on time from a T-2h start, against about 16% for later slots.

**Headline:** for a pilot city running 1,000 moves a month, 65.8 fewer households stranded a month, about
₹1.9 lakh (₹1,90,820) of booking value at the ₹2,900 1 BHK price, before refunds and support time.

## Recommendations

1. **Ship T-12h and T-2h driver check-ins with a backup search at a missed T-2h check-in.** Owner: Packers &
   Movers category and ops. Expected: on-time starts 89.5% to 94.1% in this sample. Test: A/B by booking,
   1,425 bookings per arm to detect a 3-point rise (5% significance, 80% power), at least 2 weeks to cover
   weekends. Ship if on-time starts rise 3 points and unneeded backups stay within the ops budget.
2. **Show the check-in status on the booking card.** Owner: product and design. Driver confirmed, driver has
   not confirmed (backup search on), backup assigned with a new time. Measured by chat contacts per booking on
   moving day.
3. **Add T-12h backups for high-risk bookings only.** Owner: ops with data science. Run the risk score in
   shadow mode first: log who would get an early backup, without sending one, and check the no-show rates.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `slot_outcomes_today` | On time, late, cancelled and no-show share by city, with an all-city row (ROLLUP) | 5 |
| `checkin_signal` | No-show rate and share of all no-shows by check-in pattern (window share) | 4 |
| `policy_compare` | Replays every booking under three rules: on time, stranded, backup trips | 3 |
| `risk_bands` | Rules-first risk score (driver record, distance, early slot) against no-show rate | 3 |
| `backup_time_by_slot` | Median and 90th percentile backup time by slot hour | 13 |

`analysis.py` runs the same rule in pandas (plus the risk-based middle rule and the A/B size), and a test checks
that it matches `policy_compare` exactly.

## Walkthrough

1. Open the prototype. The flowchart at the top shows today's day and the fixed one. "Guide me" walks through
   the steps below.
2. Customer view: tap **Move clock to...** step by step; the moving day on the right fills in like a timetable.
   With check-ins, the card goes from "Driver assigned" to "Driver confirmed for 12 PM", then "Your driver has not
   confirmed" at 10 AM, then "Backup driver assigned". Tap **Keep 12:10 PM arrival**, then move the clock to the
   slot: loading starts at 12:10 PM.
3. Switch to **Today's app** and step through again: the card says "Partner assigned" until the slot has passed,
   then the only option is chat.
4. Flip the switch to the **Porter team view**. In the sidebar, change the rule, the second check-in time (1, 2 or
   3 hours), the city and the pilot city's monthly moves. Every number recomputes from the 12,000 sample bookings.
5. "Bookings on Sun 29 Nov" lists all 373 bookings of the busiest day in the sample. Search by booking, driver or
   city, filter by risk or to bookings where the backup search started, and sort any column. Each row shows when
   the move started today and under the chosen rule, and whether the rule saved it.

The design notes (references, design system, states) are in [design/DESIGN.md](design/DESIGN.md).

## Tested with

`tests/test_analysis.py`, on hand-made bookings that differ from the main data:

1. **Every driver confirms and turns up:** every rule gives 100% on time and sends no backup. Passed.
2. **Silent no-show** (confirms both times, then does not come): the rule cannot help; the move starts 145
   minutes late, as today. Passed.
3. **False alarm** (misses T-12h, turns up 10 minutes late): still on time, and one unneeded backup trip is
   counted. Passed.
4. Extra: two no-shows that missed T-2h are rescued with 20 and 80 minutes of delay, and SQL equals pandas on
   all 12,000 bookings. Passed.

## How I used AI

Claude generated the data generator, the SQL, the pandas replay, the prototype and the first draft of this
README from my plan. I checked by hand that each SQL number matches the pandas replay (a test does this), and
read the review quotes against RESEARCH.md. One correction: the first SQL counted on-time starts with
`AVG((delay <= 30)::int)`, which skips cancelled moves (NULL) and showed 90.2% on time instead of 89.5%. The
SQL-versus-Python test caught it, and I fixed it with `COALESCE`.

## Decisions

- **Synthetic data.** Porter's slot and driver data is not public. All rates (no-show odds, check-in rates,
  backup times, the 45-minute customer wait, the 4-hour give-up) are assumptions written at the top of
  `generate_dataset.py`.
- **"On time" = loading starts within 30 minutes of the slot**, the success metric in the idea.
- **Backup value per move = ₹2,900**, the 1 BHK starting price, so the value is a floor, not an average.
- **The move starts with whoever arrives first** when a backup is sent; a false alarm costs a trip, not the
  customer's time.
- **The first logo file the runner saved was a hospital's ("AdventHealth Porter").** I deleted it; the
  replacement from porter.in is Porter's wordmark and is used only in the phone mock.
- **No credit amount on the card.** The size of a late-start credit is a business call I have no data for.
- **Four cities**, the ones RESEARCH.md names from the app listing, weighted by my guess of volume.

## Limitations

- Synthetic data: real numbers will differ. The no-show rate and check-in behaviour drive every result.
- Drivers here never answer a reminder call or reconfirm late; real ops would rescue some misses more cheaply.
- Backup availability is a single time per booking; a busy morning in one area would make backups scarcer
  together, which this does not model.
- The phone walk-through stopped before booking, so the live booking screens are mock-ups based on the slot
  picker, FAQs and the review, not real moving-day screens.
- The A/B size assumes bookings are independent; drivers serve many bookings, so a real test may need
  randomising by driver or by city-day.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py      # writes data/*.csv (fixed seed)
python helpers.py               # loads the CSVs into Postgres and runs every query in sql/queries.sql
python analysis.py              # replays the rules in pandas, writes app/sim.json for the prototype
python -m pytest -q
```
