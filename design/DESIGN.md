# Prototype design notes

Redesign of `app/index.html` (21 Dec 2026), following the UI/UX brief and the timetable design chosen on the
redBus prototype. The logic and numbers are unchanged; the shell, layout and the team view's table are new.

## References (shortlist)

- Porter app, our own teardown in `research/` (screens and reviews): booking status card, step list, blue primary button.
- The redBus redesign's references (Page Flows cancel flows: status first, one primary action, money as line
  items) carry over through the shared design system. No new Page Flows research was done for this project.
- IBM Carbon data-table guidelines: toolbar with search and filters above the table, sortable headers, one row height.
- shadcn/ui conventions: neutral tokens plus one accent, 1 px rules instead of shadows, small radius.
- Tableau practice: each chart answers one question; labels sit on the data.

Mobbin and Refero need an account, so they were not used. Nothing is copied; Porter's colours and logo appear
only inside the phone mock and on the primary button, with the "not affiliated" footer.

## Design system

Same system as the redBus prototype, where two directions were compared and the timetable was chosen (21 Dec 2026).

- **Direction:** a bus timetable. Ruled sections with a heavy top line instead of boxed cards, small uppercase
  labels, warm paper and ink rather than grey.
- **Type:** IBM Plex Sans for text, IBM Plex Mono for times and counts (like a departure board). Sizes 11, 12,
  13, 14, 16 and 18 px. One weight for headings (600).
- **Spacing:** 4 px grid (4, 8, 12, 16, 24, 40).
- **Radius:** 2 px for controls. The phone keeps the app's own 12 px cards and pill buttons.
- **Colour, page shell:** paper `#f5f2ec` and ink `#1c1b19` in light; near-black `#0f0f0e` in dark (default).
  One accent, Porter's blue (`#1a56f0`), for the primary action and the active sort. Status colours: green for
  positive, amber for warning, red for negative.
- **Colour, phone:** always light, like the real app, whatever the page theme. The phone CSS is Porter's own.
- **Flowchart:** two routes drawn as stops on a line. Failing stops are red, the new step is a filled ink stop,
  the outcome a filled green stop.
- **Layout:** customer view puts the phone first and the moving day beside it as a timetable (time in mono,
  the current step marked with the accent). Team view keeps the rule and its 5 numbers in a sticky sidebar; the
  bookings table of the busiest day is the main column.
- **Charts:** grey = today, green = what the rescue adds, track = not rebooked. Labels are on the bars.
- **Motion:** one gentle pulse on the next action, and none at all with reduced motion.

## States covered

- **Loading:** skeleton rows while `sim.json` loads.
- **Error:** if it fails, a message with a Retry button.
- **Empty:** search or filters with no match show a message and "Clear filters".
- **Success:** "Loading started at 12:10 PM". **Waiting:** "Backup driver assigned" needs one tap.
- **Dead end today:** the slot passes and the only way out is chat.

## Final check against the references

- **Booking card:** status first in one line, then the step list, like the Porter app.
- **Team view:** an ops table of one day's bookings with search, a risk filter, a "backup started" filter and
  sortable columns, not tiles. The two charts each answer one question: which rule, and which bookings to watch.
