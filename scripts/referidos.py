# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE REFERIDOS (cada dia).

Cada persona tiene en «Mi cuenta» su enlace realtribu.com/?ref=CODIGO (los 10 primeros caracteres de su id).
Quien se da de alta desde ese enlace guarda ref=CODIGO en su perfil. Este motor:
- cuenta altas por invitacion (total, ultimos 30 dias) y cuantas de ellas son Premium,
- da las gracias por Telegram a quien invito (si lo tiene conectado), una vez por cada amigo nuevo,
- deja el ranking de quienes mas invitan (sin nombres, solo numeros) en panel/referidos.
No regala nada: cualquier premio por invitar toca cobros y espera el si del dueño.
"""
import time
from collections import Counter
from datetime import datetime, timezone

import tg

AHORA_MS = int(time.time() * 1000)
TX = {"es": "🎉 ¡Alguien se ha unido a RealTribu con tu enlace! Ya sois %d gracias a ti. Cuanta más gente de tu ciudad, más planes salen.",
      "en": "🎉 Someone joined RealTribu with your link! That's %d thanks to you. The more people from your city, the more plans happen."}


def main():
    from comun import firebase
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    perfiles = {d.id: (d.to_dict() or {}) for d in db.collection("perfiles").stream()}
    codigo = {uid[:10]: uid for uid in perfiles}
    por_invitador, total, ult30, premium = Counter(), 0, 0, 0
    for uid, p in perfiles.items():
        r = p.get("ref")
        if not r or r not in codigo or codigo[r] == uid:
            continue
        total += 1
        por_invitador[codigo[r]] += 1
        ult30 += 1 if (p.get("creado") or 0) > AHORA_MS - 30 * 86400000 else 0
        premium += 1 if p.get("premium") is True else 0
    vinc = tg.vinculados(db) if tg.token() else {}
    gracias = 0
    for inv, n in por_invitador.items():
        x = vinc.get(inv) or {}
        if x.get("chat") and n > (x.get("referidos_avisados") or 0):
            if tg.enviar(x["chat"], TX["en" if x.get("lang") == "en" else "es"] % n):
                db.collection("telegram").document(inv).set({"referidos_avisados": n}, merge=True)
                gracias += 1
    top = [n for _, n in por_invitador.most_common(10)]
    resumen = "%d altas por invitación (%d en 30 días, %d Premium) · %d personas invitan · %d gracias enviadas" % (
        total, ult30, premium, len(por_invitador), gracias)
    db.collection("panel").document("referidos").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                      "total": total, "ult30": ult30, "premium": premium, "top": top})
    print(resumen)


if __name__ == "__main__":
    main()
