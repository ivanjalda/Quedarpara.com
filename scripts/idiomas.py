# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE IDIOMAS ES/EN (cada dia y tras cada cambio de la web).

Un boton que dice "cta_pro" o "editar" en vez de "Ver Premium" parece una web rota y espanta ventas.
Revisa la portada (index.html) y el asistente:
- cada texto marcado para traducir (data-i18n, data-i18n-html, data-i18n-ph) tiene su version en ingles,
- cada texto que pinta el JavaScript con T("clave") existe en español (ES_TXT) y en ingles (I18N.en),
- las paginas de planes, ciudades y temporada existen en los dos idiomas (misma lista de archivos).
Resultado en panel/idiomas (claves que faltan y nota 0-100). No traduce solo: deja la lista para arreglarla.
"""
import os
import re
from datetime import datetime, timezone

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def bloque(src, inicio):
    """Devuelve el texto de un objeto JS que empieza en 'inicio' hasta su llave de cierre."""
    i = src.find(inicio)
    if i < 0:
        return ""
    i = src.find("{", i)
    nivel, j, cad = 0, i, None
    while j < len(src):
        ch = src[j]
        if cad:
            if ch == "\\":
                j += 2
                continue
            if ch == cad:
                cad = None
        elif ch in "\"'":
            cad = ch
        elif ch == "{":
            nivel += 1
        elif ch == "}":
            nivel -= 1
            if nivel == 0:
                return src[i:j + 1]
        j += 1
    return ""


def claves(obj):
    return set(re.findall(r'(?:^|[{,\s])([A-Za-z_][A-Za-z0-9_]*)\s*:\s*["\']', obj))


def revisar():
    src = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()
    en = claves(bloque(src, "\n en: {") or bloque(src, " en: {"))
    es = claves(bloque(src, "var ES_TXT = {"))
    attrs = set(re.findall(r'data-i18n(?:-html|-ph)?="([A-Za-z0-9_]+)"', src))
    usadas = set(re.findall(r'\bT\("([A-Za-z0-9_]+)"\)', src))
    faltan = sorted({"en:" + k for k in attrs | usadas if k not in en} | {"es:" + k for k in usadas if k not in es})
    pares = []
    for es_dir, en_dir in (("planes", "planes/en"), ("ciudades", "ciudades/en")):
        a = os.path.join(RAIZ, es_dir)
        b = os.path.join(RAIZ, en_dir)
        if os.path.isdir(a) and os.path.isdir(b):
            na = {f for f in os.listdir(a) if f.endswith(".html")}
            nb = {f.replace("christmas-", "navidad-") for f in os.listdir(b) if f.endswith(".html")}
            pares += ["sin inglés: %s/%s" % (es_dir, f) for f in sorted(na - nb)]
            pares += ["sin español: %s/%s" % (en_dir, f) for f in sorted(nb - na)]
    total = len(attrs | usadas) or 1
    nota = max(0, round(100 - 100.0 * (len(faltan) + len(pares)) / total))
    return faltan, pares, nota, len(attrs | usadas)


def main():
    faltan, pares, nota, n = revisar()
    resumen = "%d textos revisados · nota idiomas %d/100 · %d claves sin traducir · %d páginas sin su otro idioma" % (n, nota, len(faltan), len(pares))
    print(resumen)
    for x in (faltan + pares)[:30]:
        print("  -", x)
    from comun import firebase
    db = firebase()
    if db is not None:
        db.collection("panel").document("idiomas").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                        "nota": nota, "faltan": faltan[:100], "paginas": pares[:100]})


if __name__ == "__main__":
    main()
