import urllib.request
import json

SUPABASE_URL = "https://anmkioskzubmpzddisl.supabase.co"
SUPABASE_KEY = "sb_publishable_9bAQgfSRr2pc32uiq_N5Nw_Rg3puS1y"

def get_real_trm_colombia():
    try:
        url = "https://www.datos.gov.co/resource/32sa-8pi3.json?$limit=1&$order=vigenciadesde%20DESC"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            if data and 'valor' in data[0]:
                return float(data[0]['valor'])
    except Exception as e:
        print(f"Error datos.gov.co: {e}")

    try:
        url = "https://co.dolarapi.com/v1/trm"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            if 'valor' in data:
                return float(data['valor'])
    except Exception as e:
        print(f"Error dolarapi: {e}")

    return None

def get_ny_cocoa_price():
    # Fuente 1: Stooq (Cotización real ICE Cocoa Futures CC.F en CSV limpio sin bloqueo)
    try:
        url = "https://stooq.com/q/l/?s=cc.f&f=sd2t2ohlcv&h&e=csv"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            lines = response.read().decode("utf-8").strip().splitlines()
            if len(lines) >= 2:
                cols = lines[1].split(",")
                # cols[6] es el precio de cierre/último (Close)
                close_price = float(cols[6])
                if close_price > 0:
                    print(f"Precio real Cacao NY (Stooq CC.F): ${close_price} USD/MT")
                    return round(close_price, 2)
    except Exception as e:
        print(f"Error Stooq: {e}")

    # Fuente 2: Respaldo Yahoo Finance
    try:
        url = "https://query2.finance.yahoo.com/v8/finance/chart/CC=F?interval=1d&range=5d"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            price = data["chart"]["result"][0]["meta"].get("regularMarketPrice")
            if price and float(price) > 0:
                print(f"Precio real Cacao NY (Yahoo CC=F): ${price} USD/MT")
                return round(float(price), 2)
    except Exception as e:
        print(f"Error Yahoo: {e}")

    return None

def save_to_supabase(precio_ny, trm):
    if precio_ny is None or trm is None:
        print("❌ Faltó un dato real, no se guardó nada.")
        return

    url = f"{SUPABASE_URL}/rest/v1/precios"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal"
    }
    payload = json.dumps({
        "precio_ny": precio_ny,
        "trm": trm
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req) as response:
            print(f"✅ Guardado en Supabase: NY=${precio_ny} | TRM=${trm}")
    except Exception as e:
        print(f"❌ Error guardando en Supabase (revisa permisos INSERT/RLS): {e}")

if __name__ == "__main__":
    trm = get_real_trm_colombia()
    cacao = get_ny_cocoa_price()
    save_to_supabase(cacao, trm)
