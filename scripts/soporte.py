# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE SOPORTE Y SOLUCION DE PROBLEMAS (cada hora).

- Atencion al cliente: las preguntas que el asistente de la web no supo contestar le llegan al dueno
  por Telegram con un codigo. El dueno responde "/r CODIGO respuesta" y el asistente lo aprende para siempre.
- Seguridad: si 3 personas distintas denuncian un perfil, se oculta solo y se avisa al dueno.
- Limpieza: borra quedadas de hace mas de 30 dias, codigos de Telegram caducados y datos de visitas antiguos.
Deja un informe en Firebase (panel/soporte).
"""
import time
from datetime import datetime, timedelta, timezone

import tg
from comun import firebase

AHORA = datetime.now(timezone.utc)
AHORA_MS = int(time.time() * 1000)
DENUNCIAS_PARA_OCULTAR = 3


def preguntas(db):
    nuevas = []
    for d in db.collection("preguntas").order_by("fecha", direction="DESCENDING").limit(100).stream():
        x = d.to_dict() or {}
        if not x.get("avisada") and not x.get("respondida"):
            nuevas.append((d, x))
    if not nuevas:
        return 0
    lineas = ["❓ <b>Preguntas de clientes sin respuesta</b>", "Para responder escribe: /r CÓDIGO tu respuesta", ""]
    for d, x in nuevas[:15]:
        lineas.append("• <code>%s</code> (%s) %s" % (d.id, x.get("idioma", "es"), tg.esc(x.get("texto", "")[:200])))
    if tg.avisar_dueno(db, "\n".join(lineas)):
        for d, _ in nuevas[:15]:
            d.reference.set({"avisada": True}, merge=True)
    return len(nuevas)


def denuncias(db):
    por_perfil = {}
    for d in db.collection("denuncias").stream():
        x = d.to_dict() or {}
        if x.get("sobre") and x.get("de"):
            por_perfil.setdefault(x["sobre"], set()).add(x["de"])
    ocultados = []
    for uid, quienes in por_perfil.items():
        if len(quienes) < DENUNCIAS_PARA_OCULTAR:
            continue
        ref = db.collection("perfiles").document(uid)
        p = ref.get()
        if p.exists and not (p.to_dict() or {}).get("oculto"):
            ref.set({"oculto": True, "oculto_motivo": "%d denuncias" % len(quienes)}, merge=True)
            ocultados.append(((p.to_dict() or {}).get("nick") or uid, len(quienes)))
    if ocultados:
        tg.avisar_dueno(db, "🛡️ Perfiles ocultados por denuncias:\n" + "\n".join("• %s (%d denuncias)" % (tg.esc(n), k) for n, k in ocultados))
    return len(ocultados), len(por_perfil)


def limpiar(db):
    n = 0
    hace30 = (AHORA - timedelta(days=30)).strftime("%Y-%m-%d")
    for d in db.collection("quedadas").where("fecha", "<", hace30).limit(200).stream():
        d.reference.delete()
        n += 1
    for d in db.collection("vinculos").where("creado", "<", AHORA_MS - 86400000).limit(200).stream():
        d.reference.delete()
        n += 1
    hace90 = (AHORA - timedelta(days=90)).strftime("%Y-%m-%d")
    for d in db.collection("eventos").where("d", "<", hace90).limit(400).stream():
        d.reference.delete()
        n += 1
    return n


def main():
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    n_preg = preguntas(db)
    n_ocul, n_den = denuncias(db)
    n_limp = limpiar(db)
    resumen = "%d preguntas nuevas enviadas al dueño · %d perfiles ocultados (%d con denuncias) · %d datos viejos limpiados" % (
        n_preg, n_ocul, n_den, n_limp)
    db.collection("panel").document("soporte").set({"fecha": AHORA.isoformat(), "resumen": resumen, "telegram": bool(tg.token())})
    print(resumen)


if __name__ == "__main__":
    main()
