# -*- coding: utf-8 -*-
"""Lista de paginas publicas de RealTribu (portada, planes y ciudades, ES y EN) para los motores que las revisan."""
import os

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def paginas():
    out = ["index.html"]
    for c in ("planes", "planes/en", "ciudades", "ciudades/en"):
        if os.path.isdir(os.path.join(RAIZ, c)):
            out += [c + "/" + f for f in sorted(os.listdir(os.path.join(RAIZ, c))) if f.endswith(".html")]
    return out


def leer(r):
    with open(os.path.join(RAIZ, r), encoding="utf-8") as f:
        return f.read()
