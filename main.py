import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraper.subastas_scraper import scrapear_subastas_y_comercio
from scraper.superbid_scraper import scrapear_superbid
from scraper.otros_scrapers import scrapear_subastar, scrapear_activos_colombia
from database.db_manager import guardar_lotes, obtener_estadisticas
import time

def ejecutar_todos_scrapers():
    print("\n" + "="*55)
    print("  🏭 InduBid Analyzer — Iniciando scraping completo")
    print("="*55 + "\n")
    
    inicio = time.time()
    total_lotes = []
    
    try:
        lotes1 = scrapear_subastas_y_comercio()
        total_lotes.extend(lotes1)
    except Exception as e:
        print(f"❌ Error en Subastas y Comercio: {e}")
    
    try:
        lotes2 = scrapear_superbid()
        total_lotes.extend(lotes2)
    except Exception as e:
        print(f"❌ Error en Superbid: {e}")
    
    try:
        lotes3 = scrapear_subastar()
        total_lotes.extend(lotes3)
    except Exception as e:
        print(f"❌ Error en Subastar.co: {e}")
    
    try:
        lotes4 = scrapear_activos_colombia()
        total_lotes.extend(lotes4)
    except Exception as e:
        print(f"❌ Error en Activos Colombia: {e}")
    
    print(f"\n💾 Guardando {len(total_lotes)} lotes en MongoDB...")
    guardar_lotes(total_lotes)
    
    fin = time.time()
    stats = obtener_estadisticas()
    
    print("\n" + "="*55)
    print("  ✅ Scraping completado!")
    print("="*55)
    print(f"  ⏱️  Tiempo total: {fin - inicio:.1f} segundos")
    print(f"  📦 Lotes extraídos: {len(total_lotes)}")
    print(f"  💾 Lotes en MongoDB: {stats['total_lotes']}")
    print("="*55 + "\n")
    
    return total_lotes

if __name__ == "__main__":
    ejecutar_todos_scrapers()