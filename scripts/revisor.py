# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE CALIDAD Y REVISION ANTES DE PUBLICAR.

Revisa todo lo que se va a publicar ANTES de que llegue a la web o a las redes:
- La portada: que su codigo no tenga errores, que la oferta, el precio y el aviso legal sigan ahi,
  y que los datos para Google se puedan leer.
- Todas las paginas (planes, ciudades): enlaces internos que existan, datos para Google validos,
  precio coherente (solo 5 €/mes, el unico que existe en Stripe) y ninguna promesa falsa.
- La publicacion del dia para redes: imagen y video presentes, texto con enlace a la web, sin promesas
  falsas, longitud valida para Instagram y TikTok.
Si algo falla, el motor de mejora NO publica ese dia (la web se queda en la ultima version buena),
se avisa al dueno por Telegram y queda el informe en Firebase (panel/calidad).
Uso: python3 scripts/revisor.py          -> revisa todo el repositorio (codigo 1 si hay fallos)
     from revisor import revisar          -> revisar(lista_de_archivos) desde otro motor
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

# promesas que no se pueden hacer (no existen o no se pueden cumplir)
PROHIBIDAS = [
    "garantizado", "garantizamos", "guaranteed", "100% seguro", "100% safe", "sello verificado",
    "verified badge", "perfil verificado", "verified profile", "planes exclusivos", "exclusive group plans",
    "sin riesgo", "risk-free", "miles de usuarios", "thousands of users", "millones de usuarios",
]
# el unico precio que existe en Stripe
PRECIO_OK = re.compile(r"(5\s?€|€\s?5)(\s?/|\s?al|\s?a\s?month|\s?per|\s?\w)", re.I)
PRECIO_CUALQUIERA = re.compile(r"(\d+[.,]?\d*)\s?€\s?/\s?(mes|month)|€\s?(\d+[.,]?\d*)\s?/\s?(mes|month)", re.I)
REQUISITOS_PORTADA = [
    ("oferta clara arriba", 'class="oferta"'),
    ("botón Premium", "abrir('mPro')"),
    ("aviso legal", 'id="mLegal"'),
    ("empresa Community16 LLC", "Community16 LLC"),
    ("correo de contacto", "hola@realtribu.com"),
    ("versión en inglés", "hreflang=\"en\""),
    ("enlace de cobro de Stripe", "buy.stripe.com/"),
]


def texto_visible(html):
    html = re.sub(r"<script\b[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style\b[^>]*>.*?</style>", " ", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", " ", html)


def revisar_precios(nombre, texto, fallos):
    for m in PRECIO_CUALQUIERA.finditer(texto):
        cifra = (m.group(1) or m.group(3) or "").replace(",", ".")
        try:
            if abs(float(cifra) - 5) > 0.001:
                fallos.append("%s: precio %s distinto del único que existe (5 €/mes)" % (nombre, m.group(0)))
        except ValueError:
            pass


def revisar_promesas(nombre, texto, fallos):
    bajo = texto.lower()
    for p in PROHIBIDAS:
        if p in bajo:
            fallos.append("%s: promesa no permitida «%s»" % (nombre, p))


def revisar_jsonld(nombre, html, fallos):
    for bloque in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, flags=re.S):
        try:
            json.loads(bloque)
        except Exception as ex:
            fallos.append("%s: datos para Google ilegibles (%s)" % (nombre, str(ex)[:60]))


def revisar_enlaces(ruta, html, fallos):
    carpeta = os.path.dirname(ruta)
    for href in re.findall(r'href="([^"]+)"', html):
        if re.match(r"^(https?:|mailto:|tel:|#|javascript:|data:)", href) or "%s" in href:
            continue
        limpio = href.split("#")[0].split("?")[0]
        if not limpio:
            continue
        destino = os.path.normpath(os.path.join(carpeta, limpio))
        if limpio.endswith("/"):
            destino = os.path.join(destino, "index.html")
        if not os.path.exists(destino):
            fallos.append("%s: enlace roto %s" % (ruta, href))


