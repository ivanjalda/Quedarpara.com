# -*- coding: utf-8 -*-
"""Piezas comunes de los motores de QuedarPara (solo libreria estandar + firebase-admin)."""
import json
import os
import subprocess
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "ivanjalda/Quedarpara.com")
SECCIONES = [
    ("deportes", "🏃", "Deportes", True, [
        ("correr", "🏃", "Correr"), ("gimnasio", "🏋️", "Gimnasio"), ("bici", "🚴", "Rutas en bici"),
        ("padel", "🎾", "Pádel"), ("senderismo", "🥾", "Senderismo"), ("nadar", "🏊", "Nadar"),
        ("futbol", "⚽", "Partido de fútbol"), ("yoga", "🧘", "Yoga al aire libre"), ("escalada", "🧗", "Escalada")]),
    ("ocio", "🎉", "Ocio y fiesta", False, [
        ("fiesta", "🪩", "Salir de fiesta"), ("copas", "🍸", "Salir de copas"), ("cenar", "🍽️", "Cenar"),
        ("cafe", "☕", "Tomar un café"), ("cine", "🎬", "Cine"), ("teatro", "🎭", "Teatro"),
        ("conciertos", "🎤", "Conciertos"), ("karaoke", "🎙️", "Karaoke"), ("gaming", "🎮", "Gaming"),
        ("festivales", "🎪", "Festivales")]),
    ("locos", "🤪", "Planes locos", False, [
        ("desconocidos", "🎲", "Cena con desconocidos"), ("sorpresa", "🧳", "Viaje sorpresa"),
        ("amanecer", "🌅", "Ver amanecer en la playa"), ("tapas", "🍤", "Ruta de tapas en grupo"),
        ("paintball", "🔫", "Paintball"), ("picnic", "🌙", "Picnic nocturno"), ("futbolin", "🏆", "Torneo de futbolín"),
        ("cocina", "👩‍🍳", "Duelo de cocina"), ("bailar", "💃", "Clase de salsa en grupo"), ("series", "📺", "Maratón de series")]),
    ("apoyo", "🤝", "Grupos de apoyo", True, [
        ("separacion", "💔", "Separaciones"), ("depresion", "🌧️", "Días grises"), ("perdida", "🕊️", "Pérdida de un ser querido"),
        ("soledad", "🫂", "Soledad"), ("enfermedad", "🩺", "Enfermedad"), ("ansiedad", "🌀", "Ansiedad y estrés"),
        ("padres", "👨‍👧", "Madres y padres solos")]),
    ("citas", "🔥", "Citas +18", False, [
        ("conocer", "👋", "Conocer gente"), ("cita", "🌹", "Cita"), ("casual", "🔥", "Sexo casual"),
        ("amistad", "🤞", "Amistad y lo que surja")]),
]
NOM_EN = {"deportes": "Sports", "ocio": "Going out", "locos": "Crazy plans", "apoyo": "Support groups", "citas": "Dating 18+",
          "correr": "Running", "gimnasio": "Gym", "bici": "Bike rides", "padel": "Padel", "senderismo": "Hiking", "nadar": "Swimming",
          "futbol": "Football match", "yoga": "Outdoor yoga", "escalada": "Climbing", "fiesta": "Partying", "copas": "Drinks",
          "cenar": "Dinner", "cafe": "Coffee", "cine": "Cinema", "teatro": "Theatre", "conciertos": "Concerts", "karaoke": "Karaoke",
          "gaming": "Gaming", "festivales": "Festivals", "desconocidos": "Dinner with strangers", "sorpresa": "Surprise trip",
          "amanecer": "Sunrise at the beach", "tapas": "Group tapas crawl", "paintball": "Paintball", "picnic": "Night picnic",
          "futbolin": "Table football tournament", "cocina": "Cooking battle", "bailar": "Group salsa class", "series": "TV series marathon",
          "separacion": "Breakups", "depresion": "Grey days", "perdida": "Losing a loved one", "soledad": "Loneliness",
          "enfermedad": "Illness", "ansiedad": "Anxiety and stress", "padres": "Single parents", "conocer": "Meeting people",
          "cita": "A date", "casual": "Casual sex", "amistad": "Friendship and more"}
PLANES = {p[0]: {"id": p[0], "ic": p[1], "nom": p[2], "sec": s[0], "sec_nom": s[2], "sec_ic": s[1], "gratis": s[3],
                 "en": NOM_EN[p[0]], "sec_en": NOM_EN[s[0]]}
          for s in SECCIONES for p in s[4]}


def base_url():
    """Direccion publica de la web: el dominio propio si existe (archivo CNAME), si no GitHub Pages."""
    try:
        with open("CNAME", encoding="utf-8") as f:
            d = f.read().strip()
        if d:
            return "https://%s/" % d
    except Exception:
        pass
    usuario, nombre = REPO.split("/", 1)
    return "https://%s.github.io/%s/" % (usuario.lower(), nombre)


def pedir(url, timeout=30, headers=None):
    req = urllib.request.Request(url, headers=dict({"User-Agent": "QuedarPara-motor/1.0"}, **(headers or {})))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


def github(metodo, ruta, datos=None):
    token = os.environ.get("GITHUB_TOKEN", "")
    req = urllib.request.Request("https://api.github.com/repos/%s%s" % (REPO, ruta), method=metodo,
                                 data=json.dumps(datos).encode() if datos is not None else None,
                                 headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                                          "User-Agent": "QuedarPara-motor/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cuerpo = r.read().decode("utf-8")
        return r.status, (json.loads(cuerpo) if cuerpo.strip() else {})


def firebase():
    """Devuelve la base de datos de Firebase, o None si falta la llave."""
    cuenta = os.environ.get("FIREBASE_CUENTA", "").strip()
    if not cuenta:
        return None
    import firebase_admin
    from firebase_admin import credentials, firestore
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(cuenta)))
    return firestore.client()


def git(*args):
    r = subprocess.run(["git"] + list(args), capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def subir(mensaje, archivos):
    """Guarda en el repositorio los archivos cambiados (si hay cambios)."""
    git("config", "user.name", "Motor QuedarPara")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    git("add", "-A", "--", *archivos)
    ok, _ = git("diff", "--cached", "--quiet")
    if ok:
        return False
    git("commit", "-q", "-m", mensaje)
    for _ in range(3):
        if git("pull", "-q", "--rebase")[0] and git("push", "-q")[0]:
            return True
        git("rebase", "--abort")
    return False
