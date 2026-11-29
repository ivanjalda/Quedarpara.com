# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE GESTION (cada manana).

Hace las cuentas del negocio y se las manda al dueno por Telegram en un parte diario sencillo:
personas, nuevas altas, Premium e ingresos, quedadas, mensajes, pais, embudo de visitas a pagos,
y la recomendacion mas importante del dia (sacada de los otros motores).
Guarda el parte en Firebase (panel/gestion) y el historico (historia_gestion/AAAA-MM-DD).
"""
import time
from datetime import datetime, timedelta, timezone

import tg
from comun import firebase

AHORA = datetime.now(timezone.utc)
AHORA_MS = int(time.time() * 1000)
DIA = 86400000
PRECIO = 5


def contar(db):
    perf = [d.to_dict() or {} for d in db.collection("perfiles").stream()]
    k = {
        "perfiles": len(perf),
        "nuevos_24h": sum(1 for p in perf if p.get("creado", 0) > AHORA_MS - DIA),
        "nuevos_7d": sum(1 for p in perf if p.get("creado", 0) > AHORA_MS - 7 * DIA),
        "activos_7d": sum(1 for p in perf if p.get("actualizado", 0) > AHORA_MS - 7 * DIA),
        "premium": sum(1 for p in perf if p.get("premium")),
        "paises": {},
        "telegram": sum(1 for p in perf if p.get("tg")),
        "ocultos": sum(1 for p in perf if p.get("oculto")),
    }
    for p in perf:
        c = p.get("pais") or "es"
        k["paises"][c] = k["paises"].get(c, 0) + 1
    k["ingresos_mes"] = k["premium"] * PRECIO
    hoy = AHORA.strftime("%Y-%m-%d")
    k["quedadas"] = sum(1 for _ in db.collection("quedadas").where("fecha", ">=", hoy).stream())
    k["chats_24h"] = sum(1 for _ in db.collection("chats").where("actualizado", ">", AHORA_MS - DIA).stream())
    desde = (AHORA - timedelta(days=7)).strftime("%Y-%m-%d")
    emb = {"visita": 0, "abre_registro": 0, "registro": 0, "abre_premium": 0, "pago": 0}
    for e in db.collection("eventos").where("d", ">=", desde).stream():
        t = (e.to_dict() or {}).get("t")
        if t in emb:
            emb[t] += 1
    k["embudo_7d"] = emb
    return k


def bandera(c):
    """Bandera a partir del codigo de pais (es -> 🇪🇸)."""
    c = (c or "es").upper()
    return "".join(chr(0x1F1E6 + ord(x) - 65) for x in c) if len(c) == 2 and c.isalpha() else c


def flecha(a, b):
    if b is None:
        return ""
    return " (▲%d)" % (a - b) if a > b else (" (▼%d)" % (b - a) if a < b else " (=)")


def recomendacion(db, k):
    """La accion del dia mas util, a partir de los numeros y de lo que dicen los otros motores."""
    emb = k["embudo_7d"]
    if emb["visita"] >= 50 and emb["abre_registro"] / max(1, emb["visita"]) < 0.05:
        return "Pocas visitas abren el registro: el motor de psicología está probando frases nuevas en la portada."
    if k["perfiles"] >= 20 and k["premium"] == 0:
        return "Ya hay gente registrada y nadie es Premium: conviene una oferta de lanzamiento (te lo propondré antes de tocar nada de pagos)."
    for doc in ("psicologia", "mejora"):
        d = db.collection("panel").document(doc).get()
        if d.exists:
            r = (d.to_dict() or {}).get("recomendaciones") or (d.to_dict() or {}).get("ideas") or []
            if r:
                return r[0]
    return "Seguir publicando cada día en redes: es lo que más gente trae al principio."


def main():
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    k = contar(db)
    ant = db.collection("panel").document("gestion").get()
    prev = ((ant.to_dict() or {}).get("datos") or {}) if ant.exists else {}
    rec = recomendacion(db, k)
    e = k["embudo_7d"]
    parte = "\n".join([
        "📊 <b>Parte diario de RealTribu</b> · %s" % AHORA.strftime("%d/%m/%Y"),
        "",
        "👥 Personas: <b>%d</b>%s" % (k["perfiles"], flecha(k["perfiles"], prev.get("perfiles"))),
        "🆕 Nuevas: %d hoy · %d esta semana" % (k["nuevos_24h"], k["nuevos_7d"]),
        "★ Premium: <b>%d</b>%s → <b>%d €/mes</b>" % (k["premium"], flecha(k["premium"], prev.get("premium")), k["ingresos_mes"]),
        "📅 Quedadas próximas: %d · 💬 Chats activos hoy: %d" % (k["quedadas"], k["chats_24h"]),
        "🌍 Países: %s · 📲 Telegram: %d" % (" · ".join("%s %d" % (bandera(c), n) for c, n in sorted(k["paises"].items(), key=lambda x: -x[1])[:8]) or "—", k["telegram"]),
        "",
        "🔎 Últimos 7 días: %d visitas → %d abren registro → %d se registran → %d miran Premium → %d pagan" % (
            e["visita"], e["abre_registro"], e["registro"], e["abre_premium"], e["pago"]),
        "",
        "💡 <b>Hoy:</b> %s" % tg.esc(rec),
    ])
    enviado = tg.avisar_dueno(db, parte)
    resumen = "%d personas · %d Premium (%d €/mes) · %d nuevas hoy" % (k["perfiles"], k["premium"], k["ingresos_mes"], k["nuevos_24h"])
    db.collection("panel").document("gestion").set({"fecha": AHORA.isoformat(), "datos": k, "recomendacion": rec,
                                                    "resumen": resumen, "enviado_telegram": enviado})
    db.collection("historia_gestion").document(AHORA.strftime("%Y-%m-%d")).set(k)
    print(parte)


if __name__ == "__main__":
    main()
