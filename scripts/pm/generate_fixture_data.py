#!/usr/bin/env python3
"""Generate fictional evaluation data for the campus lost-and-found prototype.

Read-only with respect to the application: it only writes a JSON file.
It does not import Django and does not touch the database.
"""
import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

CATEGORIES = [
    "bottle", "earphones", "umbrella", "wallet", "phone",
    "book", "card", "bag", "keys", "glasses",
]
COLORS = ["black", "blue", "white", "red", "green", "grey", "yellow", "pink"]
BRANDS = [
    "Anker", "Sony", "Xiaomi", "Nike", "Adidas",
    "Uniqlo", "Casio", "No brand", "Unknown",
]
LOCATIONS = [
    "North Gate Guard Post A", "Library entrance", "Teaching Building B",
    "Canteen", "Sports Field", "Dormitory Lobby", "Bus Stop", "Student Center",
]
FEATURES = [
    "with a small scratch", "with a sticker", "with a broken zip",
    "with a blue tag", "with a name label", "with a metal clip",
    "with a worn corner", "with a red strap",
]
BASE_DATE = date(2026, 10, 1)

def iso(d: date) -> str:
    return d.isoformat()

def make_report(
    report_id: str, report_type: str, category: str, color: str,
    brand: str, location: str, report_date: date, description: str,
    pair_id: Optional[str] = None, expected_match_id: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "id": report_id,
        "type": report_type,
        "category": category,
        "color": color,
        "brand": brand,
        "location": location,
        "date": iso(report_date),
        "description": description,
        "status": "published",
        "pair_id": pair_id,
        "expected_match_id": expected_match_id,
    }

def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Generate fictional lost-and-found evaluation data.")
    parser.add_argument("--out", default="fixtures/pm/demo_reports.json", help="Output JSON path.")
    parser.add_argument("--seed", type=int, default=20261017)
    args = parser.parse_args(argv)

    rng = random.Random(args.seed)
    reports: List[Dict[str, Any]] = []

    # 40 known lost-found pairs = 80 reports.
    for i in range(1, 41):
        category = CATEGORIES[(i - 1) % len(CATEGORIES)]
        color = COLORS[(i * 3) % len(COLORS)]
        brand = BRANDS[(i * 5) % len(BRANDS)]
        location = LOCATIONS[(i * 2) % len(LOCATIONS)]
        feature = FEATURES[(i * 7) % len(FEATURES)]

        lost_date = BASE_DATE + timedelta(days=i)
        found_date = lost_date + timedelta(days=rng.randint(0, 3))

        lost_id, found_id, pair_id = f"L-{i:04d}", f"F-{i:04d}", f"P-{i:04d}"
        description = f"{color} {brand} {category} {feature}"

        reports.append(make_report(lost_id, "lost", category, color, brand, location, lost_date, description, pair_id, found_id))
        reports.append(make_report(found_id, "found", category, color, brand, location, found_date, description, pair_id, lost_id))

    # 100 distractors: 50 lost + 50 found, no expected match.
    for i in range(1, 51):
        category, color, brand = rng.choice(CATEGORIES), rng.choice(COLORS), rng.choice(BRANDS)
        location, feature = rng.choice(LOCATIONS), rng.choice(FEATURES)
        d = BASE_DATE + timedelta(days=rng.randint(1, 60))
        desc = f"{color} {brand} {category} {feature}"
        reports.append(make_report(f"L-{40 + i:04d}", "lost", category, color, brand, location, d, desc))

        category2, color2, brand2 = rng.choice(CATEGORIES), rng.choice(COLORS), rng.choice(BRANDS)
        location2, feature2 = rng.choice(LOCATIONS), rng.choice(FEATURES)
        d2 = BASE_DATE + timedelta(days=rng.randint(1, 60))
        desc2 = f"{color2} {brand2} {category2} {feature2}"
        reports.append(make_report(f"F-{40 + i:04d}", "found", category2, color2, brand2, location2, d2, desc2))

    # 20 unmatched loss reports.
    for i in range(1, 21):
        category, color, brand = rng.choice(CATEGORIES), rng.choice(COLORS), rng.choice(BRANDS)
        location, feature = rng.choice(LOCATIONS), rng.choice(FEATURES)
        d = BASE_DATE + timedelta(days=rng.randint(1, 60))
        desc = f"{color} {brand} {category} {feature} (unmatched case)"
        reports.append(make_report(f"L-{90 + i:04d}", "lost", category, color, brand, location, d, desc))

    assert len(reports) == 200, len(reports)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "metadata": {
            "seed": args.seed,
            "total_reports": len(reports),
            "note": "Fictional data for coursework testing only.",
        },
        "reports": reports,
    }

    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Successfully wrote {len(reports)} reports to {out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
