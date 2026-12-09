# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE TEMAS DEL ASISTENTE (cada dia).

El asistente Tribu guarda cada pregunta que no sabe contestar (coleccion preguntas) y el motor de soporte
se la pasa al dueño una a una. Este motor mira el conjunto de los ultimos 30 dias:
- cuantas preguntas sin saber responder hay y que parte ya tiene respuesta (/r),
- los temas que mas se repiten (palabras clave en ES y EN),
- las 5 preguntas pendientes que mas gente comparte, para responder primero las que mas ventas pueden salvar.
Resultado en panel/asistente; un resumen semanal (lunes) al Telegram del dueño. No cambia nada.
"""
import re
import time
import unicodedata
from collections import Counter
from datetime import datetime, timezone

import tg

AHORA_MS = int(time.time() * 1000)
VACIAS = set("""a al algo como con cual cuando de del donde el ella en es esta este esto hay la las le lo los me mi mis
muy no o para pero por puedo que se si sin su sus te tengo tu un una uno y ya yo quiero hola gracias
the a an and are can do does for from have how i if in is it me my no not of on or the to what when where who why
with you your hi hello thanks please""".split())


COMUNES = {"premi", "realt", "tribu", "web", "app"}


def norm(t):
    t = unicodedata.normalize("NFD", (t or "").lower()).encode("ascii", "ignore").decode()
    # raiz corta (cancelo/cancelar/cancel -> cance) para juntar la misma duda en ES y EN
    return [w[:5] for w in re.findall(r"[a-z0-9]{3,}", t) if w not in VACIAS]


def analizar(docs):
    total = respondidas = 0
    temas, pendientes, palabra = Counter(), [], {}
    for x in docs:
        total += 1
        pal = norm(x.get("texto"))
        for w in re.findall(r"[a-z0-9]{3,}", unicodedata.normalize("NFD", (x.get("texto") or "").lower()).encode("ascii", "ignore").decode()):
            palabra.setdefault(w[:5], Counter())[w] += 1
        temas.update(set(pal))
        if x.get("respondida"):
            respondidas += 1
        else:
            pendientes.append((x.get("texto", "")[:160], set(pal)))
    grupos = []  # [representante, palabras, veces]
    for texto, pal in pendientes:
        clave = pal - COMUNES
        for g in grupos:
            if clave and g[1] and len(clave & g[1]) / float(len(clave | g[1])) >= 0.34:
                g[2] += 1
                break
        else:
            grupos.append([texto, clave, 1])
    top = [{"veces": g[2], "pregunta": g[0]} for g in sorted(grupos, key=lambda g: -g[2])[:5]]
    legibles = [(palabra[r].most_common(1)[0][0] if r in palabra else r, n) for r, n in temas.most_common(8)]
    return total, respondidas, legibles, top


def main():
    from comun import firebase
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    docs = [d.to_dict() or {} for d in db.collection("preguntas").where("fecha", ">", AHORA_MS - 30 * 86400000).stream()]
    total, resp, temas, top = analizar(docs)
    pct = round(100.0 * resp / total) if total else 0
    resumen = "%d preguntas sin respuesta automática en 30 días · %d %% ya respondidas por ti · temas: %s" % (
        total, pct, ", ".join("%s %d" % t for t in temas) or "ninguno")
    db.collection("panel").document("asistente").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                      "total": total, "pct_respondidas": pct, "temas": dict(temas), "prioridad": top})
    if datetime.now(timezone.utc).weekday() == 0 and top and tg.token():
        lineas = ["🤖 <b>RealTribu · lo que más preguntan al asistente</b>", tg.esc(resumen), "", "Responde primero:"]
        lineas += ["• (%d) %s" % (t["veces"], tg.esc(t["pregunta"])) for t in top]
        tg.avisar_dueno(db, "\n".join(lineas))
    print(resumen)


if __name__ == "__main__":
    main()
