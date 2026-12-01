import urllib.request
import json
from datetime import datetime, timezone

def get_real_trm():
    try:
        url = "https://www.datos.gov.co/resource/32sa-8pi3.json?$limit=1&$order=vigenciadesde%20DESC"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode())
            if data and 'valor' in data[0]:
                return float(data[0]['valor'])
    except Exception as e:
        print("Error datos.gov.co:", e)

    try:
        url = "https://co.dolarapi.com/v1/trm"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode())
            if 'valor' in data:
                return float(data['valor'])
    except Exception as e:
        print("Error dolarapi:", e)
    return None

def get_ny_cocoa():
    # Fuente 1: Yahoo Finance (CC=F - Futuros Cacao ICE NY)
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/CC=F?interval=15m&range=5d"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode())
            result = data["chart"]["result"][0]
            closes = [round(float(x), 2) for x in result["indicators"]["quote"][0]["close"] if x is not None]
            price = result["meta"].get("regularMarketPrice") or (closes[-1] if closes else None)
            if price and float(price) > 0:
                return round(float(price), 2), closes[-30:]
    except Exception as e:
        print("Error Yahoo CC=F:", e)

    # Fuente 2: Stooq (cc.f)
    try:
        url = "https://stooq.com/q/l/?s=cc.f&f=sd2t2ohlcv&h&e=csv"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as res:
            lines = res.read().decode("utf-8").strip().splitlines()
            if len(lines) >= 2:
                cols = lines[1].split(",")
                price = round(float(cols[6]), 2)
                if price > 0:
                    return price, [round(float(cols[3]), 2), round(float(cols[5]), 2), round(float(cols[4]), 2), price]
    except Exception as e:
        print("Error Stooq:", e)

    return None, []

if __name__ == "__main__":
    precio_ny, historial = get_ny_cocoa()
    trm = get_real_trm()

    if precio_ny is None:
        raise RuntimeError("No se pudo obtener el precio real de NY.")

    salida = {
        "precio_ny": precio_ny,
        "trm": trm,
        "historial": historial if len(historial) >= 2 else [precio_ny, precio_ny],
        "actualizado": datetime.now(timezone.utc).isoformat()
    }

    with open("precio.json", "w", encoding="utf-8") as f:
        json.dump(salida, f, indent=2)

    print(f"✅ precio.json generado con éxito: NY=${precio_ny} | TRM=${trm}")
