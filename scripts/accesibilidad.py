# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE ACCESIBILIDAD (cada dia).

Una web que se puede usar con lector de pantalla, teclado o letra grande llega a mas gente y Google la premia.
Revisa todas las paginas publicas:
- idioma de la pagina declarado (<html lang>), y zoom permitido en movil,
- imagenes sin texto alternativo (alt),
- botones y enlaces sin texto ni etiqueta,
- campos de formulario sin etiqueta, placeholder ni aria-label.
Mide: avisos por tipo y nota 0-100 (panel/accesibilidad). El contraste de colores ya lo mide el motor de diseno.
"""
import re
from collections import Counter
from datetime import datetime, timezone

from paginas import leer, paginas


def sin_texto(html_interno):
    return not re.sub(r"<[^>]+>|&nbsp;|\s", "", html_interno)


def revisar():
    avisos, n = [], 0
    for r in paginas():
        h = re.sub(r"<script\b.*?</script>", "", leer(r), flags=re.S | re.I)
        n += 1
        if not re.search(r'<html[^>]*\blang="(es|en)', h):
            avisos.append(("sin idioma declarado", r, ""))
        if re.search(r'user-scalable=no|maximum-scale=1[^0-9.]', h):
            avisos.append(("no deja hacer zoom en el móvil", r, ""))
        for img in re.findall(r"<img\b[^>]*>", h, re.I):
            if not re.search(r'\balt="', img):
                avisos.append(("imagen sin texto alternativo", r, img[:70]))
        for tag, cont in re.findall(r"<(button|a)\b([^>]*>.*?)</\1>", h, re.S | re.I):
            attrs, interno = cont.split(">", 1)
            if sin_texto(interno) and "aria-label" not in attrs and "title=" not in attrs and "data-i18n" not in attrs and "<img" not in interno:
                avisos.append(("%s sin texto" % ("botón" if tag.lower() == "button" else "enlace"), r, attrs[:60]))
        for m in re.finditer(r"<(?:input|textarea|select)\b[^>]*>", h, re.I):
            inp, antes = m.group(0), h[:m.start()]
            if re.search(r'type="(hidden|submit|button|checkbox|radio)"|\shidden[\s>]', inp):
                continue
            if antes.rfind("<label") > antes.rfind("</label>"):
                continue  # campo dentro de su etiqueta
            iid = (re.search(r'\bid="([^"]+)"', inp) or [None, ""])[1]
            if not re.search(r"placeholder=|aria-label=|title=", inp) and not (iid and 'for="%s"' % iid in h):
                avisos.append(("campo sin etiqueta", r, inp[:70]))
    nota = max(0, round(100 - 100 * len({a[1] for a in avisos}) / max(1, n)))
    return n, avisos, nota


def main():
    n, avisos, nota = revisar()
    tipos = Counter(a[0] for a in avisos)
    resumen = "%d páginas · nota accesibilidad %d/100%s" % (n, nota, "".join(" · %d %s" % (c, t) for t, c in tipos.most_common()))
    print(resumen)
    from comun import firebase
    db = firebase()
    if db is not None:
        db.collection("panel").document("accesibilidad").set({
            "fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen, "nota": nota,
            "avisos": [{"tipo": a, "pagina": p, "detalle": str(d)} for a, p, d in avisos[:60]]})


if __name__ == "__main__":
    main()
