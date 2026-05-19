import pandas as pd
import re
from datetime import datetime

def limpiar_nombre(nombre: str) -> str:
    """Limpia y normaliza el nombre del lote"""
    if not nombre or not isinstance(nombre, str):
        return "Sin nombre"
    # Eliminar espacios extra
    nombre = re.sub(r'\s+', ' ', nombre).strip()
    # Capitalizar primera letra
    return nombre[:200]  # máximo 200 caracteres

def limpiar_precio(precio) -> int:
    """Normaliza el precio a entero"""
    if not precio:
        return 0
    try:
        if isinstance(precio, str):
            precio = re.sub(r'[^\d.]', '', precio)
            return int(float(precio)) if precio else 0
        return int(precio)
    except:
        return 0

def limpiar_ciudad(ciudad: str) -> str:
    """Normaliza nombres de ciudades"""
    if not ciudad or not isinstance(ciudad, str):
        return "Colombia"
    
    # Mapa de correcciones
    correcciones = {
        'bogota': 'Bogotá', 'bogotá': 'Bogotá',
        'medellin': 'Medellín', 'medellín': 'Medellín',
        'barranquilla': 'Barranquilla',
        'cali': 'Cali',
        'bucaramanga': 'Bucaramanga',
        'cartagena': 'Cartagena',
        'pereira': 'Pereira',
        'manizales': 'Manizales',
        'cucuta': 'Cúcuta', 'cúcuta': 'Cúcuta',
        'santa marta': 'Santa Marta',
        'villavicencio': 'Villavicencio',
        'ibague': 'Ibagué', 'ibagué': 'Ibagué',
        'monteria': 'Montería', 'montería': 'Montería',
        'guarne': 'Guarne',
        'mosquera': 'Mosquera',
        'tenjo': 'Tenjo',
        'rionegro': 'Rionegro',
        'envigado': 'Envigado',
        'bello': 'Bello',
        'itagüi': 'Itagüí',
        'colombia': 'Colombia',
    }
    
    ciudad_lower = ciudad.lower().strip()
    return correcciones.get(ciudad_lower, ciudad.strip().title())

def limpiar_categoria(categoria: str) -> str:
    """Normaliza categorías"""
    if not categoria or not isinstance(categoria, str):
        return "otros"
    
    cats_validas = ['vehiculos', 'maquinaria', 'chatarra', 'mobiliario', 'ganado', 'inmuebles', 'otros']
    cat_lower = categoria.lower().strip()
    
    # Mapeo de sinónimos
    if 'vehic' in cat_lower or 'carro' in cat_lower or 'moto' in cat_lower:
        return 'vehiculos'
    if 'maquin' in cat_lower or 'equipo' in cat_lower or 'industrial' in cat_lower:
        return 'maquinaria'
    if 'chatarra' in cat_lower or 'excedente' in cat_lower:
        return 'chatarra'
    if 'mobili' in cat_lower or 'mueble' in cat_lower or 'oficina' in cat_lower:
        return 'mobiliario'
    if 'ganado' in cat_lower or 'bovino' in cat_lower or 'animal' in cat_lower:
        return 'ganado'
    if 'inmueble' in cat_lower or 'predio' in cat_lower or 'propiedad' in cat_lower:
        return 'inmuebles'
    
    return cat_lower if cat_lower in cats_validas else 'otros'

def limpiar_fecha(fecha: str) -> str:
    """Normaliza fechas"""
    if not fecha or not isinstance(fecha, str):
        return "Por definir"
    fecha = fecha.strip()
    if len(fecha) < 3:
        return "Por definir"
    return fecha[:60]

def calcular_oportunidad(precio_base: int, precio_mercado: int) -> dict:
    """Calcula métricas de oportunidad de inversión"""
    if precio_base <= 0 or precio_mercado <= 0:
        return {
            "descuento_pct": 0,
            "ahorro_cop": 0,
            "score_oportunidad": 0,
            "clasificacion": "sin_precio"
        }
    
    descuento_pct = ((precio_mercado - precio_base) / precio_mercado) * 100
    ahorro_cop = precio_mercado - precio_base
    
    # Score de oportunidad 0-100
    if descuento_pct >= 50:
        score = 95
        clasificacion = "excelente"
    elif descuento_pct >= 35:
        score = 80
        clasificacion = "muy_buena"
    elif descuento_pct >= 20:
        score = 60
        clasificacion = "buena"
    elif descuento_pct >= 10:
        score = 40
        clasificacion = "regular"
    else:
        score = 20
        clasificacion = "baja"
    
    return {
        "descuento_pct": round(descuento_pct, 1),
        "ahorro_cop": ahorro_cop,
        "score_oportunidad": score,
        "clasificacion": clasificacion
    }

