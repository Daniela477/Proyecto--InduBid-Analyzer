from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import sys, os, asyncio
from functools import partial

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import (
    obtener_todos_lotes, obtener_estadisticas,
    guardar_suscriptor, obtener_suscriptores,
    eliminar_suscriptor as db_eliminar_suscriptor,
    obtener_historico
)
from main import ejecutar_todos_scrapers
from notificaciones.email_service import enviar_alerta_email

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class EmailBody(BaseModel):
    email: str

app = FastAPI(title="InduBid Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND = os.path.join(BASE_DIR, "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

async def run_sync(func, *args):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, func if not args else partial(func, *args))

@app.get("/")
async def root():
    index_path = os.path.join(FRONTEND, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/lotes")
async def get_lotes():
    return await run_sync(obtener_todos_lotes)

@app.get("/estadisticas")
async def get_estadisticas():
    return await run_sync(obtener_estadisticas)

@app.get("/alertas")
async def get_alertas():
    lotes = await run_sync(obtener_todos_lotes)
    return [l for l in lotes if l.get("alerta") == True]

@app.get("/historico")
async def get_historico():
    return await run_sync(obtener_historico)

@app.post("/suscriptores")
async def suscribir_email(body: EmailBody):
    email = body.email.strip().lower()
    if not email or "@" not in email:
        return {"ok": False, "error": "Email invalido"}
    await run_sync(guardar_suscriptor, email)
    return {"ok": True, "email": email}

@app.get("/suscriptores")
async def listar_suscriptores():
    lista = await run_sync(obtener_suscriptores)
    return {"suscriptores": lista}

@app.delete("/suscriptores")
async def eliminar_suscriptor_endpoint(body: EmailBody):
    await run_sync(db_eliminar_suscriptor, body.email.strip().lower())
    return {"ok": True}

class ChatBody(BaseModel):
    mensaje: str

@app.post("/chat")
async def chat(body: ChatBody):
    import httpx
    from dotenv import load_dotenv
    load_dotenv(os.path.join(BASE_DIR, ".env"))
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        return {"respuesta": "❌ GROQ_API_KEY no configurada."}

    # Contexto: traer algunos lotes con alerta para que la IA los conozca
    try:
        lotes = await run_sync(obtener_todos_lotes)
        alertas = [l for l in lotes if l.get("alerta")][:10]
        resumen = "\n".join([
            f"- {l.get('nombre','?')} | {l.get('plataforma','?')} | Precio: ${l.get('precio_numerico',0):,} | Descuento: {l.get('descuento_pct',0):.1f}%"
            for l in alertas
        ]) or "Sin alertas activas."
    except:
        resumen = "No se pudo obtener datos de lotes."

    system_prompt = f"""Eres un asistente experto en subastas industriales en Colombia. 
Ayudas a analizar lotes, precios y oportunidades de compra en plataformas como Subastas y Comercio, Superbid, Subastar.co y Activos Colombia.
Responde siempre en español, de forma clara y concisa.

Lotes con alerta de precio actualmente:
{resumen}"""

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": body.mensaje}
                    ],
                    "max_tokens": 500,
                    "temperature": 0.7
                }
            )
            data = resp.json()
            if "choices" not in data:
                return {"respuesta": f"❌ Error de Groq: {data.get('error', {}).get('message', str(data))}"}
            respuesta = data["choices"][0]["message"]["content"]
            return {"respuesta": respuesta}
    except Exception as e:
        return {"respuesta": f"❌ Error al conectar con Groq: {str(e)}"}

@app.post("/scrape")
async def ejecutar_scrape():
    try:
        lotes = await run_sync(ejecutar_todos_scrapers)
        stats = await run_sync(obtener_estadisticas)
        alertas = [l for l in await run_sync(obtener_todos_lotes) if l.get("alerta") == True]
        suscriptores = await run_sync(obtener_suscriptores)
        email_result = {"enviados": 0}
        if alertas and suscriptores:
            email_result = await enviar_alerta_email(suscriptores, alertas)
        return {
            "status": "exitoso",
            "lotes_extraidos": len(lotes),
            "total_en_db": stats["total_lotes"],
            "alertas_encontradas": len(alertas),
            "email": email_result
        }
    except Exception as e:
        return {"status": "error", "mensaje": str(e)}
        