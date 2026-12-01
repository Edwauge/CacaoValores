import os
import urllib.request
import json

# Configuración de Supabase
SUPABASE_URL = "https://anmkioskzubmpzddisl.supabase.co"
SUPABASE_KEY = "sb_publishable_9bAQgfSRr2pc32uiq_N5Nw_Rg3puS1y"

# Clave opcional de Twelve Data (respaldo)
TWELVE_DATA_API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "")

def get_real_trm_colombia():
    """Obtiene la TRM oficial de la Superintendencia Financiera de Colombia"""
    try:
        url = "https://www.datos.gov.co/resource/32sa-8pi3.json?$limit=1&$order=vigenciadesde%20DESC"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            if data and len(data) > 0 and 'valor' in data[0]:
                trm_val = float(data[0]['valor'])
                print(f"TRM oficial obtenida de datos.gov.co: ${trm_val} COP")
                return trm_val
    except Exception as e:
        print(f"Error consultando datos.gov.co: {e}")

    # Respaldo DolarApi
    try:
        url = "https://co.dolarapi.com/v1/trm"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            if 'valor' in data:
                trm_val = float(data['valor'])
                print(f"TRM obtenida de dolarapi: ${trm_val} COP")
                return trm_val
    except Exception as e:
        print(f"Error consultando dolarapi: {e}")

    return None

def get_ny_cocoa_price():
    """Obtiene el precio real del Cacao en NY (ICE Futures CC=F)"""
    # 1. Fuente principal gratuita y en vivo: ICE Cocoa Futures (CC=F)
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/CC=F?interval=1m&range=1d"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            result = data["chart"]["result"][0]
            price = result["meta"].get("regularMarketPrice")
            if price and float(price) > 0:
                price = round(float(price), 2)
                print(f"Precio real Cacao NY (ICE CC=F) obtenido: ${price} USD/MT")
                return price
    except Exception as e:
        print(f"Error consultando ICE CC=F: {e}")

    # 2. Respaldo opcional con Twelve Data si hay API Key
    if TWELVE_DATA_API_KEY:
        try:
            url = f"https://api.twelvedata.com/price?symbol=CC&apikey={TWELVE_DATA_API_KEY}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode())
                if "price" in data:
                    price = round(float(data["price"]), 2)
                    print(f"Precio Cacao NY (Twelve Data): ${price} USD/MT")
                    return price
        except Exception as e:
            print(f"Error consultando Twelve Data: {e}")

    return None

def save_to_supabase(precio_ny, trm):
    """Guarda la cotización real en Supabase"""
    if precio_ny is None or trm is None:
        print("⚠️ No se guardó en Supabase porque faltó un dato real (evitando datos falsos).")
        return

    try:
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

        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req) as response:
            print(f"✅ Cotización real guardada con éxito en Supabase: NY=${precio_ny} | TRM=${trm}")
    except Exception as e:
        print(f"❌ Error guardando en Supabase: {e}")

if __name__ == "__main__":
    trm_actual = get_real_trm_colombia()
    precio_cacao = get_ny_cocoa_price()
    save_to_supabase(precio_cacao, trm_actual)