def revisar_codigo(ruta, html, fallos):
    """Comprueba que el JavaScript de la pagina no tenga errores de escritura (con Node)."""
    bloques = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
    if not bloques:
        return
    for i, codigo in enumerate(bloques):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(codigo)
            tmp = f.name
        try:
            r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True, timeout=60)
            if r.returncode != 0:
                lineas = r.stderr.strip().splitlines() or ["?"]
                linea = next((x for x in lineas if "Error" in x), lineas[0])
                fallos.append("%s: el código %d tiene un error: %s" % (ruta, i + 1, linea[:120]))
        except FileNotFoundError:
            return  # sin Node no se puede comprobar; lo revisa el motor de mantenimiento
        finally:
            os.unlink(tmp)


def revisar_portada(fallos):
    if not os.path.exists("index.html"):
        fallos.append("index.html no existe")
        return
    html = open("index.html", encoding="utf-8").read()
    for nombre, marca in REQUISITOS_PORTADA:
        if marca not in html:
            fallos.append("index.html: falta %s" % nombre)
    revisar_codigo("index.html", html, fallos)
    revisar_jsonld("index.html", html, fallos)
    visible = texto_visible(html)
    revisar_promesas("index.html", visible, fallos)
    revisar_precios("index.html", visible, fallos)


def revisar_pagina(ruta, fallos):
    html = open(ruta, encoding="utf-8").read()
    if "<title>" not in html or 'name="description"' not in html:
        fallos.append("%s: falta el título o la descripción para Google" % ruta)
    revisar_jsonld(ruta, html, fallos)
    revisar_enlaces(ruta, html, fallos)
    visible = texto_visible(html)
    revisar_promesas(ruta, visible, fallos)
    revisar_precios(ruta, visible, fallos)


def revisar_publicacion(fallos):
    """La publicacion del dia para redes: lo que veran miles de personas, sin promesas falsas."""
    ruta = "publicaciones/ultima.json"
    if not os.path.exists(ruta):
        return
    try:
        d = json.load(open(ruta, encoding="utf-8"))
    except Exception:
        fallos.append("publicaciones/ultima.json ilegible")
        return
    for k in ("imagen_es", "imagen_en", "video_es", "video_en"):
        if d.get(k) and not os.path.exists(d[k]):
            fallos.append("publicación del día: falta el archivo %s" % d[k])
    for k, v in d.items():
        if k.startswith("texto") or k.startswith("caption") or k.startswith("pie"):
            v = str(v)
            if len(v) > 2200:
                fallos.append("publicación del día: el texto %s supera 2.200 caracteres (Instagram)" % k)
            if "realtribu.com" not in v.lower():
                fallos.append("publicación del día: el texto %s no lleva el enlace a realtribu.com" % k)
            revisar_promesas("publicación del día (%s)" % k, v, fallos)
            revisar_precios("publicación del día (%s)" % k, v, fallos)


def revisar(archivos=None):
    """Devuelve la lista de fallos (vacia si todo esta bien)."""
    fallos = []
    revisar_portada(fallos)
    if archivos is None:
        archivos = []
        for carpeta in ("planes", "planes/en", "ciudades", "ciudades/en"):
            if os.path.isdir(carpeta):
                archivos += [os.path.join(carpeta, f) for f in sorted(os.listdir(carpeta)) if f.endswith(".html")]
    for a in archivos:
        if a.endswith(".html") and a != "index.html" and os.path.exists(a):
            revisar_pagina(a, fallos)
    revisar_publicacion(fallos)
    return fallos


def informar(fallos, origen):
    """Deja el resultado en Firebase y, si hay fallos, avisa al dueno por Telegram (una vez)."""
    try:
        from comun import firebase
        db = firebase()
    except Exception:
        db = None
    if db is None:
        return
    db.collection("panel").document("calidad").set({
        "fecha": datetime.now(timezone.utc).isoformat(), "origen": origen, "fallos": fallos[:30],
        "resumen": ("✅ Todo revisado y correcto" if not fallos else "⛔ %d fallos: no se publica hasta arreglarlo" % len(fallos))})
    if fallos:
        try:
            import tg
            tg.avisar_dueno(db, "⛔ <b>RealTribu · revisión antes de publicar</b>\nHoy no se publica (la web sigue con la última versión buena):\n" +
                            "\n".join("• " + tg.esc(f) for f in fallos[:8]))
        except Exception:
            pass


if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    f = revisar()
    print("Revisión: %d fallos" % len(f))
    for x in f[:50]:
        print(" -", x)
    if "--informar" in sys.argv:
        informar(f, "revisión programada")
    sys.exit(1 if f else 0)
