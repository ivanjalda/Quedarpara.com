# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE TELEGRAM (cada 10 minutos).

Cada persona conecta su propio Telegram desde "Mi cuenta" y recibe, en privado y personalizado:
- Aviso cuando alguien le escribe por el chat de la web (quien, cuantos mensajes y el inicio del texto).
- Aviso cuando alguien quiere quedar con ella o ver su album privado.
Ademas atiende el bot:
- /start CODIGO  -> conecta la cuenta de la web con ese Telegram (codigo secreto de un solo uso).
- /parar         -> deja de recibir avisos.
- El dueno puede responder preguntas de clientes: /r ID respuesta  (se guarda y el asistente de la web la aprende).
"""
import re
import time
from datetime import datetime, timezone

import tg
from comun import firebase

AHORA_MS = int(time.time() * 1000)
TX = {
    "es": {
        "hola": "¡Hola, %s! 👋 Ya tienes RealTribu conectado.\n\nTe avisaré aquí, solo a ti, cuando alguien te escriba o quiera quedar contigo. Para dejar de recibir avisos escribe /parar.",
        "sincodigo": "¡Hola! 👋 Para recibir tus avisos entra en realtribu.com → <b>Mi cuenta</b> → <b>Conectar Telegram</b>.",
        "caducado": "Ese enlace ya no vale. Entra en realtribu.com → <b>Mi cuenta</b> → <b>Conectar Telegram</b> y pulsa de nuevo.",
        "parado": "Hecho. Ya no recibirás avisos. Puedes volver a conectarlo cuando quieras desde Mi cuenta.",
        "otro": "Para contestar, entra en RealTribu 💬",
        "msg1": "💬 <b>%s</b> te ha escrito:\n«%s»",
        "msgN": "💬 <b>%s</b> te ha escrito %d mensajes. El último:\n«%s»",
        "quedar": "🙋 <b>%s</b> quiere quedar contigo%s.",
        "album": "🔞 <b>%s</b> te pide ver tu álbum privado. Tú decides en Mi cuenta → Álbum.",
        "para": " para <b>%s</b>",
        "boton": "Contestar en RealTribu",
        "alguien": "Alguien",
    },
    "en": {
        "hola": "Hi %s! 👋 RealTribu is now connected.\n\nI'll let you know here, privately, when someone writes to you or wants to meet you. To stop the alerts type /parar.",
        "sincodigo": "Hi! 👋 To get your alerts go to realtribu.com → <b>My account</b> → <b>Connect Telegram</b>.",
        "caducado": "That link has expired. Go to realtribu.com → <b>My account</b> → <b>Connect Telegram</b> and tap it again.",
        "parado": "Done. You won't get alerts anymore. You can connect again any time from My account.",
        "otro": "To reply, open RealTribu 💬",
        "msg1": "💬 <b>%s</b> sent you a message:\n«%s»",
        "msgN": "💬 <b>%s</b> sent you %d messages. The last one:\n«%s»",
        "quedar": "🙋 <b>%s</b> wants to meet you%s.",
        "album": "🔞 <b>%s</b> asks to see your private album. You decide in My account → Album.",
        "para": " for <b>%s</b>",
        "boton": "Reply on RealTribu",
        "alguien": "Someone",
    },
}


def L(x):
    return "en" if (x or {}).get("lang") == "en" else "es"


def nick(db, uid, cache={}):
    if uid not in cache:
        d = db.collection("perfiles").document(uid).get()
        cache[uid] = (d.to_dict() or {}).get("nick") if d.exists else None
    return cache[uid]


def atender_bot(db, estado, duenio):
    upd = tg.api("getUpdates", {"offset": estado.get("offset", 0), "timeout": 0, "allowed_updates": ["message", "callback_query"]}) or []
    n = 0
    for u in upd:
        estado["offset"] = u["update_id"] + 1
        if u.get("callback_query"):
            boton_veto(db, u["callback_query"], duenio)
            continue
        m = u.get("message") or {}
        texto = (m.get("text") or "").strip()
        chat = (m.get("chat") or {}).get("id")
        if not chat or m.get("chat", {}).get("type") != "private":
            continue
        lang = "es" if (m.get("from", {}).get("language_code") or "es").startswith("es") else "en"
        t = TX[lang]
        n += 1
        if texto.startswith("/start"):
            codigo = texto[6:].strip()
            if not codigo:
                tg.enviar(chat, t["sincodigo"], "RealTribu")
                continue
            ref = db.collection("vinculos").document(re.sub(r"[^a-z0-9]", "", codigo)[:40] or "x")
            v = ref.get()
            if not v.exists or AHORA_MS - (v.to_dict() or {}).get("creado", 0) > 86400000:
                tg.enviar(chat, t["caducado"], "RealTribu")
                continue
            uid = v.to_dict()["uid"]
            db.collection("telegram").document(uid).set({"chat": chat, "lang": lang, "desde": AHORA_MS,
                                                         "usuario": m.get("from", {}).get("username", "")}, merge=True)
            db.collection("perfiles").document(uid).set({"tg": True}, merge=True)
            ref.delete()
            tg.enviar(chat, t["hola"] % tg.esc(nick(db, uid) or m.get("from", {}).get("first_name", "")), "RealTribu")
        elif texto.startswith("/parar") or texto.startswith("/stop"):
            for d in db.collection("telegram").where("chat", "==", chat).stream():
                d.reference.delete()
                db.collection("perfiles").document(d.id).set({"tg": False}, merge=True)
            tg.enviar(chat, t["parado"])
        elif duenio and chat == duenio and texto.startswith("/r "):
            responder_pregunta(db, texto[3:].strip(), chat)
        elif duenio and chat == duenio and texto.startswith("/estado"):
            tg.enviar(chat, resumen_rapido(db))
        else:
            tg.enviar(chat, t["otro"], t["boton"])
    return n


def boton_veto(db, cb, duenio):
    """Botón «🚫 No publicar» de la publicación del día (motor de redes con veto). Solo vale si lo pulsa el dueño."""
    datos = cb.get("data") or ""
    chat = ((cb.get("message") or {}).get("chat") or {}).get("id")
    if not datos.startswith("nop:") or not duenio or chat != duenio:
        tg.api("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": "Solo el dueño puede usar este botón."})
        return
    fecha = datos[4:14]
    ref = db.collection("sistema").document("redes")
    est = (ref.get().to_dict() or {}) if ref.get().exists else {}
    dia = est.get(fecha) or {}
    if dia.get("publicado"):
        txt = "Ya estaba publicada; no se puede parar."
    else:
        dia["vetado"] = AHORA_MS / 1000
        est[fecha] = dia
        ref.set(est)
        txt = "🚫 Hecho: la publicación de %s no saldrá." % fecha
    tg.api("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": txt})
    tg.enviar(chat, txt)


def palabras(texto):
    vacias = set("que como para por con los las una uno del de la el en y o a mi me se es lo al tu te su".split())
    w = re.findall(r"[a-záéíóúñü0-9]{3,}", texto.lower())
    return [x for x in w if x not in vacias][:8]


def responder_pregunta(db, resto, chat):
    """/r ID texto  -> guarda la respuesta para el asistente de la web y avisa a quien pregunto."""
    partes = resto.split(" ", 1)
    if len(partes) < 2:
        tg.enviar(chat, "Escribe: /r ID tu respuesta")
        return
    pid, resp = partes[0].strip(), partes[1].strip()
    ref = db.collection("preguntas").document(pid)
    p = ref.get()
    if not p.exists:
        tg.enviar(chat, "No encuentro la pregunta %s." % tg.esc(pid))
        return
    q = p.to_dict() or {}
    db.collection("faq").add({"k": palabras(q.get("texto", "")), "es": resp, "en": resp, "pregunta": q.get("texto", ""), "fecha": AHORA_MS})
    ref.set({"respondida": True, "respuesta": resp}, merge=True)
    aviso = ""
    if q.get("uid"):
        d = db.collection("telegram").document(q["uid"]).get()
        if d.exists and (d.to_dict() or {}).get("chat"):
            tg.enviar(d.to_dict()["chat"], "💡 Respuesta a tu pregunta «%s»:\n\n%s" % (tg.esc(q.get("texto", "")[:120]), tg.esc(resp)), "RealTribu")
            aviso = " y se la he enviado a la persona"
    tg.enviar(chat, "✅ Guardado. El asistente de la web ya responde a esto%s." % aviso)


def resumen_rapido(db):
    perf = list(db.collection("perfiles").stream())
    pro = sum(1 for p in perf if (p.to_dict() or {}).get("premium"))
    con = sum(1 for _ in db.collection("telegram").stream())
    return "📊 RealTribu ahora\n👥 Perfiles: %d\n★ Premium: %d (%d €/mes)\n📲 Con Telegram: %d" % (len(perf), pro, pro * 5, con)


def avisar_mensajes(db, estado, vinc):
    desde = estado.get("ult_msg", AHORA_MS - 15 * 60000)
    hasta = desde
    por_persona = {}
    for c in db.collection("chats").where("actualizado", ">", desde).stream():
        cd = c.to_dict() or {}
        part = cd.get("participantes") or []
        for m in c.reference.collection("mensajes").where("fecha", ">", desde).stream():
            md = m.to_dict() or {}
            hasta = max(hasta, md.get("fecha", 0))
            for dest in part:
                if dest == md.get("de") or dest not in vinc:
                    continue
                k = (dest, md.get("de"))
                x = por_persona.setdefault(k, {"n": 0, "ultimo": "", "f": 0, "nicks": cd.get("nicks") or {}})
                x["n"] += 1
                if md.get("fecha", 0) >= x["f"]:
                    x["f"], x["ultimo"] = md.get("fecha", 0), md.get("texto", "")
    enviados = 0
    for (dest, de), x in por_persona.items():
        t = TX[L(vinc[dest])]
        quien = tg.esc(x["nicks"].get(de) or nick(db, de) or t["alguien"])
        txt = tg.esc(x["ultimo"][:160])
        cuerpo = t["msg1"] % (quien, txt) if x["n"] == 1 else t["msgN"] % (quien, x["n"], txt)
        if tg.enviar(vinc[dest]["chat"], cuerpo, t["boton"], tg.WEB + "#chats"):
            enviados += 1
    estado["ult_msg"] = hasta
    return enviados


def avisar_solicitudes(db, estado, vinc):
    desde = estado.get("ult_sol", AHORA_MS - 15 * 60000)
    hasta, enviados = desde, 0
    try:
        from comun import PLANES
    except Exception:
        PLANES = {}
    for s in db.collection("solicitudes").where("fecha", ">", desde).stream():
        sd = s.to_dict() or {}
        hasta = max(hasta, sd.get("fecha", 0))
        dest = sd.get("para")
        if dest not in vinc:
            continue
        lang = L(vinc[dest])
        t = TX[lang]
        quien = tg.esc(nick(db, sd.get("de")) or t["alguien"])
        if sd.get("tipo") == "album":
            cuerpo = t["album"] % quien
        else:
            pl = PLANES.get(sd.get("plan") or "")
            cuerpo = t["quedar"] % (quien, t["para"] % tg.esc(pl["nom"] if lang == "es" else pl["en"]) if pl else "")
        if tg.enviar(vinc[dest]["chat"], cuerpo, t["boton"], tg.WEB + "#chats"):
            enviados += 1
    estado["ult_sol"] = hasta
    return enviados


def main():
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    ref = db.collection("sistema").document("telegram")
    estado = (ref.get().to_dict() or {}) if ref.get().exists else {}
    info = {"fecha": datetime.now(timezone.utc).isoformat()}
    if not tg.token():
        info.update({"estado": "esperando el token del bot", "resumen": "Falta el secreto TELEGRAM_TOKEN en GitHub"})
        db.collection("panel").document("telegram").set(info)
        print("Falta TELEGRAM_TOKEN: el bot aún no está conectado. Todo lo demás sigue funcionando.")
        return
    yo = tg.api("getMe") or {}
    if yo.get("username") and estado.get("bot") != yo["username"]:
        estado["bot"] = yo["username"]
        db.collection("sistema").document("ab").set({"tg_bot": yo["username"]}, merge=True)
    duenio = tg.chat_dueno(db)
    n_bot = atender_bot(db, estado, duenio)
    vinc = tg.vinculados(db)
    n_msg = avisar_mensajes(db, estado, vinc)
    n_sol = avisar_solicitudes(db, estado, vinc)
    ref.set(estado, merge=True)
    info.update({"estado": "activo", "bot": estado.get("bot", ""), "conectados": len(vinc),
                 "resumen": "%d personas con Telegram · %d avisos de mensajes · %d avisos de peticiones · %d mensajes al bot"
                            % (len(vinc), n_msg, n_sol, n_bot)})
    db.collection("panel").document("telegram").set(info)
    print(info["resumen"])


if __name__ == "__main__":
    main()
