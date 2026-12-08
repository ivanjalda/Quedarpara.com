# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE VELOCIDAD (cada dia).

En movil una pagina lenta pierde a la mitad de la gente antes de verla. Revisa todas las paginas publicas:
- peso total de la pagina y de lo que carga de nuestra web (imagenes y scripts propios),
- imagenes de mas de 200 KB, imagenes sin ancho/alto (la pagina "salta") o sin carga diferida (salvo las 2 primeras),
- scripts en la cabecera que bloquean el dibujo de la pagina (sin defer/async).
Mide: peso medio, pagina mas pesada, avisos por tipo y nota 0-100 (panel/velocidad). No cambia nada solo.
"""
import os
import re
from collections import Counter
from datetime import datetime, timezone

from paginas import RAIZ, leer, paginas

KB = 1024


def tam(ruta_rel, base):
    if re.match(r"^(https?:)?//|^data:", ruta_rel):
        return 0
    p = os.path.normpath(os.path.join(RAIZ, os.path.dirname(base), ruta_rel.split("?")[0].split("#")[0]))
    if ruta_rel.startswith("/"):
        p = os.path.join(RAIZ, ruta_rel.lstrip("/").split("?")[0])
    return os.path.getsize(p) if os.path.isfile(p) else 0


def revisar():
    avisos, pesos = [], {}
    for r in paginas():
        h = leer(r)
        peso = len(h.encode("utf-8"))
        visible = re.sub(r"<script\b.*?</script>", "", h, flags=re.S | re.I)
        for i, img in enumerate(re.findall(r"<img\b[^>]*>", visible, re.I)):
            src = (re.search(r'src="([^"]+)"', img) or [None, ""])[1]
            t = tam(src, r) if src else 0
            peso += t
            if t > 200 * KB:
                avisos.append(("imagen de más de 200 KB", r, src))
            if src.endswith(".svg"):
                continue  # iconos vectoriales: pesan poco y su tamaño lo fija la hoja de estilos
            if not re.search(r"\bwidth=", img) or not re.search(r"\bheight=", img):
                avisos.append(("imagen sin ancho y alto", r, src[:60]))
            if 'loading="lazy"' not in img and i >= 2:
                avisos.append(("imagen sin carga diferida", r, src[:60]))
        for src in re.findall(r'<script\b[^>]*src="([^"]+)"', h, re.I):
            peso += tam(src, r)
        cab = h.split("</head>")[0]
        for tag in re.findall(r"<script\b[^>]*src=[^>]*>", cab, re.I):
            if " defer" not in tag and " async" not in tag:
                avisos.append(("script que bloquea la carga", r, tag[:80]))
        if peso > 400 * KB:
            avisos.append(("página de más de 400 KB", r, "%d KB" % (peso // KB)))
        pesos[r] = peso
    nota = max(0, round(100 - 100 * len({a[1] for a in avisos}) / max(1, len(pesos))))
    return pesos, avisos, nota


def main():
    pesos, avisos, nota = revisar()
    media = sum(pesos.values()) // max(1, len(pesos)) // KB
    mayor = max(pesos, key=pesos.get) if pesos else ""
    tipos = Counter(a[0] for a in avisos)
    resumen = "%d páginas · peso medio %d KB · la más pesada %s (%d KB) · nota velocidad %d/100%s" % (
        len(pesos), media, mayor, pesos.get(mayor, 0) // KB, nota,
        "".join(" · %d %s" % (n, t) for t, n in tipos.most_common()))
    print(resumen)
    from comun import firebase
    db = firebase()
    if db is not None:
        db.collection("panel").document("velocidad").set({
            "fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen, "nota": nota, "peso_medio_kb": media,
            "avisos": [{"tipo": a, "pagina": p, "detalle": str(d)} for a, p, d in avisos[:60]]})


if __name__ == "__main__":
    main()
