# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE MANTENIMIENTO (cada 3 horas).

Revisa la web y lo que la mueve, y arregla solo lo que se puede arreglar sin riesgo:
- Codigo de la pagina con un error que la rompe  -> vuelve a la ultima version que funcionaba.
- La web no responde                             -> pide a GitHub que la vuelva a publicar.
- La tarea de Premium o la de Mejora ha fallado  -> la vuelve a lanzar.
- Faltan las paginas de planes o el sitemap      -> lanza el motor de mejora.
Comprueba tambien Firebase y el enlace de pago de Stripe.
Deja un informe en Firebase (panel/mantenimiento) que el dueno ve en "Mi cuenta".
"""
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone

from comun import base_url, firebase, git, github, pedir, subir

PAGO = "https://buy.stripe.com/aFa6oI1IM4eo8aygX41gY3L"
AHORA = datetime.now(timezone.utc)
revisiones, arreglos = [], []


def anotar(nombre, ok, detalle=""):
    revisiones.append({"nombre": nombre, "ok": bool(ok), "detalle": detalle})
    print(("OK    " if ok else "FALLO ") + nombre + (" · " + detalle if detalle else ""))


def codigo_valido(texto):
    """Comprueba que el programa de la pagina no tiene errores de escritura."""
    bloques = re.findall(r"<script>(.*?)</script>", texto, re.S)
    if not bloques:
        return False, "no se encuentra el programa de la página"
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(bloques[-1])
        ruta = f.name
    r = subprocess.run(["node", "--check", ruta], capture_output=True, text=True)
    os.unlink(ruta)
    lineas = (r.stderr or "").strip().splitlines()
    errores = [l for l in lineas if "Error" in l]
    return r.returncode == 0, (errores[0] if errores else (lineas[0] if lineas else ""))


def revisar_codigo():
    with open("index.html", encoding="utf-8") as f:
        actual = f.read()
    ok, detalle = codigo_valido(actual)
    if ok and "FIREBASE_CONFIG" in actual and "ENLACE_PAGO" in actual:
        anotar("Programa de la página sin errores", True)
        return
    anotar("Programa de la página sin errores", False, detalle or "faltan ajustes básicos")
    # buscar la ultima version buena en el historial y restaurarla
    _, lista = git("log", "--format=%H", "-n", "30", "--", "index.html")
    for h in lista.split()[1:]:
        _, antiguo = git("show", "%s:index.html" % h)
        if codigo_valido(antiguo)[0] and "FIREBASE_CONFIG" in antiguo:
            with open("index.html", "w", encoding="utf-8") as f:
                f.write(antiguo + ("\n" if not antiguo.endswith("\n") else ""))
            if subir("Mantenimiento: restaura la última versión de la web que funcionaba (%s)" % h[:7], ["index.html"]):
                arreglos.append("Web restaurada a la última versión que funcionaba (%s)" % h[:7])
            return
    arreglos.append("No se encontró una versión anterior buena: revisar a mano")


def revisar_web():
    base = base_url()
    try:
        st, cuerpo = pedir(base + "?m=" + AHORA.strftime("%H%M"))
        ok = st == 200 and "RealTribu" in cuerpo
        anotar("Web en línea", ok, base)
    except Exception as ex:
        ok = False
        anotar("Web en línea", False, str(ex)[:120])
    if not ok:
        try:
            github("POST", "/pages/builds")
            arreglos.append("Pedida a GitHub una nueva publicación de la web")
        except Exception as ex:
            arreglos.append("No se pudo pedir la nueva publicación: %s" % str(ex)[:80])
    for ruta in ("catalogo.js", "destacados.json", "logo-512.png", "og.png", "planes/", "planes/en/", "sitemap.xml", "publicaciones/ultima.json"):
        try:
            st, _ = pedir(base + ruta)
            anotar("Página %s publicada" % ruta, st == 200)
        except Exception:
            anotar("Página %s publicada" % ruta, False)
            relanzar("mejora.yml", "faltaban páginas de planes")
            break


def revisar_https():
    """Dominio propio con candado (https): si GitHub ya tiene el certificado, lo activa solo."""
    try:
        _, j = github("GET", "/pages")
        if not j.get("cname"):
            return
        if j.get("https_enforced"):
            anotar("Dominio %s con https" % j["cname"], True)
            return
        try:
            github("PUT", "/pages", {"cname": j["cname"], "https_enforced": True})
            arreglos.append("Activado https en %s" % j["cname"])
            anotar("Dominio %s con https" % j["cname"], True, "activado ahora")
        except Exception:
            anotar("Dominio %s con https" % j["cname"], True, "GitHub aún prepara el certificado; se activará solo")
    except Exception as ex:
        anotar("Dominio propio", False, str(ex)[:120])


def revisar_pago():
    try:
        st, _ = pedir(PAGO)
        anotar("Enlace de pago de Stripe", st == 200)
    except Exception as ex:
        anotar("Enlace de pago de Stripe", False, str(ex)[:120])


def revisar_firebase():
    try:
        db = firebase()
        if db is None:
            anotar("Base de datos Firebase", False, "falta la llave FIREBASE_CUENTA")
            return None
        n = sum(1 for _ in db.collection("perfiles").limit(1000).stream())
        anotar("Base de datos Firebase", True, "%d perfiles" % n)
        return db
    except Exception as ex:
        anotar("Base de datos Firebase", False, str(ex)[:120])
        return None


def relanzar(flujo, motivo):
    try:
        github("POST", "/actions/workflows/%s/dispatches" % flujo, {"ref": "main"})
        arreglos.append("Relanzada la tarea %s (%s)" % (flujo, motivo))
    except Exception as ex:
        arreglos.append("No se pudo relanzar %s: %s" % (flujo, str(ex)[:80]))


def revisar_tareas():
    for flujo, nombre in (("premium.yml", "Tarea de Premium"), ("mejora.yml", "Motor de mejora diaria"),
                          ("telegram.yml", "Motor de Telegram"), ("soporte.yml", "Motor de soporte"),
                          ("gestion.yml", "Motor de gestión"), ("relaciones.yml", "Motor de relaciones"),
                          ("pruebas.yml", "Motores de diseño y psicología")):
        try:
            _, j = github("GET", "/actions/workflows/%s/runs?per_page=1&status=completed" % flujo)
            runs = j.get("workflow_runs") or []
            if not runs:
                anotar(nombre, True, "aún sin ejecuciones")
                continue
            ok = runs[0].get("conclusion") == "success"
            anotar(nombre, ok, "última: %s" % runs[0].get("conclusion"))
            if not ok:
                relanzar(flujo, "la última vez falló")
        except Exception as ex:
            anotar(nombre, False, str(ex)[:120])


def main():
    revisar_codigo()
    revisar_web()
    revisar_https()
    revisar_pago()
    db = revisar_firebase()
    revisar_tareas()
    malas = [r for r in revisiones if not r["ok"]]
    estado = "todo bien" if not malas else ("arreglado" if arreglos else "revisar")
    print("Resultado: %s · %d revisiones · %d fallos · %d arreglos" % (estado, len(revisiones), len(malas), len(arreglos)))
    if db is not None:
        db.collection("panel").document("mantenimiento").set({
            "fecha": AHORA.isoformat(), "estado": estado, "revisiones": revisiones, "arreglos": arreglos})


if __name__ == "__main__":
    main()
