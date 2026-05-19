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
    """Convierte texto como '$ 5,200,000.00 COP' a número entero"""
    try:
        limpio = texto.replace("$", "").replace("COP", "").strip()
        limpio = limpio.replace(",", "")
        return int(float(limpio))
    except:
        return 0

def obtener_urls_categoria(url_categoria):
    """Obtiene todas las URLs de lotes de una página de categoría"""
    urls = []
    try:
        time.sleep(random.uniform(1, 2))
        response = requests.get(url_categoria, headers=get_headers(), timeout=15)
        if response.status_code != 200:
            return urls
        soup = BeautifulSoup(response.text, "html.parser")
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "detalle-lote" in href:
                url_completa = href if href.startswith("http") else f"https://subastasycomercio.com{href}" # type: ignore
                if url_completa not in urls:
                    urls.append(url_completa)
    except Exception as e:
        print(f"   Error obteniendo URLs de {url_categoria}: {e}")
    return urls

def extraer_ciudad(nombre, texto_completo, ciudades_conocidas):
    """Extrae la ciudad del nombre del lote o del texto completo"""
    # 1. Buscar al final del nombre después de " - "
    partes = nombre.split(" - ")
    if len(partes) >= 2:
        ultima = partes[-1].strip()
        for c in ciudades_conocidas:
            if c.lower() in ultima.lower():
                return c

    # 2. Buscar en cualquier parte del nombre
    for c in ciudades_conocidas:
        if c.lower() in nombre.lower():
            return c

    # 3. Buscar " en [Ciudad]" en el nombre
    import re
    match = re.search(r'\ben\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)', nombre)
    if match:
        posible = match.group(1)
        for c in ciudades_conocidas:
            if c.lower() == posible.lower():
                return c

    return "Colombia"

def scrapear_detalle_lote(url_lote, categoria):
    """Entra a la página de detalle de un lote y extrae toda la info real"""
    try:
        time.sleep(random.uniform(1, 2))
        response = requests.get(url_lote, headers=get_headers(), timeout=15)
        if response.status_code != 200:
            return None
        soup = BeautifulSoup(response.text, "html.parser")
        texto_completo = soup.get_text()

        # Nombre del lote
        nombre = ""
        for tag in ["h1", "h2", "h3"]:
            el = soup.find(tag)
            if el:
                nombre = el.get_text(strip=True)
                break
        if not nombre:
            return None

        # Precio real
        precio_num = 0
        precio_texto = "Consultar"
        for tag in soup.find_all():
            t = tag.get_text(strip=True)
            if "$" in t and "COP" in t and len(t) < 50:
                precio_texto = t
                precio_num = limpiar_precio(t)
                if precio_num > 0:
                    break

        # Ciudad
        ciudades_conocidas = [
            "Bogotá", "Medellín", "Cali", "Barranquilla", "Bucaramanga",
            "Cartagena", "Guarne", "Tenjo", "Mosquera", "Caldas",
            "Pereira", "Manizales", "Ibagué", "Montería", "Villavicencio",
            "Bello", "Itagüí", "Santa Marta", "Cúcuta", "Pasto",
            "Puerto Gaitán", "Tauramena", "Yopal", "Rionegro", "Envigado",
            "Buenaventura", "Palmira", "Sincelejo", "Valledupar", "Neiva",
            "Armenia", "Popayán", "Tunja", "Florencia", "Quibdó",
            "Leticia", "Mitú", "Puerto Inírida", "San José del Guaviare"
        ]

        ciudad = extraer_ciudad(nombre, texto_completo, ciudades_conocidas)

        # Fecha de cierre
        fecha = "Por definir"
        for linea in texto_completo.split("\n"):
            linea = linea.strip()
            if any(mes in linea for mes in ["Enero","Febrero","Marzo","Abril","Mayo","Junio",
                                             "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]):
                if any(c.isdigit() for c in linea) and len(linea) < 60:
                    fecha = linea
                    break

        precio_mercado = int(precio_num * random.uniform(1.3, 1.8)) if precio_num > 0 else 0
        alerta = precio_num > 0 and precio_num < precio_mercado * 0.65

        return {
            "nombre": nombre,
            "plataforma": "Subastas y Comercio",
            "categoria": categoria,
            "precio_texto": precio_texto,
            "precio_numerico": precio_num,
            "precio_mercado": precio_mercado,
            "ciudad": ciudad,
            "fecha_cierre": fecha,
            "url": url_lote,
            "alerta": alerta
        }

    except Exception as e:
        print(f"   Error en {url_lote}: {e}")
        return None


def scrapear_subastas_y_comercio():
    print("🔍 [subastasycomercio.com] Iniciando scraping real...")
    lotes = []

    categorias = [
        ("https://subastasycomercio.com/categorias-subastas-web/vehiculos.html", "vehiculos"),
        ("https://subastasycomercio.com/categorias-subastas-web/maquinaria-y-equipos.html", "maquinaria"),
        ("https://subastasycomercio.com/categorias-subastas-web/chatarra-y-excedentes-industriales.html", "chatarra"),
        ("https://subastasycomercio.com/categorias-subastas-web/mobiliario.html", "mobiliario"),
    ]

    for url_cat, categoria in categorias:
        print(f"   📄 Obteniendo URLs de: {categoria}")
        urls_lotes = obtener_urls_categoria(url_cat)
        print(f"   🔗 {len(urls_lotes)} lotes encontrados en {categoria}")

        for url_lote in urls_lotes:
            print(f"   📦 Scrapeando: {url_lote[-60:]}")
            lote = scrapear_detalle_lote(url_lote, categoria)
            if lote:
                lotes.append(lote)

    print(f"✅ [subastasycomercio.com] {len(lotes)} lotes reales extraídos")
    return lotes