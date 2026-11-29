# -*- coding: utf-8 -*-
"""Piezas comunes de los motores de QuedarPara (solo libreria estandar + firebase-admin)."""
import json
import os
import re
import subprocess
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "ivanjalda/Quedarpara.com")
def _catalogo():
    """Lee catalogo.js (la misma lista de planes que usa la web)."""
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "catalogo.js")
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    try:
        r = subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(require(process.argv[1])))", os.path.abspath(ruta)],
                           capture_output=True, text=True, timeout=30)
        return json.loads(r.stdout)
    except Exception:
        # sin node: convertir el texto a JSON a mano
        texto = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
        cuerpo = texto[texto.index("= [") + 2:texto.rindex("];") + 1]
        cuerpo = re.sub(r"([{,]\s*)([a-zA-Z_]+):", r'\1"\2":', cuerpo)
        return json.loads(cuerpo)


CATALOGO = _catalogo()
SECCIONES = [(c["id"], c["ic"], c["es"], bool(c.get("gratis")), [(p[0], p[1], p[2]) for p in c["planes"]]) for c in CATALOGO]
NOM_EN = {}
for _c in CATALOGO:
    NOM_EN[_c["id"]] = _c["en"]
    for _p in _c["planes"]:
        NOM_EN[_p[0]] = _p[3]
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
