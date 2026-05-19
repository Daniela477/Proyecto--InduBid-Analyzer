import os
import httpx
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

RESEND_API_KEY = os.getenv("RESEND_API_KEY")
FROM_EMAIL = "InduBid Analyzer <onboarding@resend.dev>"


def _fmt(n):
    if not n:
        return "—"
    return f"${int(n):,}".replace(",", ".")


def _construir_html(alertas: list) -> str:
    filas = ""
    for a in alertas[:20]:
        nombre = (a.get("nombre") or "")[:55]
        plataforma = a.get("plataforma", "—")
        precio = _fmt(a.get("precio_numerico", 0))
        mercado = _fmt(a.get("precio_mercado", 0))
        descuento = a.get("descuento_pct", 0)
        url = a.get("url", "#")
        filas += f"""
        <tr>
          <td style="padding:10px 12px;border-bottom:1px solid #1e2333;font-size:13px">{nombre}</td>
          <td style="padding:10px 12px;border-bottom:1px solid #1e2333;font-size:13px;color:#3b82f6">{plataforma}</td>
          <td style="padding:10px 12px;border-bottom:1px solid #1e2333;font-size:13px;color:#10b981;font-weight:700">{precio}</td>
          <td style="padding:10px 12px;border-bottom:1px solid #1e2333;font-size:13px;color:#9ca3af">{mercado}</td>
          <td style="padding:10px 12px;border-bottom:1px solid #1e2333;font-size:13px;color:#f0c040;font-weight:700">{descuento:.1f}%</td>
          <td style="padding:10px 12px;border-bottom:1px solid #1e2333;font-size:13px">
            <a href="{url}" style="color:#6366f1;text-decoration:none">Ver lote →</a>
          </td>
        </tr>"""

    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    return f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#07080d;font-family:'Segoe UI',Arial,sans-serif">
  <div style="max-width:700px;margin:0 auto;padding:32px 16px">

    <!-- Header -->
    <div style="background:#0d0f18;border:1px solid #1e2333;border-radius:14px;padding:28px 32px;margin-bottom:20px;text-align:center">
      <div style="font-size:32px;margin-bottom:8px">🏭</div>
      <h1 style="margin:0;font-size:22px;font-weight:800;color:#f0c040">InduBid Analyzer</h1>
      <p style="margin:6px 0 0;color:#6b7280;font-size:13px">Alerta de oportunidades · {fecha}</p>
    </div>

    <!-- Resumen -->
    <div style="background:#0d0f18;border:1px solid #1e2333;border-radius:14px;padding:20px 32px;margin-bottom:20px">
      <p style="margin:0;color:#e8eaf0;font-size:15px">
        Se detectaron <strong style="color:#f0c040">{len(alertas)} lote{"s" if len(alertas)!=1 else ""}</strong>
        con precio por debajo del valor de mercado en el último scraping.
      </p>
    </div>

    <!-- Tabla -->
    <div style="background:#0d0f18;border:1px solid #1e2333;border-radius:14px;overflow:hidden;margin-bottom:20px">
      <div style="padding:16px 24px;border-bottom:1px solid #1e2333">
        <span style="font-size:12px;color:#6b7280;text-transform:uppercase;letter-spacing:.1em;font-weight:600">🔔 Lotes con Alerta de Precio</span>
      </div>
      <table style="width:100%;border-collapse:collapse">
        <thead>
          <tr style="background:#12151f">
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.08em">Lote</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.08em">Plataforma</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.08em">Precio Base</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.08em">Precio Mercado</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.08em">Descuento</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.08em">Link</th>
          </tr>
        </thead>
        <tbody style="color:#e8eaf0">
          {filas}
        </tbody>
      </table>
    </div>

    <!-- Footer -->
    <div style="text-align:center;padding:16px">
      <p style="margin:0;font-size:12px;color:#4b5563">
        InduBid Analyzer · Sistema de Inteligencia de Subastas Industriales Colombia<br>
        <span style="color:#374151">Recibes este email porque te suscribiste a las alertas de precio.</span>
      </p>
    </div>

  </div>
</body>
</html>"""


async def enviar_alerta_email(destinatarios: list[str], alertas: list) -> dict:
    """Envía email de alerta a todos los suscriptores via Resend."""
    if not RESEND_API_KEY:
        return {"ok": False, "error": "RESEND_API_KEY no configurada"}
    if not destinatarios:
        return {"ok": True, "enviados": 0, "msg": "Sin suscriptores"}
    if not alertas:
        return {"ok": True, "enviados": 0, "msg": "Sin alertas que enviar"}

    html = _construir_html(alertas)
    count = len(alertas)
    subject = f"🔔 InduBid: {count} lote{'s' if count != 1 else ''} con alerta de precio"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {RESEND_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "from": FROM_EMAIL,
                    "to": destinatarios,
                    "subject": subject,
                    "html": html
                }
            )
            data = resp.json()
            if resp.status_code == 200:
                return {"ok": True, "enviados": len(destinatarios), "id": data.get("id")}
            else:
                return {"ok": False, "error": data.get("message", str(data))}
    except Exception as e:
        return {"ok": False, "error": str(e)}
