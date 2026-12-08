# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE MODERACION Y SEGURIDAD DE PERFILES (cada hora).

Revisa los perfiles nuevos o cambiados (nick, ciudad y texto) y oculta solos los que rompen las normas:
- telefonos, correos o enlaces en el perfil (estafa y spam: el contacto va por el chat privado),
- palabras de venta de sexo o de dinero rapido,
- cualquier indicio de menor de edad (edad < 18 o texto que lo diga).
El perfil oculto no se borra: el dueno lo ve en Telegram y lo puede volver a mostrar en Firebase
(perfiles/{uid}.oculto = false). Informe en panel/moderacion. Mide: perfiles revisados, ocultados y motivo.
"""
import re
import time
from datetime import datetime, timezone

AHORA_MS = int(time.time() * 1000)
REGLAS = [
    ("teléfono en el perfil", re.compile(r"(\+?\d[\d\s().-]{7,}\d)")),
    ("correo en el perfil", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("enlace en el perfil", re.compile(r"(https?://|www\.|\.com\b|\.net\b|t\.me/|wa\.me/|onlyfans|snapchat|telegram\s*@)", re.I)),
    ("venta de sexo o servicios", re.compile(r"\b(escort|scort|prepago|sugar\s*daddy|sugar\s*baby|pay\s*pig|cashapp|venmo|paypal\s*me|tarifa|rates?\s*\$|\$\d+\s*/\s*h)", re.I)),
    ("dinero rápido o inversión", re.compile(r"\b(crypto|bitcoin|forex|inversi[oó]n\s+segura|gana\s+dinero|make\s+money|investment\s+opportunity)\b", re.I)),
    ("posible menor de edad", re.compile(r"\b(1[0-7]|[1-9])\s*(años|anos|years?\s*old|yo)\b|\b(menor de edad|instituto|high\s*school|middle\s*school|secundaria)\b", re.I)),
]


def motivo(p):
    if isinstance(p.get("edad"), (int, float)) and p["edad"] < 18:
        return "edad menor de 18"
    texto = " ".join(str(p.get(k) or "") for k in ("nick", "ciudad", "bio"))
    for nombre, rx in REGLAS:
        if rx.search(texto):
            return nombre
    return None


def main():
    from comun import firebase
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    ref = db.collection("sistema").document("moderacion")
    est = (ref.get().to_dict() or {}) if ref.get().exists else {}
    desde = est.get("hasta", 0)
    revisados, ocultados = 0, []
    for d in db.collection("perfiles").where("actualizado", ">", desde).stream():
        p = d.to_dict() or {}
        revisados += 1
        if p.get("oculto"):
            continue
        m = motivo(p)
        if m:
            d.reference.set({"oculto": True, "oculto_motivo": "moderación: " + m}, merge=True)
            ocultados.append((p.get("nick") or d.id, m))
    ref.set({"hasta": AHORA_MS})
    if ocultados:
        try:
            import tg
            tg.avisar_dueno(db, "🛡️ <b>RealTribu · moderación</b>\nPerfiles ocultados (no borrados):\n" +
                            "\n".join("• %s — %s" % (tg.esc(n), tg.esc(m)) for n, m in ocultados[:15]))
        except Exception:
            pass
    resumen = "%d perfiles revisados · %d ocultados" % (revisados, len(ocultados))
    db.collection("panel").document("moderacion").set({"fecha": datetime.now(timezone.utc).isoformat(), "resumen": resumen,
                                                       "ocultados": [{"nick": n, "motivo": m} for n, m in ocultados[:30]]})
    print(resumen)


if __name__ == "__main__":
    main()
