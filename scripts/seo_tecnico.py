# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE SEO TECNICO (cada dia).

Revisa todas las paginas publicas (portada, planes y ciudades, en ES y EN) como lo haria Google:
- titulo y descripcion presentes, con longitud buena (titulo 30-65, descripcion 70-160 caracteres) y sin repetirse,
- enlace canonico y pareja de idioma (hreflang es/en) en cada pagina,
- un solo H1 por pagina,
- que todas esten en el mapa del sitio.
Mide: paginas revisadas, avisos por tipo y nota de 0 a 100 (panel/seo). La lista concreta de arreglos
alimenta al motor de mejora; no cambia nada por su cuenta.
"""
import os
import re
from collections import Counter
from datetime import datetime, timezone


def paginas():
    out = ["index.html"]
    for c in ("planes", "planes/en", "ciudades", "ciudades/en"):
        if os.path.isdir(c):
            out += [os.path.join(c, f) for f in sorted(os.listdir(c)) if f.endswith(".html")]
    return out


def revisar():
    avisos, titulos, descs = [], Counter(), Counter()
    mapa = open("sitemap.xml", encoding="utf-8").read() if os.path.exists("sitemap.xml") else ""
    datos = []
    for r in paginas():
        h = open(r, encoding="utf-8").read()
        t = (re.search(r"<title>(.*?)</title>", h, re.S) or [None, ""])[1].strip()
        dsc = (re.search(r'<meta name="description" content="([^"]*)"', h) or [None, ""])[1].strip()
        titulos[t] += 1
        descs[dsc] += 1
        datos.append((r, t, dsc, h))
    for r, t, dsc, h in datos:
        if not 30 <= len(t) <= 65:
            avisos.append(("título de longitud mala", r, len(t)))
        if not 70 <= len(dsc) <= 160:
            avisos.append(("descripción de longitud mala", r, len(dsc)))
        if t and titulos[t] > 1:
            avisos.append(("título repetido", r, titulos[t]))
        if dsc and descs[dsc] > 1:
            avisos.append(("descripción repetida", r, descs[dsc]))
        if 'rel="canonical"' not in h:
            avisos.append(("sin enlace canónico", r, ""))
        if 'hreflang="es"' not in h or 'hreflang="en"' not in h:
            avisos.append(("sin pareja de idioma", r, ""))
        if len(re.findall(r"<h1\b", h)) != 1 and r != "index.html":
            avisos.append(("H1 distinto de uno", r, len(re.findall(r"<h1\b", h))))
        nombre = r.replace("index.html", "")
        if mapa and r != "index.html" and nombre not in mapa:
            avisos.append(("fuera del mapa del sitio", r, ""))
    nota = max(0, round(100 - 100 * len({a[1] for a in avisos}) / max(1, len(datos))))
    return len(datos), avisos, nota


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    n, avisos, nota = revisar()
    tipos = Counter(a[0] for a in avisos)
    resumen = "%d páginas revisadas · nota SEO %d/100 · %s" % (n, nota, ", ".join("%d %s" % (v, k) for k, v in tipos.most_common(4)) or "sin avisos")
    print(resumen)
    for a in avisos[:20]:
        print(" -", a)
    try:
        from comun import firebase
        db = firebase()
        if db is not None:
            db.collection("panel").document("seo").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen, "nota": nota,
                                                        "tipos": dict(tipos), "ejemplos": [{"tipo": a[0], "pagina": a[1], "dato": str(a[2])} for a in avisos[:40]]})
    except Exception as ex:
        print("Aviso:", ex)


if __name__ == "__main__":
    main()
