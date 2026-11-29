# -*- coding: utf-8 -*-
"""Pruebas A/B de RealTribu: la web ensena a cada visitante una version y cuenta que version consigue mas registros.

Lo usan el motor de DISENO (colores y boton) y el motor de PSICOLOGIA (frases de la portada).
Cada prueba compara la version ganadora actual con una nueva. Cuando hay datos suficientes,
la mejor se queda y entra la siguiente idea. Todo se guarda en Firebase:
- sistema/ab        -> lo que la web lee (prueba activa de texto y de diseno)
- panel/pruebas_*   -> resultados e historia para el dueno
"""
import math
import time
from datetime import datetime, timezone

AHORA = datetime.now(timezone.utc)
MIN_VISITAS = 150      # visitas por version antes de decidir
MAX_DIAS = 21          # si no hay ganador claro en 3 semanas, se queda la que vaya mejor
Z_CONFIANZA = 1.65     # 90 % de confianza


def tasa(v):
    """Puntuacion de una version: registros valen 3, abrir el registro vale 1 (asi decide antes con poco trafico)."""
    return (v.get("abre_registro", 0) + 3 * v.get("registro", 0) + 5 * v.get("pago", 0)) / max(1, v.get("visita", 0))


def z(a, b):
    """Diferencia entre dos versiones en desviaciones tipicas (sobre la tasa de abrir registro)."""
    na, nb = a.get("visita", 0), b.get("visita", 0)
    if na < 1 or nb < 1:
        return 0
    pa, pb = a.get("abre_registro", 0) / na, b.get("abre_registro", 0) / nb
    p = (a.get("abre_registro", 0) + b.get("abre_registro", 0)) / (na + nb)
    se = math.sqrt(max(p * (1 - p) * (1 / na + 1 / nb), 1e-12))
    return (pb - pa) / se


def medir(db, clave, prueba):
    """Cuenta visitas, registros y pagos de cada version de la prueba activa."""
    cuentas = {v["k"]: {"visita": 0, "abre_registro": 0, "registro": 0, "abre_premium": 0, "pago": 0} for v in prueba["variantes"]}
    marca = "%s:%s:" % (clave, prueba["id"])
    for e in db.collection("eventos").where("d", ">=", prueba["inicio"]).stream():
        x = e.to_dict() or {}
        for parte in (x.get("v") or "").split("|"):
            if parte.startswith(marca):
                k = parte[len(marca):]
                if k in cuentas and x.get("t") in cuentas[k]:
                    cuentas[k][x["t"]] += 1
    return cuentas


def avanzar(db, clave, biblioteca, nombre):
    """Revisa la prueba de 'clave' ('t' texto o 'd' diseno), decide si hay ganadora y arranca la siguiente."""
    campo = "texto" if clave == "t" else "diseno"
    ab_ref = db.collection("sistema").document("ab")
    ab = (ab_ref.get().to_dict() or {}) if ab_ref.get().exists else {}
    panel_ref = db.collection("panel").document("pruebas_" + campo)
    panel = (panel_ref.get().to_dict() or {}) if panel_ref.get().exists else {}
    ganadora = panel.get("ganadora") or biblioteca[0]["k"]
    probadas = set(panel.get("probadas") or [ganadora])
    historia = panel.get("historia") or []
    prueba = ab.get(campo)
    lib = {v["k"]: v for v in biblioteca}
    if ganadora not in lib:
        ganadora = biblioteca[0]["k"]
    nota = ""

    if prueba and prueba.get("variantes"):
        cuentas = medir(db, clave, prueba)
        a, b = prueba["variantes"][0]["k"], prueba["variantes"][1]["k"]
        ca, cb = cuentas[a], cuentas[b]
        dias = (AHORA - datetime.fromisoformat(prueba["inicio"] + "T00:00:00+00:00")).days
        zz = z(ca, cb)
        listo = min(ca["visita"], cb["visita"]) >= MIN_VISITAS and abs(zz) >= Z_CONFIANZA
        if listo or dias >= MAX_DIAS:
            gana = b if tasa(cb) > tasa(ca) else a
            mejora = (tasa(cuentas[gana]) / max(1e-9, tasa(cuentas[a if gana == b else b])) - 1) * 100
            historia.insert(0, {"fecha": AHORA.strftime("%Y-%m-%d"), "a": a, "b": b, "gana": gana,
                                "a_datos": ca, "b_datos": cb, "dias": dias,
                                "leccion": "%s: gana «%s» (%s) %s" % (nombre, lib.get(gana, {}).get("nombre", gana),
                                                                     lib.get(gana, {}).get("principio", ""),
                                                                     ("con un %+.0f %%" % mejora) if min(ca["visita"], cb["visita"]) else "por tiempo")})
            ganadora = gana
            prueba = None
            nota = historia[0]["leccion"]
        else:
            nota = "%s en marcha (día %d): «%s» %d visitas / %d registros abiertos vs «%s» %d / %d" % (
                nombre, dias, lib.get(a, {}).get("nombre", a), ca["visita"], ca["abre_registro"],
                lib.get(b, {}).get("nombre", b), cb["visita"], cb["abre_registro"])

    if not prueba:
        siguientes = [v for v in biblioteca if v["k"] not in probadas and v["k"] != ganadora]
        if not siguientes:  # todas probadas: se vuelve a empezar por las que no ganaron
            probadas = {ganadora}
            siguientes = [v for v in biblioteca if v["k"] != ganadora]
        retadora = siguientes[0]
        probadas.add(retadora["k"])
        prueba = {"id": "%s%d" % (clave, int(time.time()) % 100000), "inicio": AHORA.strftime("%Y-%m-%d"),
                  "variantes": [lib[ganadora], retadora]}
        ab_ref.set({campo: prueba}, merge=True)
        nota = (nota + " · " if nota else "") + "Nueva prueba: «%s» contra «%s» (%s)" % (
            lib[ganadora].get("nombre"), retadora.get("nombre"), retadora.get("principio", ""))

    panel_ref.set({"fecha": AHORA.isoformat(), "ganadora": ganadora, "probadas": sorted(probadas),
                   "historia": historia[:30], "resumen": nota})
    print(nota)
    return nota, historia
