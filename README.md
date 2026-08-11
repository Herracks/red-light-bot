# red-light-bot

A small toolkit for pushing back on parking / red-light tickets and the debt-collection
notices that follow them. It turns a JSON description of your case into ready-to-mail
letters:

- **`collector_dispute_letter.md`** — a written dispute + validation demand to the
  collection agency. Sent within 30 days of receiving a collection notice, it forces
  the collector to stop and produce verification of the debt (itemized amounts, copies
  of the original tickets, any judgment) before collecting further.
- **`court_records_request.md`** — a records request to the local court that issued the
  tickets: copies of each summons, disposition status, penalty itemization, and the
  procedure to vacate a default / be heard.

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

## The playbook

See [`docs/playbook.md`](docs/playbook.md) for the full sequence: verifying the
collector is legitimate, the 30-day validation window, getting the court records,
and deciding whether to fight, negotiate, or pay.

## Not legal advice

This is a personal toolkit, not a lawyer. It generates general-purpose consumer
dispute letters. For anything with real stakes (judgments, warrants, license/
registration holds), confirm the specifics with the court or an attorney.
