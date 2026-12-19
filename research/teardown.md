# Porter customer app: Packers & Movers teardown

Walked on 19 Dec 2026 on an Android phone (package `com.theporter.android.customerapp`), logged in,
browse only. The walk followed one customer: a small intracity house shift (one medium fridge), from
Home through the quote and the pickup-slot picker, then to Help & Support. I stopped at "Confirm slot"
and never booked, paid, rated or sent anything. Seconds are estimates for a first-time customer
reading each screen, not timings.

The question for this case study: when the partner is late or doesn't show, what does the app promise and
how does the customer get help? Reviews quoted in RESEARCH.md describe exactly this: a driver asking
to move a 12 PM slot, then not arriving for 3 hours while chat support did not resolve it
([Google Play listing](https://play.google.com/store/apps/details?id=com.theporter.android.customerapp)).

## Walk

| Step | Screen file | Taps | Seconds | What slowed or confused a customer here |
|---|---|---|---|---|
| Open app, choose language | 01_open.png | 1 | 5 | Fine. English is preselected. |
| Log in | 02_login.png, 03_phone.png | 3 | 20 | One-tap login shares the customer's Truecaller profile by default. The plain phone and OTP route is the smaller secondary link. OTP was read automatically. |
| Home | 04_home.png, 05_home_clean.png | 1 | 5 | A notification prompt covers the bottom of Home on first open. Packers & Movers sits as a third tile below Trucks and 2 Wheeler. |
| Packers & Movers landing | 06_pm_landing.png | 1 | 8 | Clear choice of intracity, intercity and "Mini truck with 2 labor". The banner sells "13 lakh+ shifts done safely" and a 4.8 rating but says nothing about turning up on time. |
| Moving details | 07_intracity.png, 12_drop_search.png, 13_moving_details_filled.png | 4 | 25 | Pickup is filled from Home. Drop search is quick. Lift or no lift is a single tap per address. |
| FAQs: partner delayed | 08_pm_faqs.png, 09_pm_faqs_partners.png, 10_faq_partner_delayed.png | 3 | 40 | The only place the app talks about a late partner. It's in an FAQ sheet, below more than a dozen other questions. |
| FAQs: callback | 11_faq_callback.png | 2 | 20 | Explains that a callback is four levels deep in Account. One tap collapsed the open answer and moved the list, so the next tap missed. |
| Add items | 14_add_items.png, 15_item_search.png, 16_item_added.png | 4 | 25 | Room tabs plus search work well. The search field didn't take focus on the first tap, so typing went nowhere. |
| Schedule and price | 17_schedule.png, 18_schedule_scrolled.png | 1 | 20 | Each date shows ₹1,306 for this move. Nothing on the page says how reliable a date or slot is, or what happens if the crew is late. |
| Pickup slot picker | 19_slot_picker.png | 1 | 20 | The banner says slots "may vary with Government's NO ENTRY hours. Our partners will coordinate with you." The slot you pay for isn't a commitment. Stopped before "Confirm slot". |
| Orders | 20_orders.png, 21_order_detail.png, 22_order_detail_help.png | 3 | 20 | On a past order, the trip page offers rating, Pay Online, Mail Invoice and Book Again, but no help button. A rate-and-pay sheet pops up over it first. |
| Account → Help & Support | 23_account.png, 24_help_support.png | 2 | 15 | Five topics: account, pricing, wallet, services, safety. None says "problem with my booking" or "my partner is late". |
| Help: Porter services | 25_help_services.png | 1 | 20 | Opens a scripted chat with menu buttons. Getting to "Request a callback" takes more steps from here, and every button posts a message, so I stopped. |

That's 25 screens. Getting from opening the app to a priced slot took about 20 taps. Getting from Home
to the first support option took 3 taps, and none of the options was about a live booking.

## Friction points

1. **The slot is not a promise, and that only shows up at the last step.** (19_slot_picker.png,
   17_schedule.png) The customer picks a one-hour window and pays ₹40 more for a morning slot than for
   an afternoon one. The same sheet then says slots may vary and "partners will coordinate with you".
   That's the setup for the review where the driver phoned to move the 12 PM slot. A family that has
   taken leave and booked a society lift has nothing in the app that holds the crew to the time.
2. **The backup promise is vague and hidden.** (10_faq_partner_delayed.png, 09_pm_faqs_partners.png)
   "In the unlikely event of a delay, we'll immediately find another Partner." It gives no time limit,
   no trigger, no compensation, and nothing on the booking itself. It's an FAQ answer, below more than
   a dozen other questions, behind a small "FAQs" link.
3. **No help on the booking itself.** (22_order_detail_help.png, 24_help_support.png) The trip page
   has no "Get help" button, and Help & Support has no topic for a late or missing partner. A customer
   whose movers haven't come has to guess which of five general topics fits.
4. **Callbacks are buried, and support is a scripted bot.** (11_faq_callback.png, 25_help_services.png)
   The app's own FAQ says to go to Account → Help & Support → Learn about Porter services → Request a
   callback. That's four levels, and the callback sits under a "learn about services" topic. The bot
   opens with menu questions about what services exist. This fits the "contacted chat support 3 times"
   review.
5. **Small input misses add up.** (11_faq_callback.png, 15_item_search.png) The FAQ list jumps when an
   answer collapses, and item search doesn't focus on the first tap. Each one is minor, but they hit
   a customer who is already stressed.

## What the app does well

- Getting a quote is fast and clear. There are three labelled steps, the pickup comes from Home, items are
  found by room or search, and a fixed price appears per date before any commitment.
- The price is upfront, with cheaper afternoon slots labelled ("SAVE ₹40") and optional packing and
  add-ons priced separately with ₹0 as the default.
- The language choice (English or Hindi) is the first screen, and the Hindi option stays one tap away on login.

## Privacy

Every saved screen was checked. These stay only in `research/screens/` and are never committed, because
they show the account holder's name, phone number, email, saved or past addresses, other people's names
and numbers, a vehicle number or a driver's name: 02_login, 03_phone, 04_home, 05_home_clean, 07_intracity,
13_moving_details_filled, 20_orders, 21_order_detail, 22_order_detail_help, 23_account. 12_drop_search
shows only a public landmark search but the deck doesn't need it.

Copied to `report/screens/` for the deck, each one re-read: 06_pm_landing, 10_faq_partner_delayed,
11_faq_callback (the number shown is Porter's public support line), 15_item_search, 17_schedule,
19_slot_picker, 24_help_support, 25_help_services. They show no personal details, so nothing had to be
cropped. They're unedited copies. Image tools (Python/Pillow, sips) weren't available in this
unattended run, so screens that would have needed cropping (home with pickup address, trip page) were
left out of `report/screens/` rather than copied. To use friction point 3 in the deck, crop
22_order_detail_help.png to the fare block and bottom buttons (below the addresses) first.

Personal details removed: yes
