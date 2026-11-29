# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE RELACIONES (cada tarde).

Ayuda a que la gente quede de verdad, con avisos personales por Telegram (solo a quien lo conecto):
- "Gente nueva para ti": personas que se han apuntado hoy cerca (o en tu ciudad) y comparten tus planes.
- Recordatorio de las quedadas a las que vas manana.
- Si alguien lleva una semana sin entrar, un empujon amable con el plan destacado del dia (maximo uno por semana).
Deja un informe en Firebase (panel/relaciones).
"""
import json
import math
import time
import unicodedata
from datetime import datetime, timedelta, timezone

import tg
from comun import PLANES, firebase

AHORA = datetime.now(timezone.utc)
AHORA_MS = int(time.time() * 1000)
DIA = 86400000
TX = {
    "es": {"nuevos": "🔥 <b>%d %s</b> cerca de ti quiere%s quedar para <b>%s</b>.\n%s\n¿Les escribes?",
           "persona": "persona nueva", "personas": "personas nuevas",
           "manana": "📅 <b>Mañana tienes plan:</b> %s a las %s en %s (%s). ¡Te esperan!",
           "vuelve": "👋 Hoy destaca <b>%s</b> en RealTribu. Hay gente cerca con ganas de quedar. ¿Te apuntas?",
           "boton": "Ver en RealTribu"},
    "en": {"nuevos": "🔥 <b>%d %s</b> near you want%s to meet for <b>%s</b>.\n%s\nWhy not say hi?",
           "persona": "new person", "personas": "new people",
           "manana": "📅 <b>You have plans tomorrow:</b> %s at %s in %s (%s). See you there!",
           "vuelve": "👋 Today's trending plan on RealTribu is <b>%s</b>. People nearby want to meet. Join in?",
           "boton": "Open RealTribu"},
}


def norm(t):
    return unicodedata.normalize("NFD", (t or "").lower().strip()).encode("ascii", "ignore").decode()


def km(a, b):
    if not a or not b:
        return None
    r = math.pi / 180
    x = math.sin((b["lat"] - a["lat"]) * r / 2) ** 2 + math.cos(a["lat"] * r) * math.cos(b["lat"] * r) * math.sin((b["lon"] - a["lon"]) * r / 2) ** 2
    return 6371 * 2 * math.atan2(math.sqrt(x), math.sqrt(1 - x))


def cerca(a, b):
    if (a.get("pais") or "es") != (b.get("pais") or "es"):
        return False
    d = km(a.get("geo"), b.get("geo"))
    if d is not None:
        return d <= 50
    return norm(a.get("ciudad")) and norm(a.get("ciudad")) == norm(b.get("ciudad"))


def nombre_plan(pid, lang):
    p = PLANES.get(pid)
    return (p["nom"] if lang == "es" else p["en"]) if p else pid


def main():
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    if not tg.token():
        db.collection("panel").document("relaciones").set({"fecha": AHORA.isoformat(), "resumen": "Esperando el bot de Telegram"})
        print("Falta TELEGRAM_TOKEN: sin avisos hoy.")
        return
    perf = {}
    for d in db.collection("perfiles").stream():
        x = d.to_dict() or {}
        if x.get("nick") and x.get("planes") and not x.get("oculto"):
            perf[d.id] = x
    vinc = tg.vinculados(db)
    nuevos = {u: p for u, p in perf.items() if p.get("creado", 0) > AHORA_MS - DIA}
    try:
        with open("destacados.json", encoding="utf-8") as f:
            destacado = (json.load(f).get("planes") or [None])[0]
    except Exception:
        destacado = None
    manana = (AHORA + timedelta(days=1)).strftime("%Y-%m-%d")
    quedadas = [q.to_dict() or {} for q in db.collection("quedadas").where("fecha", "==", manana).stream()]
    n_nuevos = n_man = n_vuelve = 0
    for uid, t in vinc.items():
        yo = perf.get(uid)
        lang = "en" if t.get("lang") == "en" else "es"
        T = TX[lang]
        cambios = {}
        # 1) gente nueva compatible
        if yo and t.get("ult_nuevos", 0) < AHORA_MS - 20 * 3600000:
            comunes = {}
            for u2, p2 in nuevos.items():
                if u2 == uid or not cerca(yo, p2):
                    continue
                for pl in set(yo["planes"]) & set(p2.get("planes") or []):
                    comunes.setdefault(pl, []).append(p2.get("nick", ""))
            if comunes:
                pl, gente = max(comunes.items(), key=lambda x: len(x[1]))
                n = len(gente)
                lista = ", ".join(tg.esc(g) for g in gente[:4])
                txt = T["nuevos"] % (n, T["persona"] if n == 1 else T["personas"], "" if n == 1 else ("n" if lang == "es" else ""),
                                     tg.esc(nombre_plan(pl, lang)), lista)
                if n == 1:
                    txt = txt.replace("want to meet", "wants to meet").replace("¿Les escribes?", "¿Le escribes?")
                if tg.enviar(t["chat"], txt, T["boton"], tg.WEB + "#plan-" + pl):
                    cambios["ult_nuevos"] = AHORA_MS
                    n_nuevos += 1
        # 2) recordatorio de quedadas de manana
        for q in quedadas:
            if uid in (q.get("apuntados") or []):
                if tg.enviar(t["chat"], T["manana"] % (tg.esc(nombre_plan(q.get("plan"), lang)), tg.esc(q.get("hora", "")),
                                                       tg.esc(q.get("lugar", "")), tg.esc(q.get("ciudad", ""))), T["boton"]):
                    n_man += 1
        # 3) empujon semanal si lleva 7 dias sin entrar
        if yo and destacado and yo.get("actualizado", 0) < AHORA_MS - 7 * DIA and t.get("ult_vuelve", 0) < AHORA_MS - 7 * DIA:
            if tg.enviar(t["chat"], T["vuelve"] % tg.esc(nombre_plan(destacado, lang)), T["boton"]):
                cambios["ult_vuelve"] = AHORA_MS
                n_vuelve += 1
        if cambios:
            db.collection("telegram").document(uid).set(cambios, merge=True)
    resumen = "%d avisos de gente nueva compatible · %d recordatorios de quedadas · %d empujones semanales" % (n_nuevos, n_man, n_vuelve)
    db.collection("panel").document("relaciones").set({"fecha": AHORA.isoformat(), "resumen": resumen})
    print(resumen)


if __name__ == "__main__":
    main()
