# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE REDES CON VETO (cada hora).

Regla del dueno: las publicaciones salen solas despues de pasar la revision, pero antes le llega a su
Telegram un aviso con la imagen, el texto y un boton «🚫 No publicar». Si no lo pulsa en 2 horas, se publica.

Cada hora:
1. Toma la publicacion del dia (publicaciones/ultima.json: imagen, video y textos ES/EN que hace la mejora diaria).
2. La pasa por el motor de calidad (revisor.py). Si falla, no se avisa ni se publica.
3. Si aun no se aviso, manda al dueno por @RealTribuBot la imagen con el texto y el boton «🚫 No publicar».
   (El boton lo recoge telegram.py, el unico que lee los mensajes del bot.)
4. Pasadas 2 horas sin veto, publica en cada red que tenga su clave en GitHub (Facebook, Instagram, Pinterest).
   Las redes sin clave se saltan en silencio: hoy no hay ninguna, asi que el motor funciona «en seco».
Estado en Firebase: sistema/redes (avisos, vetos y publicaciones por fecha). Informe: panel/redes.
"""
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import tg

AHORA = time.time()
ESPERA = 2 * 3600
WEB = "https://realtribu.com/"
GRAPH = "https://graph.facebook.com/v21.0/"


def post(url, datos):
    cuerpo = urllib.parse.urlencode(datos).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=cuerpo), timeout=60) as r:
        return json.loads(r.read().decode())


def publicar_facebook(p):
    page, token = os.environ.get("META_PAGE_ID", ""), os.environ.get("META_PAGE_TOKEN", "")
    if not (page and token):
        return None
    r = post(GRAPH + page + "/photos", {"url": WEB + p["imagen_en"], "caption": p["en"] + "\n\n" + p["es"], "access_token": token})
    return "facebook:" + str(r.get("post_id") or r.get("id"))


def publicar_instagram(p):
    ig, token = os.environ.get("META_IG_USER_ID", ""), os.environ.get("META_PAGE_TOKEN", "")
    if not (ig and token):
        return None
    c = post(GRAPH + ig + "/media", {"image_url": WEB + p["imagen_en"], "caption": p["en"], "access_token": token})
    r = post(GRAPH + ig + "/media_publish", {"creation_id": c["id"], "access_token": token})
    return "instagram:" + str(r.get("id"))


def publicar_pinterest(p):
    token, tablero = os.environ.get("PINTEREST_TOKEN", ""), os.environ.get("PINTEREST_BOARD_ID", "")
    if not (token and tablero):
        return None
    datos = json.dumps({"board_id": tablero, "title": (p.get("pinterest") or {}).get("en", "")[:100],
                        "description": p["en"][:500], "link": p.get("enlace_en", WEB),
                        "media_source": {"source_type": "image_url", "url": WEB + p["imagen_en"]}}).encode()
    req = urllib.request.Request("https://api.pinterest.com/v5/pins", data=datos,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return "pinterest:" + str(json.loads(r.read().decode()).get("id"))


REDES = [("Facebook", publicar_facebook), ("Instagram", publicar_instagram), ("Pinterest", publicar_pinterest)]


def aviso(p):
    return ("📣 <b>RealTribu · publicación de hoy</b> (%s)\n\n%s\n\n"
            "✅ Ha pasado la revisión automática.\n⏰ Si no pulsas «🚫 No publicar», sale en 2 horas en las redes conectadas."
            % (tg.esc(p.get("plan_nombre", "")), tg.esc(p.get("es", "")[:700])))


def main():
    from comun import firebase
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    db = firebase()
    try:
        p = json.load(open("publicaciones/ultima.json", encoding="utf-8"))
    except Exception:
        print("No hay publicación del día todavía.")
        return
    fecha = p.get("fecha", "")
    import revisor
    fallos = []
    revisor.revisar_publicacion(fallos)
    if fallos:
        print("La publicación no pasa la revisión:", fallos[:5])
        if db is not None:
            db.collection("panel").document("redes").set({"fecha": datetime.now(timezone.utc).isoformat(),
                                                          "resumen": "⛔ La publicación de %s no pasa la revisión" % fecha, "fallos": fallos[:10]})
        return
    if db is None:
        print("En seco (sin Firebase): la publicación de %s pasa la revisión." % fecha)
        return
    ref = db.collection("sistema").document("redes")
    est = (ref.get().to_dict() or {}) if ref.get().exists else {}
    dia = est.get(fecha) or {}
    hecho = ""
    conectadas = [n for n, f in REDES if f.__name__ and (
        (n == "Facebook" and os.environ.get("META_PAGE_ID") and os.environ.get("META_PAGE_TOKEN")) or
        (n == "Instagram" and os.environ.get("META_IG_USER_ID") and os.environ.get("META_PAGE_TOKEN")) or
        (n == "Pinterest" and os.environ.get("PINTEREST_TOKEN") and os.environ.get("PINTEREST_BOARD_ID")))]
    if not dia.get("avisado"):
        chat = tg.chat_dueno(db)
        if chat and tg.token():
            r = tg.api("sendPhoto", {"chat_id": chat, "photo": WEB + p["imagen_es"], "caption": aviso(p)[:1000], "parse_mode": "HTML",
                                     "reply_markup": {"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": "nop:" + fecha}]]}})
            if r:
                dia["avisado"] = AHORA
                hecho = "aviso enviado al dueño con «🚫 No publicar»"
        else:
            hecho = "en seco: falta la clave del bot o tu Telegram conectado; nada se publica sin aviso previo"
    elif dia.get("vetado"):
        hecho = "vetada por el dueño: no se publica"
    elif not dia.get("publicado") and AHORA - dia["avisado"] >= ESPERA:
        hechas = []
        for nombre, fn in REDES:
            try:
                r = fn(p)
                if r:
                    hechas.append(r)
            except Exception as ex:
                hechas.append("%s: error %s" % (nombre, str(ex)[:80]))
        dia["publicado"] = AHORA
        dia["resultado"] = hechas
        hecho = ("publicada: " + ", ".join(hechas)) if hechas else "2 h sin veto: lista, pero aún no hay redes conectadas"
        if hechas:
            tg.avisar_dueno(db, "✅ Publicada la de hoy (%s): %s" % (tg.esc(p.get("plan_nombre", "")), tg.esc(", ".join(hechas))))
    else:
        hecho = "esperando las 2 horas del veto" if not dia.get("publicado") else "ya publicada"
    est[fecha] = dia
    for k in sorted(k for k in est if k[:2] == "20")[:-14]:
        est.pop(k, None)
    ref.set(est)
    resumen = "%s · %s · redes conectadas: %s" % (fecha, hecho or "sin cambios", ", ".join(conectadas) or "ninguna todavía")
    db.collection("panel").document("redes").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen})
    print(resumen)


if __name__ == "__main__":
    main()
