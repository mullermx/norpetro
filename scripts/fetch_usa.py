"""
Fetches weekly gasoline prices from EIA API v2 and writes data/usa.json.
Source: https://www.eia.gov/petroleum/gasprices/
API docs: https://www.eia.gov/opendata/
"""

import json
import os
import sys
import urllib.request
import urllib.parse
from collections import defaultdict
from datetime import date
from pathlib import Path

EIA_BASE = "https://api.eia.gov/v2/petroleum/pri/gnd/data/"
GAL_TO_LITER = 0.26417

PRODUCT_REGULAR = "EPM0R"

STATE_ALIASES = {
    "U.S.": None,
    "PADD 1": None, "PADD 1A": None, "PADD 1B": None, "PADD 1C": None,
    "PADD 2": None, "PADD 3": None, "PADD 4": None, "PADD 5": None,
    "East Coast": None, "New England": None, "Central Atlantic": None,
    "Lower Atlantic": None, "Midwest": None, "Gulf Coast": None,
    "Rocky Mountain": None, "West Coast": None,
    "West Coast less California": None,
}

def fetch_eia(api_key: str) -> list[dict]:
    params = urllib.parse.urlencode([
        ("api_key", api_key),
        ("frequency", "weekly"),
        ("data[0]", "value"),
        ("facets[product][]", PRODUCT_REGULAR),
        ("sort[0][column]", "period"),
        ("sort[0][direction]", "desc"),
        ("offset", "0"),
        ("length", "800"),
    ])
    url = f"{EIA_BASE}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "NorPetro/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["response"]["data"]

def main():
    api_key = os.environ.get("EIA_API_KEY", "")
    if not api_key:
        print("EIA_API_KEY not set", file=sys.stderr)
        sys.exit(1)

    out_path = Path(__file__).parent.parent / "data" / "usa.json"
    existing = json.loads(out_path.read_text(encoding="utf-8"))

    print("Fetching EIA prices...")
    raw = fetch_eia(api_key)

    # Take the most recent week's data per state
    latest_by_area: dict[str, float] = {}
    latest_period = ""

    for row in raw:
        area  = row.get("area-name", "").strip()
        value = row.get("value")
        period = row.get("period", "")
        if value is None or area in STATE_ALIASES or STATE_ALIASES.get(area) is None and area in STATE_ALIASES:
            continue
        if area not in latest_by_area:
            latest_by_area[area] = float(value)
            if not latest_period:
                latest_period = period
        elif period == latest_period:
            latest_by_area[area] = float(value)

    # Filter to state-level only (skip regions)
    states = {k: v for k, v in latest_by_area.items() if k not in STATE_ALIASES}

    if not states:
        print("No state data found", file=sys.stderr)
        sys.exit(1)

    all_prices = list(states.values())
    avg_regular = round(sum(all_prices) / len(all_prices), 3)
    cheapest = min(states.items(), key=lambda x: x[1])

    states_out = sorted(
        [{"name": name, "regular": round(price, 3)} for name, price in states.items()],
        key=lambda x: x["regular"]
    )

    output = {
        "updated":                  str(date.today()),
        "usd_per_gallon_to_liter":  GAL_TO_LITER,
        "avg_regular_usd_gal":      avg_regular,
        "avg_midgrade_usd_gal":     existing.get("avg_midgrade_usd_gal", 0),
        "avg_premium_usd_gal":      existing.get("avg_premium_usd_gal", 0),
        "avg_diesel_usd_gal":       existing.get("avg_diesel_usd_gal", 0),
        "avg_usd_per_liter":        round(avg_regular * GAL_TO_LITER, 4),
        "change_pct_week":          round((avg_regular - existing["avg_regular_usd_gal"]) / existing["avg_regular_usd_gal"] * 100, 2),
        "cheapest_state":           cheapest[0],
        "cheapest_regular_usd_gal": round(cheapest[1], 3),
        "states":                   states_out,
    }

    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} — avg ${avg_regular}/gal, cheapest: {cheapest[0]} ${cheapest[1]:.3f}")

if __name__ == "__main__":
    main()
