import requests
from bs4 import BeautifulSoup
import time
import random
from fake_useragent import UserAgent

ua = UserAgent()

def get_headers():
    return {
        "User-Agent": ua.random,
        "Accept-Language": "es-CO,es;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Referer": "https://www.google.com"
    }

def limpiar_precio(texto):
    try:
        limpio = texto.replace("$", "").replace("COP", "").strip()
        limpio = limpio.replace(",", "")
        return int(float(limpio))
    except:
        return 0

# ─────────────────────────────────────────
# SCRAPER 3: Subastar.com.co (Ganado)
# ─────────────────────────────────────────
def scrapear_subastar():
    print("🔍 [subastar.com.co] Iniciando scraping...")
    lotes = []
    try:
        time.sleep(random.uniform(1, 2))
        response = requests.get("https://subastar.com.co/eventos-y-subastas/", headers=get_headers(), timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            article = soup.find("article")
            if article:
                texto = article.get_text(separator="\n")
                lineas = [l.strip() for l in texto.split("\n") if l.strip()]
                meses = ["enero","febrero","marzo","abril","mayo","junio",
                         "julio","agosto","septiembre","octubre","noviembre","diciembre"]
                i = 0
                while i < len(lineas):
                    linea = lineas[i]
                    if any(m in linea.lower() for m in meses) and any(c.isdigit() for c in linea):
                        fecha = linea
                        if i + 1 < len(lineas):
                            nombre = lineas[i + 1]
                            if len(nombre) > 5:
                                lotes.append({
                                    "nombre": nombre,
                                    "plataforma": "Subastar.co",
                                    "categoria": "ganado",
                                    "precio_texto": "Consultar en subasta",
                                    "precio_numerico": 0,
                                    "precio_mercado": 0,
                                    "ciudad": "Colombia",
                                    "fecha_cierre": fecha,
                                    "url": "https://subastar.com.co/eventos-y-subastas/",
                                    "alerta": False
                                })
                        i += 2
                        continue
                    i += 1
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
    print(f"✅ [subastar.com.co] {len(lotes)} lotes extraídos")
    return lotes


# ─────────────────────────────────────────
# SCRAPER 4: Activos por Colombia
# ─────────────────────────────────────────
def scrapear_activos_colombia():
    print("🔍 [activosporcolombia.com] Iniciando scraping...")
    lotes = []
    urls = [
        "https://activosporcolombia.com/es/inmuebles/venta",
        "https://activosporcolombia.com/es/inmuebles/arriendo",
        "https://activosporcolombia.com/es",
    ]
    ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena",
                "Bucaramanga", "Pereira", "Manizales", "Santa Marta", "Cúcuta"]

    for url in urls:
        try:
            time.sleep(random.uniform(1, 2))
            response = requests.get(url, headers=get_headers(), timeout=15)
            if response.status_code != 200:
                continue
            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.find_all(
                ["div", "article", "li"],
                class_=lambda x: bool(x and any(k in str(x).lower() for k in
                    ["property", "card", "listing", "inmueble", "propert", "item"]))
            )
            if not cards:
                cards = soup.find_all(
                    "div",
                    class_=lambda x: bool(x and "col" in str(x).lower())
                )
            for card in cards[:15]:
                try:
                    nombre_el = (card.find("h2") or card.find("h3") or
                                 card.find("h4") or card.find("h5"))
                    if not nombre_el:
                        continue
                    nombre = nombre_el.get_text(strip=True)
                    if not nombre or len(nombre) < 5:
                        continue
                    precio_num = 0
                    precio_texto = "Consultar"
                    for tag in card.find_all(["span", "p", "div", "strong"]):
                        t = tag.get_text(strip=True)
                        if "$" in t and any(c.isdigit() for c in t) and len(t) < 30:
                            precio_texto = t
                            precio_num = limpiar_precio(t)
                            if precio_num > 0:
                                break
                    link = card.find("a", href=True)
                    url_lote = str(link["href"]) if link else url  # ← fix AttributeValueList
                    if url_lote and not url_lote.startswith("http"):
                        url_lote = "https://activosporcolombia.com" + url_lote
                    ciudad = "Colombia"
                    texto = card.get_text()
                    for c in ciudades:
                        if c in texto:
                            ciudad = c
                            break
                    if any(l["nombre"] == nombre for l in lotes):
                        continue
                    precio_mercado = int(precio_num * 1.3) if precio_num > 0 else 0
                    alerta = precio_num > 0 and precio_num < precio_mercado * 0.8
                    lotes.append({
                        "nombre": nombre,
                        "plataforma": "Activos Colombia",
                        "categoria": "inmuebles",
                        "precio_texto": precio_texto,
                        "precio_numerico": precio_num,
                        "precio_mercado": precio_mercado,
                        "ciudad": ciudad,
                        "fecha_cierre": "Por confirmar",
                        "url": url_lote,
                        "alerta": alerta
                    })
                except:
                    continue
        except Exception as e:
            print(f"   ⚠️ Error en {url}: {e}")
            continue
    print(f"✅ [activosporcolombia.com] {len(lotes)} lotes extraídos")
    return lotes
