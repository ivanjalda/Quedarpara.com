# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE BAJAS Y SUS MOTIVOS (cada dia).

Lee en Stripe (solo lectura) las suscripciones Premium canceladas y el motivo que dio el cliente
(si lo dio al cancelar). Cuenta bajas de los ultimos 30 dias, motivos y cuanto tiempo duraron,
avisa al dueño por Telegram solo cuando hay bajas nuevas y deja el resumen en panel/bajas
para que los motores de mejora y psicologia sepan que arreglar. No cambia nada en Stripe.
"""
import os
import time
from collections import Counter
from datetime import datetime, timezone

import tg

AHORA = int(time.time())
MOTIVO = {"too_expensive": "le parece caro", "missing_features": "le faltan funciones", "unused": "no lo usa",
          "low_quality": "calidad baja", "too_complex": "demasiado complicado", "switched_service": "se fue a otro servicio",
          "customer_service": "atención al cliente", "other": "otro motivo", None: "sin motivo"}


def bajas(stripe, enlace, dias=30):
    res, desde, vistos = [], None, set()
    while True:
        p = {"payment_link": enlace, "limit": 100, "status": "complete", "expand[]": "data.subscription"}
        if desde:
            p["starting_after"] = desde
        j = stripe("checkout/sessions", p)
        for s in j.get("data", []):
            sub = s.get("subscription")
            if not isinstance(sub, dict) or sub.get("id") in vistos:
                continue
            vistos.add(sub.get("id"))
            fin = sub.get("canceled_at") or sub.get("ended_at")
            if sub.get("status") == "canceled" and fin and fin >= AHORA - dias * 86400:
                cd = sub.get("cancellation_details") or {}
                res.append({"id": sub["id"], "fin": fin, "dias": int((fin - (sub.get("start_date") or fin)) / 86400),
                            "motivo": MOTIVO.get(cd.get("feedback"), "otro motivo"), "comentario": (cd.get("comment") or "")[:200]})
        if not j.get("has_more") or not j.get("data"):
            break
        desde = j["data"][-1]["id"]
    return res


def main():
    from comun import firebase
    if not os.environ.get("STRIPE_KEY"):
        print("Falta STRIPE_KEY (solo lectura). No se hace nada.")
        return
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    import premium
    lista = bajas(premium.stripe, premium.ENLACE)
    ref = db.collection("sistema").document("bajas")
    avisadas = set((ref.get().to_dict() or {}).get("avisadas", []))
    nuevas = [b for b in lista if b["id"] not in avisadas]
    motivos = Counter(b["motivo"] for b in lista)
    media = round(sum(b["dias"] for b in lista) / len(lista)) if lista else 0
    resumen = "%d bajas en 30 días · duran de media %d días · motivos: %s" % (
        len(lista), media, ", ".join("%s %d" % m for m in motivos.most_common()) or "ninguno")
    if nuevas and tg.token():
        lineas = ["📉 <b>RealTribu · bajas de Premium</b>"] + ["• %s tras %d días%s" % (
            b["motivo"], b["dias"], (": «%s»" % tg.esc(b["comentario"])) if b["comentario"] else "") for b in nuevas[:10]]
        if tg.avisar_dueno(db, "\n".join(lineas)):
            ref.set({"avisadas": sorted(avisadas | {b["id"] for b in nuevas})[-500:]}, merge=True)
    db.collection("panel").document("bajas").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                  "bajas": len(lista), "media_dias": media, "motivos": dict(motivos)})
    print(resumen)


if __name__ == "__main__":
    main()
