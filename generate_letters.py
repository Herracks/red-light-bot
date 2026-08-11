#!/usr/bin/env python3
"""Generate ready-to-mail dispute letters from a case file.

Usage:
    python3 generate_letters.py cases/mycase.local.json [-o out] [--pdf]

The case file is JSON (see cases/example.case.json). Real case files contain
personal information -- name them *.local.json so git ignores them.
"""
import argparse
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = REPO_ROOT / "templates"

ASSUMED_MAIL_DAYS = 5      # if received_date is unknown, assume notice_date + this
DISPUTE_WINDOW_DAYS = 30   # validation window printed on FDCPA-style notices


def parse_iso(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def long_date(d):
    if isinstance(d, str):
        d = parse_iso(d)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def address_block(name, lines):
    # Two trailing spaces = hard line break in markdown; the PDF renderer
    # splits on newlines either way.
    return "  \n".join([name] + list(lines))


def build_context(case):
    person = case["person"]
    collector = case["collector"]
    court = case["court"]
    vehicle = case["vehicle"]
    summonses = case["summonses"]

    ctx = {
        "person.full_name": person["full_name"],
        "person.address_block": address_block(person["full_name"], person["address_lines"]),
        "vehicle.plate": vehicle["plate"],
        "vehicle.plate_state": vehicle.get("plate_state", ""),
        "collector.name": collector["name"],
        "collector.address_block": address_block(collector["name"], collector["address_lines"]),
        "collector.notice_date_long": long_date(collector["notice_date"]),
        "collector.total_due": collector["total_due"],
        "court.name": court["name"],
        "court.address_block": address_block(court["name"], court["address_lines"]),
        "letter_date_long": long_date(case.get("letter_date") or date.today().isoformat()),
        "summons_numbers": ", ".join(s["number"] for s in summonses),
        "summons_issue_dates": ", ".join(sorted({long_date(s["issue_date"]) for s in summonses})),
        "fine_total": f"{sum(float(s['fine'].replace(',', '')) for s in summonses):,.2f}",
        "penalty_total": f"{sum(float(s['penalty'].replace(',', '')) for s in summonses):,.2f}",
    }

    contact = []
    if person.get("email"):
        contact.append(f"by email at {person['email']}")
    if person.get("phone"):
        contact.append(f"by phone at {person['phone']}")
    ctx["contact_suffix"] = (", or " + ", or ".join(contact)) if contact else ""

    village = case.get("village")
    if village:
        ctx["village.name"] = village["name"]
        ctx["village.address_block"] = address_block(village["name"], village["address_lines"])

    opts = case.get("options", {})

    ctx["dcwp_paragraph"] = ""
    if opts.get("nyc_consumer"):
        para = (
            "I am a resident of New York City. New York City requires any agency collecting or "
            "attempting to collect debts from New York City residents to hold a debt collection "
            "agency license issued by the NYC Department of Consumer and Worker Protection, even "
            "if the agency is located outside the City (N.Y.C. Admin. Code § 20-490). State in "
            "writing the DCWP license number under which you direct collection activity at New "
            "York City residents."
        )
        if opts.get("dcwp_license_not_found"):
            para += (
                " I note that I was unable to locate any DCWP debt collection agency license "
                f"for {collector['name']} in the City's public license records."
            )
        ctx["dcwp_paragraph"] = para

    ctx["no_notice_paragraph"] = ""
    if opts.get("no_notice"):
        ctx["no_notice_paragraph"] = (
            "I did not receive these summonses, and I received no notice of them, of any "
            "penalties, or of any default, until the collection notice described above. On "
            "that basis I respectfully ask that any default conviction or judgment be vacated "
            "for lack of the required notice."
        )

    ctx["foil_delivery_sentence"] = (
        f"Where possible, please provide records electronically to {person['email']}."
        if person.get("email") else ""
    )

    # Free-text statement that the vehicle was not yours / not in your possession,
    # folded into the collector and court letters. Keep it strictly factual.
    ctx["ownership_paragraph"] = case.get("ownership_statement") or ""
    return ctx


PLACEHOLDER = re.compile(r"\{\{([a-zA-Z0-9_.]+)\}\}")


def render(template_text, ctx):
    def sub(m):
        key = m.group(1)
        if key not in ctx:
            raise KeyError(key)
        return ctx[key]
    return PLACEHOLDER.sub(sub, template_text)


def deadline_report(case):
    collector = case["collector"]
    notice = parse_iso(collector["notice_date"])
    received = collector.get("received_date")
    if received:
        received = parse_iso(received)
        basis = "date you recorded receiving the notice"
    else:
        received = notice + timedelta(days=ASSUMED_MAIL_DAYS)
        basis = f"notice date + {ASSUMED_MAIL_DAYS} days assumed mail time"
    deadline = received + timedelta(days=DISPUTE_WINDOW_DAYS)
    days_left = (deadline - date.today()).days
    lines = [
        f"notice date:       {notice.isoformat()}",
        f"received (est.):   {received.isoformat()}  ({basis})",
        f"dispute deadline:  {deadline.isoformat()}  (received + {DISPUTE_WINDOW_DAYS} days)",
    ]
    if days_left < 0:
        lines.append(
            f"WARNING: the {DISPUTE_WINDOW_DAYS}-day window closed about {-days_left} days ago. "
            "Send the dispute anyway, noting the actual date you received the notice."
        )
    else:
        lines.append(f"days remaining:    {days_left} -- mail the dispute letter certified, soon")
    return "\n".join(lines)


def markdown_to_pdf(md_text, out_path):
    """Render the simple markdown subset used by the templates to a letter PDF."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except ImportError:
        return False

    body = ParagraphStyle("Body", fontName="Times-Roman", fontSize=11, leading=15)
    listy = ParagraphStyle("List", parent=body, leftIndent=24)

    def inline(text):
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    story = []
    for block in re.split(r"\n\s*\n", md_text.strip()):
        block = block.strip()
        if not block:
            continue
        if block == "&nbsp;":  # signature gap
            story.append(Spacer(1, 30))
            continue
        lines = [l.rstrip() for l in block.split("\n")]
        if all(re.match(r"^(\d+\.|-)\s", l) for l in lines):
            for l in lines:
                story.append(Paragraph(inline(l), listy))
                story.append(Spacer(1, 4))
            story.append(Spacer(1, 8))
        else:
            story.append(Paragraph("<br/>".join(inline(l) for l in lines), body))
            story.append(Spacer(1, 12))

    doc = SimpleDocTemplate(
        str(out_path), pagesize=letter,
        leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=inch,
    )
    doc.build(story)
    return True


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("case_file", help="path to a case JSON file (see cases/example.case.json)")
    ap.add_argument("-o", "--out", default="out", help="output directory (default: out/)")
    ap.add_argument("--pdf", action="store_true", help="also render PDFs (requires reportlab)")
    args = ap.parse_args()

    case = json.loads(Path(args.case_file).read_text())
    ctx = build_context(case)

    out_dir = Path(args.out) / case.get("case_name", "case")
    out_dir.mkdir(parents=True, exist_ok=True)

    wanted = case.get("templates")
    for tmpl in sorted(TEMPLATE_DIR.glob("*.md")):
        if wanted and tmpl.stem not in wanted:
            continue
        try:
            text = render(tmpl.read_text(), ctx)
        except KeyError as e:
            print(f"skipped {tmpl.name} (case file has no value for {{{{{e.args[0]}}}}})")
            continue
        md_path = out_dir / tmpl.name
        md_path.write_text(text)
        print(f"wrote {md_path}")
        if args.pdf:
            if markdown_to_pdf(text, md_path.with_suffix(".pdf")):
                print(f"wrote {md_path.with_suffix('.pdf')}")
            else:
                print("reportlab not installed -- skipped PDF (pip install reportlab)")

    print()
    print(deadline_report(case))


if __name__ == "__main__":
    main()
