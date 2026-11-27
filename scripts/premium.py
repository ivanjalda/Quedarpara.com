# -*- coding: utf-8 -*-
"""QuedarPara - activa y desactiva Premium segun los pagos de Stripe.

Cada hora (GitHub Actions):
1. Lee en Stripe los pagos del enlace "QuedarPara Premium".
2. Cada pago lleva el numero de usuario de la web (client_reference_id).
3. Si su suscripcion esta activa -> premium = true en su perfil.
   Si la ha cancelado o no paga -> premium = false.
4. Guarda un resumen en Firebase (panel/premium) para el panel del dueno.

Llaves (GitHub -> Settings -> Secrets and variables -> Actions):
  STRIPE_KEY       llave restringida de Stripe, solo lectura
  FIREBASE_CUENTA  contenido del archivo de cuenta de servicio de Firebase
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ENLACE = "plink_1UgAUOLJVU4oTPuXyi6cDOre"  # enlace de pago QuedarPara Premium
ACTIVAS = {"active", "trialing", "past_due"}


def stripe(ruta, params):
    url = "https://api.stripe.com/v1/" + ruta + "?" + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["STRIPE_KEY"].strip()})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def pagos():
    """Devuelve {uid: estado_suscripcion} con el estado mas reciente de cada usuario."""
    estado, desde = {}, None
    while True:
        p = {"payment_link": ENLACE, "limit": 100, "status": "complete", "expand[]": "data.subscription"}
        if desde:
            p["starting_after"] = desde
        j = stripe("checkout/sessions", p)
        for s in j.get("data", []):
            uid = (s.get("client_reference_id") or "").strip()
            sub = s.get("subscription") or {}
            st = sub.get("status") if isinstance(sub, dict) else None
            if not uid or not st:
                continue
            # la sesion mas reciente llega primero: si ya tenemos una activa, se queda
            if uid not in estado or (st in ACTIVAS and estado[uid] not in ACTIVAS):
                estado[uid] = st
        if not j.get("has_more") or not j.get("data"):
            break
        desde = j["data"][-1]["id"]
    return estado


def main():
    if not os.environ.get("STRIPE_KEY") or not os.environ.get("FIREBASE_CUENTA"):
        print("Faltan las llaves STRIPE_KEY o FIREBASE_CUENTA. No se cambia nada.")
        return
    import firebase_admin
    from firebase_admin import credentials, firestore

    firebase_admin.initialize_app(credentials.Certificate(json.loads(os.environ["FIREBASE_CUENTA"])))
    db = firestore.client()

    estado = pagos()
    activos = {u for u, s in estado.items() if s in ACTIVAS}
    print("Pagos encontrados: %d usuarios, %d con Premium activo" % (len(estado), len(activos)))

    cambios = 0
    # activar a quien paga
    for uid in activos:
        ref = db.collection("perfiles").document(uid)
        doc = ref.get()
        if not doc.exists or doc.to_dict().get("premium") is not True:
            ref.set({"premium": True, "premium_desde": datetime.now(timezone.utc).isoformat()}, merge=True)
            cambios += 1
            print("Premium activado:", uid[:6] + "...")
    # desactivar a quien ya no paga
    for doc in db.collection("perfiles").where("premium", "==", True).stream():
        if doc.id not in activos:
            doc.reference.set({"premium": False}, merge=True)
            cambios += 1
            print("Premium desactivado:", doc.id[:6] + "...")

    db.collection("panel").document("premium").set({
        "activos": len(activos),
        "ingresos_mes_eur": len(activos) * 5,
        "revisado": datetime.now(timezone.utc).isoformat(),
    })
    print("Listo. Cambios: %d" % cambios)


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("ERROR:", ex)
        sys.exit(1)
