# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DEL ESCAPARATE DE QUEDADAS (cada hora).

Mejora nº 1 del estudio de competencia (Meetup y Eventbrite ensenan eventos de la ciudad nada mas entrar):
publica quedadas.json con las quedadas REALES de los proximos 30 dias para que la portada las ensene
a quien aun no tiene cuenta. Solo datos publicos y sin personas: plan, seccion, ciudad, pais, fecha, hora,
plazas, plazas ocupadas y tipo. Nunca el lugar exacto, la descripcion, el nombre ni el id de nadie.
Se salta las de perfiles ocultados por moderacion. Nunca inventa quedadas: si no hay, la portada dice
«Se el primero en tu ciudad». Solo guarda el archivo si cambia. Mide: quedadas publicadas por pais (panel/escaparate).
"""
import json
import os
from collections import Counter
from datetime import datetime, timedelta, timezone

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ARCHIVO = "quedadas.json"
CAMPOS = ("plan", "seccion", "ciudad", "pais", "fecha", "hora", "plazas", "tipo")


def publicas(docs, ocultos, hoy, hasta):
    out = []
    for x in docs:
        if not x.get("plan") or not x.get("ciudad") or not (hoy <= (x.get("fecha") or "") <= hasta):
            continue
        if x.get("creador") in ocultos or x.get("oculto") or x.get("cancelada"):
            continue
        q = {k: x.get(k) for k in CAMPOS}
        q["ciudad"] = str(q["ciudad"])[:40]
        q["pais"] = q.get("pais") or "es"
        q["ocupadas"] = len(x.get("apuntados") or [])
        out.append(q)
    out.sort(key=lambda q: (q["fecha"], q.get("hora") or ""))
    return out[:200]


def main():
    from comun import firebase, subir
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    ahora = datetime.now(timezone.utc)
    hoy, hasta = ahora.strftime("%Y-%m-%d"), (ahora + timedelta(days=30)).strftime("%Y-%m-%d")
    docs = [d.to_dict() or {} for d in db.collection("quedadas").where("fecha", ">=", hoy).stream()]
    ocultos = {d.id for d in db.collection("perfiles").where("oculto", "==", True).stream()}
    lista = publicas(docs, ocultos, hoy, hasta)
    datos = json.dumps({"quedadas": lista}, ensure_ascii=False, separators=(",", ":"))
    ruta = os.path.join(RAIZ, ARCHIVO)
    viejo = open(ruta, encoding="utf-8").read() if os.path.exists(ruta) else ""
    if datos != viejo:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(datos)
        subir("Escaparate: %d quedadas reales en la portada" % len(lista), [ARCHIVO])
    por_pais = Counter(q["pais"] for q in lista)
    resumen = "%d quedadas reales en la portada (%s)" % (len(lista), ", ".join("%s %d" % p for p in por_pais.most_common()) or "ninguna todavía")
    db.collection("panel").document("escaparate").set({"fecha": ahora.isoformat(), "resumen": resumen, "total": len(lista), "por_pais": dict(por_pais)})
    print(resumen)


if __name__ == "__main__":
    main()
