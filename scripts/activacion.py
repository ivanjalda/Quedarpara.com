# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE ACTIVACION DE NUEVOS USUARIOS (cada dia).

Quien se registra y no termina el perfil casi nunca vuelve. A las 24-72 h de registrarse, si a su perfil
le falta foto, texto o le quedan planes por elegir, le manda UN aviso personal por su Telegram (solo si lo conecto)
con lo que le falta y por que ayuda a que le escriban. Nunca mas de un aviso por persona.
Mide: perfiles incompletos, avisos enviados y cuantos completaron el perfil despues (panel/activacion).
"""
import time
from datetime import datetime, timezone

import tg

AHORA_MS = int(time.time() * 1000)
H = 3600000
TX = {
    "es": {"hola": "👋 ¡Hola, %s! Tu perfil de RealTribu está casi listo. Te falta: %s.\nLos perfiles completos reciben muchos más mensajes. Lo terminas en 1 minuto 👉",
           "foto": "una foto", "bio": "unas líneas sobre ti", "planes": "elegir tus planes", "y": " y ", "boton": "Completar mi perfil"},
    "en": {"hola": "👋 Hi %s! Your RealTribu profile is almost ready. Still missing: %s.\nComplete profiles get many more messages. It takes 1 minute 👉",
           "foto": "a photo", "bio": "a few lines about you", "planes": "picking your plans", "y": " and ", "boton": "Complete my profile"},
}


def faltas(p, t):
    f = []
    if not p.get("foto"):
        f.append(t["foto"])
    if len(str(p.get("bio") or "")) < 15:
        f.append(t["bio"])
    if len(p.get("planes") or []) < 2:
        f.append(t["planes"])
    return f


def main():
    from comun import firebase
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    vinc = tg.vinculados(db) if tg.token() else {}
    incompletos = enviados = completados = 0
    for d in db.collection("perfiles").where("creado", ">", AHORA_MS - 30 * 24 * H).stream():
        p = d.to_dict() or {}
        t = TX["en" if (vinc.get(d.id) or {}).get("lang") == "en" else "es"]
        f = faltas(p, t)
        x = vinc.get(d.id) or {}
        if x.get("activacion_enviada") and not f:
            completados += 1
        if not f:
            continue
        incompletos += 1
        edad_h = (AHORA_MS - p.get("creado", AHORA_MS)) / H
        if x.get("chat") and not x.get("activacion_enviada") and 24 <= edad_h <= 72:
            lista = t["y"].join([", ".join(f[:-1]), f[-1]] if len(f) > 1 else f)
            if tg.enviar(x["chat"], t["hola"] % (tg.esc(p.get("nick") or ""), lista), t["boton"], tg.WEB + "#cuenta"):
                db.collection("telegram").document(d.id).set({"activacion_enviada": AHORA_MS}, merge=True)
                enviados += 1
    resumen = "%d perfiles incompletos (últimos 30 días) · %d avisos enviados hoy · %d completaron tras el aviso" % (incompletos, enviados, completados)
    db.collection("panel").document("activacion").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                       "incompletos": incompletos, "enviados": enviados, "completados": completados})
    print(resumen)


if __name__ == "__main__":
    main()
