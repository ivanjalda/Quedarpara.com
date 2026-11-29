# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE DISENO (cada dia).

Prueba versiones de diseno de la web con visitantes reales y se queda con la que mas registros consigue:
colores principales de la marca y el texto del boton para entrar.
Tambien revisa que el diseno siga siendo legible (contraste suficiente) antes de probar un color.
Deja el informe en Firebase (panel/diseno). La web lee la prueba en sistema/ab.
"""
from datetime import datetime, timezone

from comun import firebase
from pruebas import avanzar

AHORA = datetime.now(timezone.utc)

DISENOS = [
    {"k": "control", "nombre": "Rosa y naranja · Entrar", "principio": "marca original",
     "a1": "#ff3d7f", "a2": "#ff9a3d", "es": {"cta": "Entrar"}, "en": {"cta": "Log in"}},
    {"k": "unete", "nombre": "Botón «Únete gratis»", "principio": "beneficio claro en el botón",
     "a1": "#ff3d7f", "a2": "#ff9a3d", "es": {"cta": "Únete gratis"}, "en": {"cta": "Join free"}},
    {"k": "fuego", "nombre": "Naranja fuego", "principio": "color de energía y acción",
     "a1": "#ff5a36", "a2": "#ffb02e", "es": {"cta": "Entrar"}, "en": {"cta": "Log in"}},
    {"k": "violeta", "nombre": "Violeta y rosa", "principio": "color nocturno y de ocio",
     "a1": "#8b3dff", "a2": "#ff3d9a", "es": {"cta": "Entrar"}, "en": {"cta": "Log in"}},
    {"k": "empieza", "nombre": "Botón «Empieza ya»", "principio": "llamada a la acción inmediata",
     "a1": "#ff3d7f", "a2": "#ff9a3d", "es": {"cta": "Empieza ya"}, "en": {"cta": "Start now"}},
]


def luminancia(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contraste(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    # solo se prueban colores que se leen bien sobre el fondo oscuro de la web
    validos = [d for d in DISENOS if contraste(d["a1"], "#0b0b12") >= 3 and contraste(d["a2"], "#0b0b12") >= 3]
    nota, historia = avanzar(db, "d", validos, "Diseño")
    db.collection("panel").document("diseno").set({
        "fecha": AHORA.isoformat(), "resumen": nota, "lecciones": [h["leccion"] for h in historia[:5]],
        "descartados_por_contraste": [d["nombre"] for d in DISENOS if d not in validos]})


if __name__ == "__main__":
    main()
