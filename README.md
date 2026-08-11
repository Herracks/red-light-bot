# red-light-bot

A small toolkit for pushing back on parking / red-light tickets and the debt-collection
notices that follow them. It turns a JSON description of your case into ready-to-mail
letters:

- **`collector_dispute_letter.md`** — a written dispute + validation demand to the
  collection agency. Sent within 30 days of receiving a collection notice, it forces
  the collector to stop and produce verification of the debt (itemized amounts, copies
  of the original tickets, any judgment) before collecting further. With the
  `nyc_consumer` option it also demands the collector's NYC DCWP license number.
- **`court_vacate_and_plea.md`** — the counterattack: asks the court to vacate any
  default convictions, enter not-guilty pleas, schedule a hearing, recall the case
  from the collector, and hold any scofflaw/DMV referral pending disposition.
- **`court_records_request.md`** — a milder court letter: records and status only,
  without the vacate/plea application.
- **`village_foil_request.md`** — a NY Freedom of Information Law request to the
  village for the tickets, proof any notices were actually mailed, the legally
  adopted penalty schedule, and the village's contract with the collector.

## ⚠️ Privacy

**This repo is public. Never commit a real case file.** Real case files contain your
name, home address, and plate number. Name them `cases/<name>.local.json` — git
ignores `*.local.json`, `out/`, and `*.pdf` (see `.gitignore`).

## Quickstart

```bash
cp cases/example.case.json cases/mycase.local.json
# edit cases/mycase.local.json with your real details
python3 generate_letters.py cases/mycase.local.json --pdf
```

Output lands in `out/<case_name>/` as markdown and (with `--pdf`, requires
`pip install reportlab`) as printable PDFs. The script also prints your estimated
30-day dispute deadline.

Then: print, sign, and mail the collector letter **certified mail, return receipt
requested**, and keep copies of everything.

### Case file knobs

- `"templates": ["collector_dispute_letter", "court_vacate_and_plea", ...]` — render
  only these; omit to render every template (ones missing required fields are skipped).
- `"ownership_statement": "..."` — a strictly factual statement (it goes to a court)
  about the vehicle: that it wasn't yours on the violation date, or what happened to
  it since (sold, crashed, stolen). Be precise about timing — if the vehicle was
  yours when the tickets issued, say events happened *after*; never imply a
  wasn't-mine defense you don't have. Folded into the collector and court letters.
  See "When the car is gone" in the playbook.
- `"village": {...}` — required for the FOIL request.
- `"options"`:
  - `"nyc_consumer": true` — add the NYC DCWP license demand to the collector letter;
  - `"dcwp_license_not_found": true` — additionally state that no DCWP license appears
    in NYC's public registry (verify first: search the
    [Legally Operating Businesses](https://data.cityofnewyork.us/Business/Legally-Operating-Businesses/w7w3-xahh)
    dataset);
  - `"no_notice": true` — **only if actually true**, state in the court letter that you
    never received the tickets or any notice before the collection letter. It
    strengthens the vacate application, but never assert it falsely to a court.

## The playbook

See [`docs/playbook.md`](docs/playbook.md) for the full sequence: verifying the
collector is legitimate, the 30-day validation window, getting the court records,
and deciding whether to fight, negotiate, or pay.

## Not legal advice

This is a personal toolkit, not a lawyer. It generates general-purpose consumer
dispute letters. For anything with real stakes (judgments, warrants, license/
registration holds), confirm the specifics with the court or an attorney.
