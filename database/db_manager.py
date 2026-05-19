from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure
from datetime import datetime
import sys, os
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser.pipeline import ejecutar_pipeline, generar_reporte_estadistico

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB = os.getenv("MONGO_DB", "indubid_analyzer")

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    client.admin.command("ping")
    db = client[MONGO_DB]
    coleccion = db["lotes"]
    print("✅ Conectado a MongoDB correctamente")
except (ServerSelectionTimeoutError, ConnectionFailure) as e:
    print(f"❌ No se pudo conectar a MongoDB: {e}")
    print("⚠️  Asegúrate de que MongoDB esté corriendo antes de iniciar el servidor.")
    client = None
    db = None
    coleccion = None

def _verificar_conexion():
    """Verifica conexión y retorna (coleccion, db) ya tipados — elimina errores Pylance."""
    if coleccion is None or db is None:
        raise RuntimeError("❌ MongoDB no está disponible. Inicia el servicio e intenta de nuevo.")
    return coleccion, db

def guardar_lotes(lotes: list):
    col, _ = _verificar_conexion()
    if not lotes:
        return 0
    lotes_limpios = ejecutar_pipeline(lotes)
    guardados = 0
    for lote in lotes_limpios:
        lote["fecha_scraping"] = datetime.now()
        resultado = col.update_one(
            {"url": lote.get("url"), "plataforma": lote.get("plataforma")},
            {"$set": lote},
            upsert=True
        )
        if resultado.upserted_id:
            guardados += 1
    print(f"✅ {guardados} lotes nuevos guardados en MongoDB")
    return guardados

def obtener_todos_lotes():
    col, _ = _verificar_conexion()
    return list(col.find({}, {"_id": 0}))

def obtener_lotes_por_plataforma(plataforma: str):
    col, _ = _verificar_conexion()
    return list(col.find({"plataforma": plataforma}, {"_id": 0}))

def obtener_lotes_por_categoria(categoria: str):
    col, _ = _verificar_conexion()
    return list(col.find({"categoria": categoria}, {"_id": 0}))

def obtener_estadisticas():
    col, _ = _verificar_conexion()
    total = col.count_documents({})
    por_plataforma = list(col.aggregate([
        {"$group": {"_id": "$plataforma", "total": {"$sum": 1}, "precio_promedio": {"$avg": "$precio_numerico"}}}
    ]))
    por_categoria = list(col.aggregate([
        {"$group": {"_id": "$categoria", "total": {"$sum": 1}}}
    ]))
    alertas = col.count_documents({"alerta": True})
    return {
        "total_lotes": total,
        "por_plataforma": por_plataforma,
        "por_categoria": por_categoria,
        "alertas_activas": alertas
    }

def obtener_reporte_completo():
    _verificar_conexion()
    lotes = obtener_todos_lotes()
    return generar_reporte_estadistico(lotes)

def limpiar_coleccion():
    col, _ = _verificar_conexion()
    col.delete_many({})
    print("🗑️ Colección limpiada")

# ── HISTÓRICO ──
def guardar_punto_historico(total: int):
    """Guarda un punto en el histórico de scraping."""
    _, database = _verificar_conexion()
    col_hist = database["historico"]
    col_hist.insert_one({
        "fecha": datetime.now(),
        "hora": datetime.now().strftime("%H:%M:%S"),
        "total": total
    })
    count = col_hist.count_documents({})
    if count > 100:
        mas_viejo = col_hist.find_one({}, sort=[("fecha", 1)])
        if mas_viejo:
            col_hist.delete_one({"_id": mas_viejo["_id"]})

def obtener_historico():
    """Devuelve el histórico de scraping guardado en MongoDB."""
    _, database = _verificar_conexion()
    col_hist = database["historico"]
    puntos = list(col_hist.find({}, {"_id": 0, "fecha": 0}).sort("fecha", 1))
    return puntos

# ── SUSCRIPTORES EMAIL ──
def guardar_suscriptor(email: str):
    """Guarda un email suscriptor. Ignora duplicados."""
    _, database = _verificar_conexion()
    database["suscriptores"].update_one(
        {"email": email},
        {"$set": {"email": email, "fecha": datetime.now()}},
        upsert=True
    )

def obtener_suscriptores() -> list[str]:
    """Devuelve lista de emails suscriptores."""
    _, database = _verificar_conexion()
    return [s["email"] for s in database["suscriptores"].find({}, {"_id": 0, "email": 1})]

def eliminar_suscriptor(email: str):
    """Elimina un suscriptor."""
    _, database = _verificar_conexion()
    database["suscriptores"].delete_one({"email": email})
