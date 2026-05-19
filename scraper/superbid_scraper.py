import asyncio
import random
import nest_asyncio
from playwright.async_api import async_playwright

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
]

def limpiar_precio(texto):
    try:
        limpio = texto.replace("$", "").replace(".", "").replace(",", "").replace("COP", "").strip()
        return int(limpio)
    except:
        return 0

async def scrapear_superbid_async():
    print("🔍 [superbid.com.co] Iniciando Playwright con anti-bloqueo...")
    lotes = []
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,
                args=["--no-sandbox","--disable-setuid-sandbox","--disable-blink-features=AutomationControlled"]
            )
            context = await browser.new_context(
                user_agent=random.choice(USER_AGENTS),
                viewport={"width": 1366, "height": 768},
                locale="es-CO",
                timezone_id="America/Bogota",
            )
            page = await context.new_page()
            await page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
            print("   ⚙️ Navegando a superbid.com.co...")
            try:
                await page.goto("https://superbid.com.co", timeout=30000, wait_until="domcontentloaded")
                await asyncio.sleep(random.uniform(2, 4))
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                await asyncio.sleep(1)
                contenido = await page.content()
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(contenido, "html.parser")
                cards = soup.find_all(
                    ["div", "article"],
                    class_=lambda x: bool(x and any(k in str(x).lower() for k in ["lot", "card", "item", "produto", "auction"]))
                )
                ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Bucaramanga", "Cartagena"]
                categorias_map = {"maquinaria": "maquinaria", "vehiculo": "vehiculos", "carro": "vehiculos",
                                  "chatarra": "chatarra", "inmueble": "inmuebles", "camion": "vehiculos"}
                for card in cards[:15]:
                    try:
                        nombre_el = card.find(["h2", "h3", "h4", "h5", "a"])
                        nombre = nombre_el.get_text(strip=True) if nombre_el else ""
                        if not nombre or len(nombre) < 5:
                            continue
                        precio_el = card.find(string=lambda t: bool(t and "$" in str(t)))
                        precio_texto = str(precio_el).strip() if precio_el else "$0"
                        precio_num = limpiar_precio(precio_texto)
                        texto = card.get_text().lower()
                        categoria = "otros"
                        for key, val in categorias_map.items():
                            if key in texto:
                                categoria = val
                                break
                        ciudad = "Colombia"
                        for c in ciudades:
                            if c in card.get_text():
                                ciudad = c
                                break
                        lotes.append({
                            "nombre": nombre,
                            "plataforma": "Superbid",
                            "categoria": categoria,
                            "precio_texto": precio_texto,
                            "precio_numerico": precio_num,
                            "precio_mercado": int(precio_num * 1.4) if precio_num > 0 else 0,
                            "ciudad": ciudad,
                            "fecha_cierre": "Por confirmar",
                            "url": "https://superbid.com.co",
                            "alerta": False
                        })
                    except:
                        continue
            except Exception as e:
                print(f"   ⚠️ Error accediendo a Superbid: {e}")
            await browser.close()
    except Exception as e:
        print(f"   ❌ Error con Playwright: {e}")
    if len(lotes) == 0:
        print("   ℹ️ Superbid bloqueó el acceso — sin lotes disponibles")
    print(f"✅ [superbid.com.co] {len(lotes)} lotes extraídos")
    return lotes

def scrapear_superbid():
    """Wrapper síncrono para el scraper async de Superbid"""
    nest_asyncio.apply()
    return asyncio.run(scrapear_superbid_async())