def ejecutar_pipeline(lotes: list) -> list:
    """
    Pipeline principal de limpieza y normalización con Pandas.
    Lab 6 — Pipeline de Datos: Limpieza y Almacenamiento
    """
    if not lotes:
        return []
    
    print(f"🔧 [Pipeline Pandas] Procesando {len(lotes)} lotes...")
    
    # Crear DataFrame
    df = pd.DataFrame(lotes)
    
    print(f"   📊 Columnas encontradas: {list(df.columns)}")
    print(f"   📦 Lotes antes de limpieza: {len(df)}")
    
    # ── 1. Limpiar nombres ──
    df['nombre'] = df['nombre'].fillna('').apply(limpiar_nombre)
    
    # ── 2. Eliminar lotes sin nombre válido ──
    df = df[df['nombre'].str.len() > 3]
    
    # ── 3. Limpiar precios ──
    df['precio_numerico'] = df['precio_numerico'].fillna(0).apply(limpiar_precio)
    df['precio_mercado'] = df['precio_mercado'].fillna(0).apply(limpiar_precio)
    
    # ── 4. Eliminar precios negativos ──
    df = df[df['precio_numerico'] >= 0]
    df = df[df['precio_mercado'] >= 0]
    
    # ── 5. Corregir precio_mercado si es menor que precio_base ──
    mask = (df['precio_mercado'] > 0) & (df['precio_mercado'] < df['precio_numerico'])
    df.loc[mask, 'precio_mercado'] = df.loc[mask, 'precio_numerico'] * 1.4
    
    # ── 6. Normalizar ciudades ──
    df['ciudad'] = df['ciudad'].fillna('Colombia').apply(limpiar_ciudad)
    
    # ── 7. Normalizar categorías ──
    df['categoria'] = df['categoria'].fillna('otros').apply(limpiar_categoria)
    
    # ── 8. Limpiar fechas ──
    df['fecha_cierre'] = df['fecha_cierre'].fillna('Por definir').apply(limpiar_fecha)
    
    # ── 9. Limpiar URLs ──
    df['url'] = df['url'].fillna('').str.strip()
    
    # ── 10. Limpiar plataforma ──
    df['plataforma'] = df['plataforma'].fillna('Desconocida').str.strip()
    
    # ── 11. Calcular métricas de oportunidad ──
    oportunidades = df.apply(
        lambda row: calcular_oportunidad(row['precio_numerico'], row['precio_mercado']),
        axis=1
    )
    df['descuento_pct'] = oportunidades.apply(lambda x: x['descuento_pct'])
    df['ahorro_cop'] = oportunidades.apply(lambda x: x['ahorro_cop'])
    df['score_oportunidad'] = oportunidades.apply(lambda x: x['score_oportunidad'])
    df['clasificacion_oportunidad'] = oportunidades.apply(lambda x: x['clasificacion'])
    
    # ── 12. Recalcular alerta basada en datos limpios ──
    df['alerta'] = (df['precio_numerico'] > 0) & (df['descuento_pct'] >= 30)
    
    # ── 13. Agregar timestamp de procesamiento ──
    df['fecha_procesamiento'] = datetime.now().isoformat()
    
    # ── 14. Eliminar duplicados por URL ──
    antes = len(df)
    df = df.drop_duplicates(subset=['url'], keep='last')
    duplicados = antes - len(df)
    if duplicados > 0:
        print(f"   🗑️ {duplicados} duplicados eliminados")
    
    print(f"   ✅ Lotes después de limpieza: {len(df)}")
    print(f"   💰 Lotes con precio: {len(df[df['precio_numerico'] > 0])}")
    print(f"   🔔 Alertas detectadas: {len(df[df['alerta'] == True])}")
    print(f"   🏆 Oportunidades excelentes: {len(df[df['clasificacion_oportunidad'] == 'excelente'])}")
    
    # Estadísticas del pipeline
    if len(df[df['precio_numerico'] > 0]) > 0:
        precio_min = df[df['precio_numerico'] > 0]['precio_numerico'].min()
        precio_max = df['precio_numerico'].max()
        precio_prom = df[df['precio_numerico'] > 0]['precio_numerico'].mean()
        print(f"   📈 Precio mín: ${precio_min:,.0f} | máx: ${precio_max:,.0f} | prom: ${precio_prom:,.0f}")
    
    # Convertir de vuelta a lista de dicts
    lotes_limpios = df.to_dict('records')
    
    # Convertir tipos numpy a Python nativo
    for lote in lotes_limpios:
        for key, val in lote.items():
            if hasattr(val, 'item'):
                lote[key] = val.item()
            elif pd.isna(val) if not isinstance(val, (list, dict)) else False:
                lote[key] = None
    
    print(f"✅ [Pipeline Pandas] Completado — {len(lotes_limpios)} lotes procesados")
    return lotes_limpios

def generar_reporte_estadistico(lotes: list) -> dict:
    """Genera estadísticas completas para el reporte"""
    if not lotes:
        return {}
    
    df = pd.DataFrame(lotes)
    df_precio = df[df['precio_numerico'] > 0]
    
    reporte = {
        "fecha_generacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_lotes": len(df),
        "lotes_con_precio": len(df_precio),
        "lotes_sin_precio": len(df) - len(df_precio),
        "alertas_activas": len(df[df['alerta'] == True]) if 'alerta' in df.columns else 0,
        "precio_promedio": int(df_precio['precio_numerico'].mean()) if len(df_precio) > 0 else 0,
        "precio_minimo": int(df_precio['precio_numerico'].min()) if len(df_precio) > 0 else 0,
        "precio_maximo": int(df_precio['precio_numerico'].max()) if len(df_precio) > 0 else 0,
        "por_plataforma": df.groupby('plataforma').size().to_dict(),
        "por_categoria": df.groupby('categoria').size().to_dict(),
        "por_ciudad": df.groupby('ciudad').size().sort_values(ascending=False).head(10).to_dict(),
        "top_oportunidades": []
    }
    
    # Top 5 mejores oportunidades
    if 'score_oportunidad' in df.columns:
        top = df[df['precio_numerico'] > 0].nlargest(5, 'score_oportunidad')
        reporte["top_oportunidades"] = top[['nombre','plataforma','precio_numerico','precio_mercado','descuento_pct','score_oportunidad']].to_dict('records')
    
    return reporte