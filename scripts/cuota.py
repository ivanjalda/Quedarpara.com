# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE CONSUMO DEL PLAN GRATIS DE FIREBASE (cada dia).

RealTribu funciona en el plan gratis de Firebase (Spark). Si se pasa de sus limites, la web deja de guardar
perfiles, fotos y mensajes hasta el dia siguiente: se perderian altas y ventas. Este motor mide cada dia:
- documentos por coleccion y su crecimiento respecto al dia anterior,
- espacio ocupado estimado (las fotos van dentro de Firestore y son lo que mas ocupa) frente a 1 GiB,
- escrituras del dia estimadas (eventos, perfiles y mensajes) frente a 20.000 al dia,
- en cuantos dias se llegaria al limite de espacio al ritmo actual.
Avisa al dueño por Telegram solo al pasar del 70 % de algun limite (una vez por umbral). Resultado en panel/cuota.
Lee poco: cuenta con consultas de recuento y mide el tamaño con una muestra de 100 documentos por coleccion.
"""
import json
import time
from datetime import datetime, timezone

import tg

LIMITE_BYTES = 1024 ** 3
LIMITE_ESCRITURAS = 20000
COLECCIONES = ["perfiles", "fotos", "privadas", "quedadas", "chats", "eventos", "telegram", "solicitudes",
               "vinculos", "preguntas", "denuncias", "busquedas", "faq", "panel", "sistema", "historia_gestion"]
MUESTRA = 100
HOY_MS = int(time.time() * 1000)


def contar(q):
    try:
        r = q.count().get()
        return int(r[0][0].value)
    except Exception:
        return sum(1 for _ in q.stream())


def tam_doc(d):
    return len(json.dumps(d.to_dict() or {}, default=str, ensure_ascii=False).encode("utf-8")) + len(d.id) + 32


def medir(db):
    filas, total_bytes = {}, 0
    for c in COLECCIONES:
        n = contar(db.collection(c))
        muestra = [tam_doc(d) for d in db.collection(c).limit(MUESTRA).stream()] if n else []
        media = sum(muestra) / len(muestra) if muestra else 0
        filas[c] = {"docs": n, "bytes": int(n * media)}
        total_bytes += n * media
    try:
        msj = contar(db.collection_group("mensajes"))
    except Exception:
        msj = 0
    filas["mensajes"] = {"docs": msj, "bytes": msj * 300}
    total_bytes += msj * 300
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    escrituras = (contar(db.collection("eventos").where("d", "==", hoy)) +
                  contar(db.collection("perfiles").where("actualizado", ">", HOY_MS - 86400000)))
    return filas, int(total_bytes), escrituras


def main():
    from comun import firebase
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    filas, bytes_, escrituras = medir(db)
    ref = db.collection("sistema").document("cuota")
    antes = ref.get().to_dict() or {}
    crec = bytes_ - antes.get("bytes", bytes_)
    dias = int((LIMITE_BYTES - bytes_) / crec) if crec > 0 else None
    pct_esp, pct_esc = 100.0 * bytes_ / LIMITE_BYTES, 100.0 * escrituras / LIMITE_ESCRITURAS
    mayor = sorted(filas.items(), key=lambda x: -x[1]["bytes"])[:3]
    resumen = "espacio %.1f MB de 1024 (%.1f %%) · escrituras hoy ~%d de 20.000 (%.1f %%) · %s · más pesado: %s" % (
        bytes_ / 1048576.0, pct_esp, escrituras, pct_esc,
        ("límite de espacio en ~%d días" % dias) if dias is not None else "sin crecimiento medible",
        ", ".join("%s %.1f MB" % (c, f["bytes"] / 1048576.0) for c, f in mayor))
    avisados = set(antes.get("avisados", []))
    nuevos = [u for u, p in (("espacio70", pct_esp), ("escrituras70", pct_esc), ("espacio90", pct_esp), ("escrituras90", pct_esc))
              if p >= int(u[-2:]) and u not in avisados]
    if nuevos and tg.token():
        tg.avisar_dueno(db, "⚠️ <b>RealTribu · plan gratis de Firebase</b>\n%s\nConviene reducir el tamaño de las fotos o pasar al plan de pago (te lo pregunto antes)." % tg.esc(resumen))
        avisados |= set(nuevos)
    ref.set({"bytes": bytes_, "fecha": HOY_MS, "avisados": sorted(avisados)})
    db.collection("panel").document("cuota").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                  "bytes": bytes_, "pct_espacio": round(pct_esp, 2), "escrituras": escrituras,
                                                  "pct_escrituras": round(pct_esc, 2), "dias_hasta_limite": dias, "colecciones": filas})
    print(resumen)


if __name__ == "__main__":
    main()
