#!/usr/bin/env python3
"""Governance calendar watcher for Standards Design (A01 §5.6, A04 §5.1.2, §5.4.9, G03 §5.2.3).

Scans `Library-Index.md`, `08_Tools/known-issues.json`, and `08_Tools/product-inspections.json` to flag:
  * Normative standards whose `Next Review` is overdue or due within `--review-window` days (default 60).
  * Active waivers (`REC-` rows in `Open`/`Approved` status with a date `Expiry Date`) expired or expiring within `--waiver-window` days (default 30).
  * `08_Tools/known-issues.json` entries expired or due within `--waiver-window` days.
  * Scheduled Consistency Review (`Audit` per `G03 §5.1`) cadence (`A04 §5.1.2`: 6 months in Year 1, 12 months thereafter).
  * Product and library inspection cadences declared in `08_Tools/product-inspections.json` (`G03 §5.2.3`).
  * With `--pins` (needs network access): pinned tools whose source has moved on or could not be checked (`pin_watch.py`).

Usage (from the repository root):
    python3 08_Tools/governance_watch.py
    python3 08_Tools/governance_watch.py --summary watch.md --fail-on-action
    python3 08_Tools/governance_watch.py --date 2027-04-15
    python3 08_Tools/governance_watch.py --pins

Exit status: 0 when no action is due; 2 with `--fail-on-action` when any item is due or overdue.
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import json
import re
import sys
from pathlib import Path

import library_register
import pin_watch

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX = ROOT / "Library-Index.md"
DEFAULT_KNOWN = ROOT / "08_Tools" / "known-issues.json"
DEFAULT_INSPECTIONS = ROOT / "08_Tools" / "product-inspections.json"
CADENCE_MONTHS: dict[str, int] = {
    "monthly": 1,
    "quarterly": 3,
    "semi-annually": 6,
    "semiannually": 6,
    "annually": 12,
    "annual": 12,
}


def _ticks(cell: str) -> str:
    m = re.search(r"`([^`]*)`", cell)
    return m.group(1) if m else cell.strip()


def _table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*:?-{3,}", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def _add_months(d: dt.date, months: int) -> dt.date:
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def _reviews_due(idx: str, today: dt.date, review_window: int) -> list[dict]:
    """1. Standard Next Review dates."""
    sec4 = idx.split("## 4.", 1)[1].split("## 5.", 1)[0]
    reviews_due: list[dict] = []
    for r in _table_rows(sec4):
        if len(r) < 7:
            continue
        code, title, status, raw_due = _ticks(r[0]), r[1], _ticks(r[4]), _ticks(r[6])
        if not re.fullmatch(r"[A-H]\d{2}", code) or status != "Approved":
            continue
        due = dt.date.fromisoformat(raw_due)
        days = (due - today).days
        if days <= review_window:
            severity = "overdue (>30d)" if days < -30 else ("past due" if days < 0 else "upcoming")
            reviews_due.append({"code": code, "title": title, "due": raw_due, "days": days, "severity": severity})
    return reviews_due


def _records_due(idx: str, today: dt.date, waiver_window: int) -> tuple[list[dict], list[tuple[dt.date, str]]]:
    """2. Active waivers & last Consistency Review."""
    sec7 = idx.split("## 7.", 1)[1].split("## 8.", 1)[0]
    waivers_due: list[dict] = []
    review_dates: list[tuple[dt.date, str]] = []
    for r in _table_rows(sec7):
        if len(r) < 7:
            continue
        code, title, raw_date, status, expiry = _ticks(r[0]), r[1], _ticks(r[3]), _ticks(r[5]), _ticks(r[6])
        if not re.fullmatch(r"REC-[A-H]\d{2}-\d{3}", code):
            continue
        if re.search(r"Consistency Review|Full-Library Audit", title, re.IGNORECASE):
            try:
                review_dates.append((dt.date.fromisoformat(raw_date), code))
            except ValueError:
                pass
        if status in ("Open", "Approved") and expiry and expiry.lower() != "none":
            exp = dt.date.fromisoformat(expiry)
            days = (exp - today).days
            if days <= waiver_window:
                waivers_due.append({
                    "code": code,
                    "title": title,
                    "status": status,
                    "expiry": expiry,
                    "days": days,
                    "severity": "expired" if days < 0 else "expiring",
                })
    return waivers_due, review_dates


def _known_due(known_path: Path, today: dt.date, waiver_window: int) -> list[dict]:
    """3. Known-issues review_by dates."""
    known_due: list[dict] = []
    if known_path.exists():
        for item in json.loads(known_path.read_text(encoding="utf-8")).get("issues", []):
            raw = str(item.get("review_by", ""))
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
                due = dt.date.fromisoformat(raw)
                days = (due - today).days
                if days <= waiver_window:
                    known_due.append({
                        "id": item.get("id", "unknown"),
                        "review_by": raw,
                        "days": days,
                        "reference": item.get("reference", ""),
                        "severity": "expired" if days < 0 else "expiring",
                    })
    return known_due


def _consistency_due(review_dates: list[tuple[dt.date, str]], lib_start: dt.date, today: dt.date,
                     review_window: int) -> dict | None:
    """4. Next Scheduled Consistency Review (A04 §5.1.2)."""
    consistency: dict | None = None
    if review_dates:
        last_date, last_code = max(review_dates)
        months = 12 if (today - lib_start).days >= 365 else 6
        next_due = _add_months(last_date, months)
        days = (next_due - today).days
        if days <= review_window:
            consistency = {
                "last_record": last_code,
                "last_date": last_date.isoformat(),
                "next_due": next_due.isoformat(),
                "days": days,
                "severity": "overdue" if days < 0 else "upcoming",
            }
    return consistency


def _inspections_due(inspections_path: Path | None, today: dt.date, review_window: int) -> list[dict]:
    """5. Product & library inspection cadences (G03 §5.2.3)."""
    inspections_due: list[dict] = []
    if inspections_path is not None and inspections_path.exists():
        for item in json.loads(inspections_path.read_text(encoding="utf-8")).get("products", []):
            item_status = str(item.get("status", "active")).lower()
            if item_status in ("inactive", "retired", "deprecated"):
                continue
            repo_name = str(item.get("repository", "unknown"))
            subject = str(item.get("subject", "default"))
            cadence = str(item.get("cadence", "annually"))
            last_raw = str(item.get("last_inspection", ""))
            next_raw = str(item.get("next_review", ""))
            ins_due: dt.date | None = None
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", next_raw):
                ins_due = dt.date.fromisoformat(next_raw)
            elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", last_raw):
                months = (
                    int(item["cadence_months"])
                    if "cadence_months" in item and item["cadence_months"] is not None
                    else CADENCE_MONTHS.get(cadence.lower(), 12)
                )
                ins_due = _add_months(dt.date.fromisoformat(last_raw), months)
                next_raw = ins_due.isoformat()
            if ins_due is None:
                inspections_due.append({
                    "repository": repo_name,
                    "subject": subject,
                    "cadence": cadence,
                    "last_inspection": last_raw or "none",
                    "next_review": "unscheduled",
                    "baseline_record": str(item.get("baseline_record", "—")),
                    "days": -1,
                    "severity": "overdue",
                })
                continue
            days = (ins_due - today).days
            if days <= review_window:
                inspections_due.append({
                    "repository": repo_name,
                    "subject": subject,
                    "cadence": cadence,
                    "last_inspection": last_raw or "none",
                    "next_review": next_raw,
                    "baseline_record": str(item.get("baseline_record", "—")),
                    "days": days,
                    "severity": "overdue" if days < 0 else "upcoming",
                })
    return inspections_due


def analyze(
    index_path: Path = DEFAULT_INDEX,
    known_path: Path = DEFAULT_KNOWN,
    *,
    inspections_path: Path | None = DEFAULT_INSPECTIONS,
    today: dt.date | None = None,
    review_window: int = 60,
    waiver_window: int = 30,
) -> dict:
    today = today or dt.date.today()
    idx = library_register.read_index(index_path)

    # Effective date of library (for Year 1 vs subsequent years consistency cadence)
    eff_m = re.search(r"^\|\s*\*\*Effective Date\*\*\s*\|\s*`(\d{4}-\d{2}-\d{2})`\s*\|", idx, re.MULTILINE)
    lib_start = dt.date.fromisoformat(eff_m.group(1)) if eff_m else today

    reviews_due = _reviews_due(idx, today, review_window)
    waivers_due, review_dates = _records_due(idx, today, waiver_window)
    known_due = _known_due(known_path, today, waiver_window)
    consistency = _consistency_due(review_dates, lib_start, today, review_window)
    inspections_due = _inspections_due(inspections_path, today, review_window)

    action_needed = bool(reviews_due or waivers_due or known_due or consistency or inspections_due)
    return {
        "today": today.isoformat(),
        "review_window": review_window,
        "waiver_window": waiver_window,
        "reviews_due": sorted(reviews_due, key=lambda x: (x["days"], x["code"])),
        "waivers_due": sorted(waivers_due, key=lambda x: (x["days"], x["code"])),
        "known_due": sorted(known_due, key=lambda x: (x["days"], x["id"])),
        "consistency_review": consistency,
        "inspections_due": sorted(inspections_due, key=lambda x: (x["days"], x["repository"], x["subject"])),
        "action_needed": action_needed,
    }


def render_markdown(res: dict) -> str:
    lines = [f"## Governance Calendar Watch ({res['today']})", ""]
    if not res["action_needed"]:
        lines.append(
            f"All clear: no standard reviews due within {res['review_window']} days, "
            f"no waivers or known issues expiring within {res['waiver_window']} days, "
            "and no Scheduled Consistency Review or product inspection due yet."
        )
        return "\n".join(lines) + "\n"

    if res["consistency_review"]:
        cr = res["consistency_review"]
        lines += [
            "### Scheduled Consistency Review — Audit (`A04 §5.1.2`, `G03 §5.1`)",
            "",
            f"- Last review: `{cr['last_record']}` ({cr['last_date']}) → Next due: **`{cr['next_due']}`** ({cr['days']} days, `{cr['severity']}`).",
            "- Scaffold with: `python3 08_Tools/new_rec.py --title \"Scheduled Consistency Review\" --type \"Scheduled Consistency Review\" --report check-report/check-report.json --register`",
            "",
        ]

    if res.get("inspections_due"):
        lines += [
            f"### Product Inspections Due / Overdue (within {res['review_window']} days, `G03 §5.2.3`)",
            "",
            "| Repository | Subject | Cadence | Last Inspection | Next Review | Days | State |",
            "| :--- | :--- | :--- | :--- | :--- | ---: | :--- |",
        ]
        for ins in res["inspections_due"]:
            lines.append(
                f"| `{ins['repository']}` | {ins['subject']} | `{ins['cadence']}` | `{ins['last_inspection']}` | "
                f"`{ins['next_review']}` | {ins['days']} | `{ins['severity']}` |"
            )
        lines.append("")

    if res["reviews_due"]:
        lines += [
            f"### Standard Reviews Due / Overdue (within {res['review_window']} days, `A01 §5.6`)",
            "",
            "| Standard | Title | Next Review | Days | State |",
            "| :--- | :--- | :--- | ---: | :--- |",
        ]
        for r in res["reviews_due"]:
            lines.append(f"| `{r['code']}` | {r['title']} | `{r['due']}` | {r['days']} | `{r['severity']}` |")
        lines.append("")

    if res["waivers_due"]:
        lines += [
            f"### Active Waivers Expiring / Expired (within {res['waiver_window']} days, `A04 §5.4.9`)",
            "",
            "| Record | Title | Status | Expiry Date | Days | State |",
            "| :--- | :--- | :--- | :--- | ---: | :--- |",
        ]
        for w in res["waivers_due"]:
            lines.append(f"| `{w['code']}` | {w['title']} | `{w['status']}` | `{w['expiry']}` | {w['days']} | `{w['severity']}` |")
        lines.append("")

    if res["known_due"]:
        lines += [
            "### Known Issues Expiring / Expired (`08_Tools/known-issues.json`)",
            "",
            "| Finding ID | Review By | Days | Reference | State |",
            "| :--- | :--- | ---: | :--- | :--- |",
        ]
        for k in res["known_due"]:
            lines.append(f"| `{k['id']}` | `{k['review_by']}` | {k['days']} | {k['reference']} | `{k['severity']}` |")
        lines.append("")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    ap.add_argument("--known-issues", type=Path, default=DEFAULT_KNOWN)
    ap.add_argument("--product-inspections", type=Path, default=DEFAULT_INSPECTIONS)
    ap.add_argument("--date", help="Override ISO 8601 date (default: today)")
    ap.add_argument("--review-window", type=int, default=60, help="Lookahead days for standard reviews (default: 60)")
    ap.add_argument("--waiver-window", type=int, default=30, help="Lookahead days for waivers & known issues (default: 30)")
    ap.add_argument("--summary", type=Path, help="Write Markdown report to this path")
    ap.add_argument("--fail-on-action", action="store_true", help="Exit 2 when any governance item is due or overdue")
    ap.add_argument("--pins", action="store_true", help="Also report pinned tools (needs network access)")
    args = ap.parse_args(argv)

    today = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    res = analyze(args.index, args.known_issues, inspections_path=args.product_inspections, today=today,
                  review_window=args.review_window, waiver_window=args.waiver_window)
    md = render_markdown(res)
    action_needed = res["action_needed"]
    if args.pins:
        pins = pin_watch.check_all()
        md = md.rstrip("\n") + "\n\n" + pin_watch.render_markdown(pins)
        action_needed = action_needed or pin_watch.action_needed(pins)
    print(md)
    if args.summary:
        args.summary.write_text(md, encoding="utf-8")
    if args.fail_on_action and action_needed:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
