# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE ESTUDIO DE LA COMPETENCIA (cada dia).

Mira cada dia las portadas publicas de 3 competidores reales en EE. UU. y Espana
(Meetup, Timeleft y Bumble For Friends) y las compara con la de RealTribu:
- que promesa ponen arriba (titulo, frase principal), si ensenan precio, si tienen preguntas frecuentes,
  si hablan de seguridad, de "esta noche/hoy", de comunidad o de gente cerca;
- que ha cambiado desde ayer.
Con eso:
1. Deja en Firebase (panel/competencia) la comparacion y la mejora recomendada del dia.
2. Aplica una mejora comprobada sin riesgo: ordena la cola de frases del motor de psicologia para que la
   siguiente prueba A/B use el principio que mas usan los competidores (pertenencia, urgencia, prueba social,
   facilidad...). La prueba con visitantes reales decide si se queda; nunca se copia texto de nadie.
No inventa nada: si una web no responde, se dice y se usa lo del dia anterior.
"""
import html
import json
import re
import urllib.request
from datetime import datetime, timezone

AHORA = datetime.now(timezone.utc)

COMPETIDORES = [
    ("Meetup", "https://www.meetup.com/"),
    ("Timeleft", "https://timeleft.com/"),
    ("Bumble For Friends", "https://bumble.com/bff"),
]

# principio de psicologia -> palabras que lo delatan (ES/EN). Las claves coinciden con las frases de psicologia.py
PRINCIPIOS = {
    "tribu": ["community", "belong", "your people", "tribe", "comunidad", "tu gente", "tribu", "friends"],
    "hoy": ["tonight", "today", "this week", "every wednesday", "esta noche", "hoy", "esta semana"],
    "social": ["million", "members", "people are", "join", "millones", "miembros", "únete"],
    "facil": ["easy", "in minutes", "simple", "just", "fácil", "en minutos", "sencillo"],
    "tuyo": ["you choose", "your way", "on your terms", "tú eliges", "a tu manera"],
}
SENALES = {
    "precio": r"(\$|€|£)\s?\d|\d\s?(\$|€)|/month|/mes|per month|al mes",
    "preguntas_frecuentes": r"faq|frequently asked|preguntas frecuentes",
    "seguridad": r"safe|safety|verified|seguridad|seguro|verificad",
    "gratis": r"\bfree\b|gratis",
    "cerca": r"near you|nearby|in your city|cerca de ti|en tu ciudad|de tu ciudad|cerca",
}


def bajar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (RealTribu competencia; contacto hola@realtribu.com)",
                                               "Accept-Language": "en-US,en;q=0.9,es;q=0.8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(1_500_000).decode("utf-8", "ignore")


def leer(html_txt):
    def uno(pat):
        m = re.search(pat, html_txt, flags=re.S | re.I)
        return html.unescape(re.sub(r"<[^>]+>|\s+", " ", m.group(1))).strip()[:200] if m else ""
    visible = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", html_txt, flags=re.S | re.I)
    visible = html.unescape(re.sub(r"<[^>]+>", " ", visible))
    bajo = visible.lower()
    return {
        "titulo": uno(r"<title[^>]*>(.*?)</title>"),
        "descripcion": uno(r'<meta[^>]+name="description"[^>]+content="([^"]*)"'),
        "h1": uno(r"<h1[^>]*>(.*?)</h1>"),
        "palabras": len(bajo.split()),
        "senales": {k: bool(re.search(p, bajo)) for k, p in SENALES.items()},
        "principios": {k: sum(bajo.count(w) for w in ws) for k, ws in PRINCIPIOS.items()},
    }


def nuestra():
    try:
        return leer(open("index.html", encoding="utf-8").read())
    except Exception:
        return None


def recomendar(nos, comp):
    """La mejora concreta del dia: lo que la mayoria de competidores hace y nosotros no."""
    ideas = []
    vivos = [c for c in comp if c.get("ok")]
    for k in SENALES:
        n = sum(1 for c in vivos if c["datos"]["senales"].get(k))
        if nos and not nos["senales"].get(k) and n >= 2:
            ideas.append("%d de %d competidores muestran «%s» en portada y nosotros no: añadirlo." % (n, len(vivos), k.replace("_", " ")))
    cambios = [c["nombre"] + " cambió su frase principal: «%s»" % c["datos"]["h1"] for c in vivos if c.get("cambio")]
    return ideas, cambios


def principio_lider(comp):
    total = {k: 0 for k in PRINCIPIOS}
    for c in comp:
        if c.get("ok"):
            for k, v in c["datos"]["principios"].items():
                total[k] += v
    orden = sorted(total, key=lambda k: -total[k])
    return orden, total


def main():
    from comun import firebase
    db = firebase()
    ant = {}
    if db is not None:
        d = db.collection("panel").document("competencia").get()
        ant = {c["nombre"]: c for c in ((d.to_dict() or {}).get("competidores") or [])} if d.exists else {}
    comp = []
    for nombre, url in COMPETIDORES:
        try:
            datos = leer(bajar(url))
            previo = (ant.get(nombre) or {}).get("datos") or {}
            comp.append({"nombre": nombre, "url": url, "ok": True, "datos": datos,
                         "cambio": bool(previo.get("h1")) and previo.get("h1") != datos["h1"]})
        except Exception as ex:
            viejo = ant.get(nombre)
            comp.append({"nombre": nombre, "url": url, "ok": bool(viejo and viejo.get("ok")),
                         "datos": (viejo or {}).get("datos") or {}, "error": str(ex)[:120], "cambio": False})
    nos = nuestra()
    ideas, cambios = recomendar(nos, comp)
    orden, total = principio_lider(comp)
    aplicado = ""
    if db is not None and any(total.values()):
        db.collection("sistema").document("competencia").set({"orden_principios": orden, "puntos": total,
                                                             "fecha": AHORA.isoformat()})
        aplicado = "La próxima prueba de frases de portada usará primero el principio «%s», el que más usan los competidores hoy." % orden[0]
    resumen = (ideas[0] if ideas else "Nuestra portada ya tiene lo que muestran los competidores (precio, gratis, seguridad, preguntas, cerca de ti).") + \
        (" " + aplicado if aplicado else "")
    informe = {"fecha": AHORA.isoformat(), "competidores": comp, "nuestra": nos, "ideas": ideas, "cambios": cambios,
               "recomendaciones": ideas + cambios, "aplicado": aplicado, "resumen": resumen}
    if db is not None:
        db.collection("panel").document("competencia").set(json.loads(json.dumps(informe, ensure_ascii=False)))
    for c in comp:
        print("%s: %s · h1 «%s»%s" % (c["nombre"], "leída" if "error" not in c else "sin respuesta (" + c["error"] + ")",
                                      (c["datos"] or {}).get("h1", ""), " · CAMBIÓ" if c.get("cambio") else ""))
    print(resumen)


if __name__ == "__main__":
    main()
