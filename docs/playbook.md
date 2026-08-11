# Collection-notice playbook (NY parking / red-light tickets)

What to do when a debt collector sends a notice about old parking or camera tickets.
Written for New York village/town justice court tickets; adapt as needed.

## Step 0 — Verify the notice is real

Collection-notice scams are common. Before anything else:

- Look up the collection agency independently (BBB, state records) — don't trust the
  phone number or URL on the notice alone.
- Confirm the payment site is one the court actually uses (for NY village courts,
  `parkingticketassist.com` is a real authorized portal; payments run through GovPayNet).
- Call the **court** (number from the court's own website, not the notice) and ask
  whether the summons numbers exist and whether the agency collects for them.
- Real FDCPA-style notices state your 30-day right to dispute. A "notice" with no
  dispute language, gift-card payment options, or pressure to pay by phone today is
  a scam flag.

## Step 1 — The 30-day clock (dispute + validation demand)

You have **30 days from receiving the notice** to dispute in writing. A timely written
dispute obligates the collector to stop collecting until it mails you verification.

- Generate `collector_dispute_letter.md` with `generate_letters.py`.
- Mail it **certified, return receipt requested**. Keep the receipt and a copy.
- Do not call. Phone calls create no record and collectors are trained for them.
- The letter demands: itemized amounts + legal authority for each penalty, copies of
  the original tickets, any judgment, proof of required notice, and the original
  creditor's identity.

Caveat: courts are split on whether municipal fines are "debts" under the FDCPA
(15 U.S.C. § 1692g), since they don't arise from a consumer transaction. The letter
therefore also invokes the collector's *own notice language*, which promises the same
validation rights regardless.

## Step 2 — Go around the collector, to the court

The collector is just a middleman; the court owns the tickets. Send
`court_records_request.md` (or show up in person — often faster) to get:

- copies of each summons — check the date, time, location, and whether the
  vehicle/plate is actually yours;
- disposition status — whether default convictions/judgments were entered;
- the penalty math and its authority;
- the procedure to **vacate a default** and be heard (village courts commonly let you
  appear, vacate the default, and plead not guilty or negotiate).

## Step 3 — Decide with the records in hand

- **Wrong plate / not your vehicle / never there:** fight. The summons copies are
  your evidence either way.
- **Tickets are yours:** appearing before the judge frequently gets penalties (often
  2–3× the base fine) reduced or waived, especially on a first offense or if notices
  went astray. Villages also run periodic amnesty programs — ask.
- **Just want it over:** pay the court directly — certified check or money order with
  summons numbers and plate written on it, or the court's authorized online portal.
  Courts typically refuse personal checks at this stage.

## Maximum dispute (the "I'm not paying these people" track)

If the goal is to concede nothing and make every party prove every step, run all
three fronts at once:

1. **Collector** — `collector_dispute_letter.md` with `nyc_consumer` (and, if
   verified, `dcwp_license_not_found`): full dispute, verification demand,
   stop-collection demand, license demand, written-only contact, report-as-disputed.
   Certified mail. The collector now owns a file it must document or drop.
2. **Court** — `court_vacate_and_plea.md`: vacate the defaults, plead not guilty,
   demand a hearing, ask the court to recall the case from the collector and hold any
   DMV/scofflaw referral. This attacks the *penalties* (usually the bulk of the
   balance) and puts the burden of proof back on the village.
3. **Village** — `village_foil_request.md`: FOIL has a statutory clock (5-business-day
   acknowledgment). If the village can't produce proof it mailed the required notices,
   that's the core of the vacate application; if it can't produce a legally adopted
   penalty schedule, the penalties themselves are attackable.

Then hold `docs/escalation.md` in reserve: any misstep by the collector becomes a
CFPB / NY AG / DCWP / DFS complaint.

Honest expectations: disputing doesn't erase valid tickets. The realistic wins are
dismissal (bad service/notice, wrong vehicle, missing records) or a big cut (penalties
vacated, base fines negotiated). The track above maximizes both chances while keeping
you out of scofflaw/warrant territory, because the matter becomes *actively contested*
instead of *ignored*.

## When the car is gone — the ownership defense

Parking liability follows the **registrant of record on the violation date** — not
whoever holds the registration today, and not where the car physically is. A crashed,
sold, or stolen car keeps generating tickets in your name if the plates were never
surrendered or transferred. The defense is documentary:

1. **Pull the plate's registration abstract** — NY DMV
   [Records Request Navigator](https://dmv.ny.gov/dmv-records/records-request-navigator)
   online, or
   [form MV-15](https://dmv.ny.gov/records/get-a-vehicle-registration-or-title-record-abstract)
   by mail. It shows who the plate's registrant was on the violation date and when the
   registration ended.
   - Registration ended **before** the violation date → complete defense. Attach the
     abstract to the court letter: the summonses were issued against a vehicle that
     wasn't yours.
   - Registration still yours on the violation date → pivot to equities: the vehicle
     was wrecked, stolen, or out of your possession. Gather the evidence below and ask
     for dismissal or penalty relief.
2. **Prove what happened to the car**: police/crash report
   ([DMV crash-report ordering](https://dmv.ny.gov/records/order-and-access-motor-vehicle-crash-accident-reports),
   or the [NYPD Collision Report Portal](https://collisionreport.nypdonline.org/) for
   NYC; MTA Bridges & Tunnels police for incidents on their crossings), insurance
   total-loss letter, salvage/junk title transfer (MV-907A), tow or impound records.
3. **Stolen vehicle or plates**: the police report and its date are the defense —
   courts routinely dismiss tickets issued while a vehicle was reported stolen.
4. **Close the loop**: if the plates were never surrendered, surrender them now (or
   report them lost/stolen) and keep the FS-6 receipt — that stops future tickets
   from landing on you.

Set `ownership_statement` in the case file to fold this into the collector and court
letters; attach the documents once you have them. Keep the statement strictly factual
— it goes to a court.

## What not to do

- **Don't ignore it.** Unanswered NY tickets escalate: scofflaw designation, DMV
  registration renewal denial/suspension, growing penalties — and some village courts
  (Hempstead included) warn of arrest warrants for unresolved summonses.
- **Don't pay the collector by phone or personal check.** Pay the court, traceably,
  if you pay at all.
- **Don't admit or promise anything** in writing or by phone while disputing.
- **Don't miss the 30-day window.** A late dispute still has practical value, but the
  statutory stop-collection lever is strongest inside 30 days.

## If the collector misbehaves

Harassment, false threats, or refusing to verify: complaints go to the CFPB
(consumerfinance.gov/complaint), the NY Attorney General, and — for NYC residents —
NYC DCWP, which licenses collectors operating on NYC consumers.
