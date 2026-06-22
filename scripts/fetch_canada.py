"""
Fetches weekly gasoline prices from Natural Resources Canada and writes data/canada.json.
Source: https://www.nrcan.gc.ca/energy/fuel-prices/4G
Dataset: https://open.canada.ca/data/en/dataset/7c97a5ad-d617-4c6d-a80c-33bb837a003b
"""

import csv
import io
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

# NRCan open data — weekly pump price survey CSV
NRCAN_CSV_URL = (
    "https://open.canada.ca/data/en/datastore/dump/"
    "7c97a5ad-d617-4c6d-a80c-33bb837a003b"
    "?filters=%7B%7D&q=&distinct=false&plain=false&language=en&limit=500&offset=0&fields=&sort=date+desc"
)
FX_URL = "https://api.frankfurter.app/latest?base=USD&symbols=CAD"

# Province name normalization
PROVINCE_MAP = {
    "AB": "Alberta",
    "BC": "British Columbia",
    "MB": "Manitoba",
    "NB": "New Brunswick",
    "NL": "Newfoundland and Labrador",
    "NS": "Nova Scotia",
    "NT": "Northwest Territories",
    "NU": "Nunavut",
    "ON": "Ontario",
    "PE": "Prince Edward Island",
    "QC": "Quebec",
    "SK": "Saskatchewan",
    "YT": "Yukon",
}

PROVINCE_FULL_MAP = {v.lower(): v for v in PROVINCE_MAP.values()}

def fetch_url(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "NorPetro/1.0 (+https://norpetro.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()

def get_usd_per_cad() -> float:
    try:
        data = json.loads(fetch_url(FX_URL))
        cad_per_usd = data["rates"]["CAD"]
        return round(1 / cad_per_usd, 6)
    except Exception as e:
        print(f"FX fetch failed: {e}", file=sys.stderr)
        return 0.7299

def parse_nrcan_csv(content: bytes) -> dict[str, float]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    province_prices: dict[str, list[float]] = {}
    latest_date = ""

    for row in reader:
        date_val = (row.get("date") or row.get("Date") or "").strip()
        if not date_val:
            continue

        if not latest_date:
            latest_date = date_val
        elif date_val < latest_date:
            continue
        elif date_val > latest_date:
            latest_date = date_val
            province_prices.clear()

        province_raw = (row.get("province") or row.get("Province") or "").strip()
        price_str    = (row.get("gasoline") or row.get("Gasoline") or row.get("regular") or "").strip()

        province = PROVINCE_MAP.get(province_raw) or PROVINCE_FULL_MAP.get(province_raw.lower())
        if not province:
            continue
        try:
            price = float(price_str)
        except (TypeError, ValueError):
            continue
        if price <= 0:
            continue

        province_prices.setdefault(province, []).append(price)

    return {p: round(sum(v) / len(v), 3) for p, v in province_prices.items()}

def main():
    out_path = Path(__file__).parent.parent / "data" / "canada.json"
    existing = json.loads(out_path.read_text(encoding="utf-8"))

    print("Fetching NRCan prices...")
    try:
        content = fetch_url(NRCAN_CSV_URL)
        provinces = parse_nrcan_csv(content)
    except Exception as e:
        print(f"NRCan fetch failed: {e}", file=sys.stderr)
        sys.exit(1)

    if not provinces:
        print("No province data parsed — check NRCan CSV format.", file=sys.stderr)
        sys.exit(1)

    usd_per_cad = get_usd_per_cad()
    print(f"Exchange rate: 1 CAD = {usd_per_cad:.6f} USD")

    all_prices = list(provinces.values())
    avg_cad = round(sum(all_prices) / len(all_prices), 3)
    cheapest = min(provinces.items(), key=lambda x: x[1])

    provinces_out = sorted(
        [{"name": name, "regular": price} for name, price in provinces.items()],
        key=lambda x: x["regular"]
    )

    output = {
        "updated":                  str(date.today()),
        "usd_per_cad":              usd_per_cad,
        "avg_regular_cad_liter":    avg_cad,
        "avg_usd_per_liter":        round(avg_cad * usd_per_cad, 4),
        "change_pct_week":          round((avg_cad - existing["avg_regular_cad_liter"]) / existing["avg_regular_cad_liter"] * 100, 2),
        "cheapest_province":        cheapest[0],
        "cheapest_regular_cad_liter": cheapest[1],
        "provinces":                provinces_out,
    }

    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} — avg CAD ${avg_cad}/L, cheapest: {cheapest[0]} ${cheapest[1]:.3f}")

if __name__ == "__main__":
    main()
