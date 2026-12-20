# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE VALORACIONES DE QUEDADAS (cada dia).

Quien estuvo apuntado a una quedada puede valorarla de 1 a 5 estrellas en «Mis quedadas» (y decir que fallo si pone 1-2).
Este motor resume los ultimos 30 dias: nota media, cuantas valoraciones, media por plan y por ciudad,
y avisa al dueño por Telegram de cada valoracion de 1-2 estrellas nueva (con el comentario), para actuar rapido.
Resultado en panel/valoraciones. Las valoraciones solo las lee el dueño; aqui no salen nombres.
"""
import time
from collections import defaultdict
from datetime import datetime, timezone

import tg

AHORA_MS = int(time.time() * 1000)


def main():
    from comun import firebase
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    docs = list(db.collection("valoraciones").where("fecha", ">", AHORA_MS - 30 * 86400000).stream())
    plan, ciudad, todas = defaultdict(list), defaultdict(list), []
    malas = []
    for d in docs:
        x = d.to_dict() or {}
        n = x.get("estrellas")
        if not isinstance(n, int) or not 1 <= n <= 5:
            continue
        todas.append(n)
        plan[x.get("plan") or "?"].append(n)
        ciudad[(x.get("ciudad") or "?").strip().title()].append(n)
        if n <= 2 and not x.get("avisada"):
            malas.append((d, x))
    media = lambda l: round(sum(l) / float(len(l)), 2) if l else 0
    resumen = "%d valoraciones en 30 días · nota media %.1f/5 · %d de 1-2 estrellas" % (len(todas), media(todas), sum(1 for n in todas if n <= 2))
    if malas and tg.token():
        lineas = ["⭐ <b>RealTribu · quedadas mal valoradas</b>"] + ["• %d★ %s en %s%s" % (
            x["estrellas"], tg.esc(x.get("plan", "")), tg.esc(x.get("ciudad", "")),
            (": «%s»" % tg.esc(x.get("texto", "")[:200])) if x.get("texto") else "") for _, x in malas[:10]]
        if tg.avisar_dueno(db, "\n".join(lineas)):
            for d, _ in malas[:10]:
                d.reference.set({"avisada": True}, merge=True)
    db.collection("panel").document("valoraciones").set({
        "fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen, "total": len(todas), "media": media(todas),
        "por_plan": {k: media(v) for k, v in plan.items()}, "por_ciudad": {k: media(v) for k, v in ciudad.items()}})
    print(resumen)


if __name__ == "__main__":
    main()
