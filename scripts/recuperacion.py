# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE RECUPERACION DE PAGOS SIN TERMINAR (cada hora).

Lee en Stripe (llave de solo lectura) los pagos de Premium que se empezaron y caducaron sin pagar
en los ultimos 7 dias. Si esa persona no es Premium y tiene su Telegram conectado, le manda UN solo
recordatorio amable con el enlace a Premium (nunca dos, nunca a quien ya pago).
No crea ni cambia nada en Stripe. Mide: pagos sin terminar, recordatorios y cuantos pagaron despues (panel/recuperacion).
"""
import os
import time
from datetime import datetime, timezone

import tg

H = 3600000
AHORA = int(time.time())
TX = {
    "es": ("💎 Te quedaste a un paso de RealTribu Premium. Con Premium tienes las 14 secciones, el modo incógnito "
           "y ves quién quiere quedar contigo. Si tuviste alguna duda con el pago, responde a este mensaje y te ayudamos.",
           "Terminar mi Premium"),
    "en": ("💎 You were one step away from RealTribu Premium: all 14 sections, incognito mode and seeing who wants to meet you. "
           "If something went wrong with the payment, just reply to this message and we'll help.",
           "Finish my Premium"),
}


def sin_terminar(stripe, enlace, dias=7):
    """Devuelve {uid: fecha} de pagos caducados sin pagar en los ultimos dias."""
    res, desde = {}, None
    while True:
        p = {"payment_link": enlace, "limit": 100, "status": "expired", "created[gte]": AHORA - dias * 86400}
        if desde:
            p["starting_after"] = desde
        j = stripe("checkout/sessions", p)
        for s in j.get("data", []):
            uid = (s.get("client_reference_id") or "").strip()
            if uid and uid not in res:
                res[uid] = s.get("created", 0)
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
    abandonos = sin_terminar(premium.stripe, premium.ENLACE)
    vinc = tg.vinculados(db) if tg.token() else {}
    enviados = recuperados = 0
    for uid in abandonos:
        perfil = (db.collection("perfiles").document(uid).get().to_dict() or {})
        x = vinc.get(uid) or {}
        if perfil.get("premium") is True:
            if x.get("recuperacion_enviada"):
                recuperados += 1
            continue
        if x.get("chat") and not x.get("recuperacion_enviada"):
            texto, boton = TX["en" if x.get("lang") == "en" else "es"]
            if tg.enviar(x["chat"], texto, boton, tg.WEB + "#premium"):
                db.collection("telegram").document(uid).set({"recuperacion_enviada": int(time.time() * 1000)}, merge=True)
                enviados += 1
    resumen = "%d pagos sin terminar (7 días) · %d recordatorios enviados · %d pagaron después del recordatorio" % (len(abandonos), enviados, recuperados)
    db.collection("panel").document("recuperacion").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                         "abandonos": len(abandonos), "enviados": enviados, "recuperados": recuperados})
    print(resumen)


if __name__ == "__main__":
    main()
