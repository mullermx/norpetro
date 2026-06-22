"""
Fetches weekly gasoline prices from CRE (datos.gob.mx) and writes data/mexico.json.
Source: https://datos.gob.mx/busca/dataset/estaciones-de-servicio-gasolineras-y-precios-referencia-de-venta
"""

import json
import sys
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

CRE_URL = "https://publicacionexterna.azurewebsites.net/publicaciones/prices"
FX_URL  = "https://api.frankfurter.app/latest?base=USD&symbols=MXN"

STATE_MAP = {
    "AGUASCALIENTES": "Aguascalientes",
    "BAJA CALIFORNIA": "Baja California",
    "BAJA CALIFORNIA SUR": "Baja California Sur",
    "CAMPECHE": "Campeche",
    "CHIAPAS": "Chiapas",
    "CHIHUAHUA": "Chihuahua",
    "CIUDAD DE MEXICO": "Ciudad de México",
    "COAHUILA": "Coahuila",
    "COLIMA": "Colima",
    "DURANGO": "Durango",
    "GUANAJUATO": "Guanajuato",
    "GUERRERO": "Guerrero",
    "HIDALGO": "Hidalgo",
    "JALISCO": "Jalisco",
    "MEXICO": "Estado de México",
    "MICHOACAN": "Michoacán",
    "MORELOS": "Morelos",
    "NAYARIT": "Nayarit",
    "NUEVO LEON": "Nuevo León",
    "OAXACA": "Oaxaca",
    "PUEBLA": "Puebla",
    "QUERETARO": "Querétaro",
    "QUINTANA ROO": "Quintana Roo",
    "SAN LUIS POTOSI": "San Luis Potosí",
    "SINALOA": "Sinaloa",
    "SONORA": "Sonora",
    "TABASCO": "Tabasco",
    "TAMAULIPAS": "Tamaulipas",
    "TLAXCALA": "Tlaxcala",
    "VERACRUZ": "Veracruz",
    "YUCATAN": "Yucatán",
    "ZACATECAS": "Zacatecas",
}

def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "NorPetro/1.0 (+https://norpetro.com)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())

def get_usd_per_mxn() -> float:
    try:
        data = fetch_json(FX_URL)
        mxn_per_usd = data["rates"]["MXN"]
        return round(1 / mxn_per_usd, 6)
    except Exception as e:
        print(f"FX fetch failed: {e}", file=sys.stderr)
        return 0.05128

def main():
    out_path = Path(__file__).parent.parent / "data" / "mexico.json"
    existing = json.loads(out_path.read_text(encoding="utf-8"))

    print("Fetching CRE prices...")
    try:
        raw = fetch_json(CRE_URL)
    except Exception as e:
        print(f"CRE fetch failed: {e}", file=sys.stderr)
        sys.exit(1)

    # CRE response is a list of station objects with keys:
    # "place" (state), "product" ("magna"/"premium"/"diesel"), "price"
    state_prices: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    # station_data: cre_id → {name, brand, city, state, lat, lng, products: {magna, premium, diesel}}
    station_data: dict[str, dict] = {}

    stations = raw if isinstance(raw, list) else raw.get("data", [])
    for s in stations:
        state_raw = (s.get("place") or s.get("state") or "").upper().strip()
        product   = (s.get("product") or "").lower().strip()
        try:
            price = float(s.get("price") or 0)
        except (TypeError, ValueError):
            continue
        if price <= 0 or state_raw not in STATE_MAP:
            continue
        if product in ("magna", "premium", "diesel"):
            state_prices[state_raw][product].append(price)

        # Collect station-level data when coordinates are present
        lat = s.get("latitude") or s.get("lat")
        lng = s.get("longitude") or s.get("lng") or s.get("lon")
        station_id = str(s.get("cre_id") or s.get("id") or "")
        if station_id and lat and lng:
            try:
                lat_f, lng_f = float(lat), float(lng)
            except (TypeError, ValueError):
                lat_f, lng_f = None, None
            if lat_f and lng_f and product in ("magna", "premium", "diesel"):
                if station_id not in station_data:
                    station_data[station_id] = {
                        "id": station_id,
                        "name": (s.get("name") or s.get("business_name") or "").strip(),
                        "brand": (s.get("brand") or "PEMEX").strip(),
                        "city": (s.get("municipality") or s.get("city") or "").strip(),
                        "state": STATE_MAP.get(state_raw, state_raw.title()),
                        "lat": round(lat_f, 6),
                        "lng": round(lng_f, 6),
                    }
                station_data[station_id][product] = price

    if not state_prices:
        print("No station data parsed — check CRE API response format.", file=sys.stderr)
        sys.exit(1)

    usd_per_mxn = get_usd_per_mxn()
    print(f"Exchange rate: 1 MXN = {usd_per_mxn:.6f} USD")

    states_out = []
    all_magna  = []
    for state_raw, products in sorted(state_prices.items()):
        name = STATE_MAP[state_raw]
        def avg(lst):
            return round(sum(lst) / len(lst), 2) if lst else None
        magna   = avg(products.get("magna", []))
        premium = avg(products.get("premium", []))
        diesel  = avg(products.get("diesel", []))
        states_out.append({"name": name, "magna": magna, "premium": premium, "diesel": diesel})
        if magna:
            all_magna.append((name, magna))

    avg_magna = round(sum(p for _, p in all_magna) / len(all_magna), 2) if all_magna else existing["avg_magna_mxn"]
    cheapest  = min(all_magna, key=lambda x: x[1]) if all_magna else (existing["cheapest_state"], existing["cheapest_magna_mxn"])

    output = {
        "updated":          str(date.today()),
        "usd_per_mxn":      usd_per_mxn,
        "avg_magna_mxn":    avg_magna,
        "avg_premium_mxn":  round(sum(s["premium"] for s in states_out if s["premium"]) / sum(1 for s in states_out if s["premium"]), 2),
        "avg_diesel_mxn":   round(sum(s["diesel"] for s in states_out if s["diesel"]) / sum(1 for s in states_out if s["diesel"]), 2),
        "avg_usd_per_liter": round(avg_magna * usd_per_mxn, 4),
        "change_pct_week":  round((avg_magna - existing["avg_magna_mxn"]) / existing["avg_magna_mxn"] * 100, 2),
        "cheapest_state":   cheapest[0],
        "cheapest_magna_mxn": cheapest[1],
        "states":           states_out,
    }

    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} — avg magna MXN ${avg_magna}, cheapest: {cheapest[0]} ${cheapest[1]}")

    # Write station-level data if the API returned coordinates
    if station_data:
        stations_out = []
        for sid, st in station_data.items():
            if "magna" in st or "premium" in st or "diesel" in st:
                stations_out.append({
                    "id": st["id"],
                    "name": st["name"] or "Gasolinera",
                    "brand": st["brand"],
                    "city": st["city"],
                    "state": st["state"],
                    "lat": st["lat"],
                    "lng": st["lng"],
                    "magna": st.get("magna"),
                    "premium": st.get("premium"),
                    "diesel": st.get("diesel"),
                })
        stations_path = out_path.parent / "mexico_stations.json"
        stations_path.write_text(json.dumps({
            "updated": str(date.today()),
            "stations": stations_out,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote {stations_path} — {len(stations_out)} stations with coordinates")

if __name__ == "__main__":
    main()
