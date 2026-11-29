# -*- coding: utf-8 -*-
"""Telegram de RealTribu: piezas comunes para hablar con cada persona por su chat privado.

Necesita el secreto TELEGRAM_TOKEN en GitHub (el token del bot que da @BotFather).
Si falta, todo sigue funcionando y los motores solo lo anotan.
Los chats vinculados se guardan en Firebase, coleccion "telegram/{uid}" (solo la ve el dueno).
"""
import json
import os
import urllib.parse
import urllib.request

DUENO = "community16jalda@gmail.com"
WEB = "https://realtribu.com/"


def token():
    return os.environ.get("TELEGRAM_TOKEN", "").strip()


def api(metodo, datos=None, timeout=30):
    """Llama a la API de Telegram. Devuelve el campo result o None si falla."""
    t = token()
    if not t:
        return None
    url = "https://api.telegram.org/bot%s/%s" % (t, metodo)
    cuerpo = json.dumps(datos or {}).encode("utf-8")
    req = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            j = json.loads(r.read().decode("utf-8"))
            return j.get("result") if j.get("ok") else None
    except Exception as ex:
        print("Telegram %s: %s" % (metodo, str(ex)[:120]))
        return None


def enviar(chat, texto, boton=None, url=None):
    """Envia un mensaje (con un boton opcional que abre la web)."""
    datos = {"chat_id": chat, "text": texto[:4000], "parse_mode": "HTML", "disable_web_page_preview": True}
    if boton:
        datos["reply_markup"] = {"inline_keyboard": [[{"text": boton, "url": url or WEB}]]}
    return api("sendMessage", datos) is not None


def esc(t):
    return str(t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def uid_dueno():
    try:
        from firebase_admin import auth
        return auth.get_user_by_email(DUENO).uid
    except Exception:
        return None


def vinculados(db):
    """Diccionario uid -> datos de Telegram (chat, idioma...) de todas las personas conectadas."""
    out = {}
    for d in db.collection("telegram").stream():
        x = d.to_dict() or {}
        if x.get("chat"):
            out[d.id] = x
    return out


def chat_dueno(db):
    u = uid_dueno()
    if not u:
        return None
    d = db.collection("telegram").document(u).get()
    return (d.to_dict() or {}).get("chat") if d.exists else None


def avisar_dueno(db, texto):
    c = chat_dueno(db)
    if c:
        return enviar(c, texto, "Abrir RealTribu")
    print("Aviso para el dueño (sin Telegram conectado):", texto[:200])
    return False
