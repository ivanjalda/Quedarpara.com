# -*- coding: utf-8 -*-
"""QuedarPara - MOTOR DE MEJORA DIARIA.

Cada dia, sin que nadie toque nada:
1. Cuenta la gente real apuntada a cada plan y en cada ciudad (Firebase).
2. Crea o actualiza una pagina propia para cada plan (planes/correr.html, planes/cine.html...),
   con sus numeros reales del dia, para que Google y Bing nos encuentren por cada busqueda
   ("quedar para correr", "gente para ir al cine"...).
3. Rehace el mapa de la web (sitemap.xml) y robots.txt para los buscadores.
4. Guarda el crecimiento del dia (usuarios, Premium, nuevos, plan estrella) y una lista de
   mejoras recomendadas, que el dueno ve en su panel de "Mi cuenta".
Nada se inventa: si un plan aun no tiene gente, la pagina invita a ser el primero.
"""
import html
import os
from datetime import datetime, timedelta, timezone

from comun import PLANES, SECCIONES, base_url, firebase, subir

AHORA = datetime.now(timezone.utc)
HOY = AHORA.strftime("%Y-%m-%d")
BASE = base_url()


def e(s):
    return html.escape(str(s if s is not None else ""))


def leer_perfiles(db):
    if db is None:
        return []
    out = []
    for d in db.collection("perfiles").stream():
        p = d.to_dict() or {}
        if p.get("nick") and p.get("planes"):
            p["uid"] = d.id
            out.append(p)
    return out


def contar(perfiles):
    por_plan = {k: {"total": 0, "ciudades": {}} for k in PLANES}
    for p in perfiles:
        ciudad = (p.get("ciudad") or "").strip().title()
        for x in p.get("planes") or []:
            if x in por_plan:
                por_plan[x]["total"] += 1
                if ciudad:
                    por_plan[x]["ciudades"][ciudad] = por_plan[x]["ciudades"].get(ciudad, 0) + 1
    return por_plan


ESTILO = """
:root{--bg:#0b0b12;--bg2:#12121c;--line:#262638;--txt:#f3f3f8;--mut:#9a9ab3;--a1:#ff3d7f;--a2:#ff9a3d;--gold:#ffc94d;--ok:#2fd48a;
--grad:linear-gradient(135deg,var(--a1),var(--a2))}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--txt);font-family:Outfit,system-ui,sans-serif;line-height:1.55}
a{color:inherit;text-decoration:none}
.wrap{width:100%;padding:0 clamp(16px,3vw,48px)}
header{border-bottom:1px solid var(--line);position:sticky;top:0;background:rgba(11,11,18,.9);backdrop-filter:blur(12px);z-index:5}
.top{display:flex;justify-content:space-between;align-items:center;height:64px}
.logo{font-weight:800;font-size:22px}.logo b{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.btn{display:inline-block;padding:12px 22px;border-radius:999px;font-weight:700;background:var(--grad);color:#fff}
.btn.g{background:transparent;border:1px solid var(--line)}
.hero{padding:56px 0 30px}
.hero .ic{font-size:64px}
h1{font-size:clamp(32px,5vw,58px);line-height:1.05;letter-spacing:-1px;margin:10px 0}
h1 span{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{color:var(--mut);font-size:clamp(16px,2vw,20px);max-width:900px}
.nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:30px 0}
.num{background:var(--bg2);border:1px solid var(--line);border-radius:18px;padding:20px}
.num b{display:block;font-size:34px}.num span{color:var(--mut)}
h2{font-size:26px;margin:34px 0 14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.card{background:var(--bg2);border:1px solid var(--line);border-radius:16px;padding:16px;display:flex;gap:10px;align-items:center;font-weight:600}
.card small{display:block;color:var(--mut);font-weight:400}
.card:hover{border-color:var(--a1)}
.aviso{background:rgba(47,212,138,.08);border:1px solid rgba(47,212,138,.3);border-radius:16px;padding:14px 18px;margin:18px 0}
.pro{background:rgba(255,201,77,.08);border:1px solid rgba(255,201,77,.35);border-radius:16px;padding:14px 18px;margin:18px 0}
footer{border-top:1px solid var(--line);margin-top:50px;padding:28px 0;color:var(--mut);font-size:14px}
"""


def pagina(titulo, descripcion, ruta, cuerpo, raiz="../"):
    url = BASE + ruta
    return """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">
<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">
<meta name="theme-color" content="#0b0b12">
<link rel="icon" href="%sfavicon.svg">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>%s</style></head><body>
<header><div class="wrap top"><a class="logo" href="%s">Quedar<b>Para</b></a><a class="btn" href="%s">Entrar gratis</a></div></header>
<main class="wrap">%s</main>
<footer><div class="wrap">© %d QuedarPara · Community16 LLC · <a href="%splanes/">Todos los planes</a> · Actualizado el %s</div></footer>
</body></html>
""" % (e(titulo), e(descripcion), e(url), e(titulo), e(descripcion), e(url), raiz, ESTILO, raiz, raiz,
       cuerpo, AHORA.year, raiz, AHORA.strftime("%d/%m/%Y"))


def pagina_plan(p, datos):
    total = datos["total"]
    ciudades = sorted(datos["ciudades"].items(), key=lambda x: -x[1])[:12]
    hermanos = [q for q in PLANES.values() if q["sec"] == p["sec"] and q["id"] != p["id"]]
    entrar = "../index.html#plan-" + p["id"]
    if total:
        frase = "Ahora mismo hay <b>%d %s</b> en QuedarPara con ganas de quedar para %s." % (
            total, "persona apuntada" if total == 1 else "personas apuntadas", e(p["nom"].lower()))
    else:
        frase = "Este plan acaba de abrir. Apúntate el primero y te encontrará la gente de tu ciudad que quiere lo mismo."
    cuerpo = ['<section class="hero"><div class="ic">%s</div><h1>Quedar para <span>%s</span></h1>' % (p["ic"], e(p["nom"].lower())),
              '<p class="lead">Encuentra gente de tu ciudad para %s. Elige el plan, crea tu perfil con foto y queda hoy mismo. %s</p>'
              % (e(p["nom"].lower()), "Gratis." if p["gratis"] else "Sección Premium."),
              '<div class="nums"><div class="num"><b>%d</b><span>personas apuntadas</span></div>' % total,
              '<div class="num"><b>%d</b><span>ciudades con gente</span></div>' % len(datos["ciudades"]),
              '<div class="num"><b>%s %s</b><span>sección</span></div></div>' % (p["sec_ic"], e(p["sec_nom"])),
              '<p class="lead">%s</p><p style="margin-top:22px"><a class="btn" href="%s">Quiero quedar para %s</a></p></section>'
              % (frase, entrar, e(p["nom"].lower()))]
    if p["sec"] == "apoyo":
        cuerpo.append('<div class="aviso">💚 Encuentros en grupo para hablar y acompañarse, siempre gratis. '
                      'Si lo estás pasando muy mal, llama al <b>024</b> (gratis, 24 horas). En una emergencia, al <b>112</b>.</div>')
    if p["sec"] == "citas":
        cuerpo.append('<div class="pro">🔞 Solo mayores de 18 años. Respeto siempre: si alguien no quiere, es no. '
                      'Puedes bloquear y denunciar cualquier perfil.</div>')
    if not p["gratis"]:
        cuerpo.append('<div class="pro">★ <b>Premium · 5 €/mes</b>: todas las secciones, planes ilimitados, tarjeta destacada '
                      'y ver quién quiere quedar contigo. Cancelas cuando quieras.</div>')
    if ciudades:
        cuerpo.append("<h2>Ciudades con gente para %s</h2><div class=\"grid\">" % e(p["nom"].lower()))
        for c, n in ciudades:
            cuerpo.append('<a class="card" href="%s">📍 %s<small>%d %s</small></a>' % (entrar, e(c), n, "persona" if n == 1 else "personas"))
        cuerpo.append("</div>")
    cuerpo.append("<h2>Otros planes de %s %s</h2><div class=\"grid\">" % (p["sec_ic"], e(p["sec_nom"])))
    for q in hermanos:
        cuerpo.append('<a class="card" href="%s.html">%s %s</a>' % (q["id"], q["ic"], e(q["nom"])))
    cuerpo.append("</div>")
    titulo = "Quedar para %s | Gente para %s en tu ciudad · QuedarPara" % (p["nom"].lower(), p["nom"].lower())
    desc = "Encuentra gente para %s en tu ciudad. %s Crea tu perfil gratis en QuedarPara." % (
        p["nom"].lower(), ("%d personas apuntadas." % total) if total else "Sé el primero en apuntarte.")
    return pagina(titulo, desc, "planes/%s.html" % p["id"], "".join(cuerpo))


def pagina_indice(conteo):
    cuerpo = ['<section class="hero"><h1>Todos los planes para <span>quedar</span></h1>',
              '<p class="lead">%d planes en 5 secciones. Elige el tuyo y encuentra gente de tu ciudad.</p></section>' % len(PLANES)]
    for sid, ic, nom, gratis, planes in SECCIONES:
        cuerpo.append("<h2>%s %s%s</h2><div class=\"grid\">" % (ic, e(nom), "" if gratis else " · Premium"))
        for pid, pic, pnom in planes:
            n = conteo[pid]["total"]
            cuerpo.append('<a class="card" href="%s.html">%s %s<small>%s</small></a>' % (
                pid, pic, e(pnom), ("%d apuntados" % n) if n else "Sé el primero"))
        cuerpo.append("</div>")
    return pagina("Todos los planes para quedar · QuedarPara",
                  "Quedar para correr, salir de fiesta, cenar, ir al cine, hablar o conocer gente: %d planes." % len(PLANES),
                  "planes/", "".join(cuerpo))


def recomendaciones(perfiles, conteo, premium):
    """Mejoras sugeridas con reglas sencillas sobre los datos reales."""
    r = []
    if not perfiles:
        r.append("Primer objetivo: conseguir los primeros 50 perfiles. Publicar en redes los planes de Deportes (son gratis).")
        return r
    vacios = [PLANES[k]["nom"] for k, v in conteo.items() if v["total"] == 0]
    if vacios:
        r.append("Planes todavía sin gente (%d): promocionar en redes %s." % (len(vacios), ", ".join(vacios[:4])))
    top = sorted(conteo.items(), key=lambda x: -x[1]["total"])[:3]
    if top and top[0][1]["total"]:
        r.append("Plan estrella: %s. Destacarlo en portada y en las publicaciones del día." % PLANES[top[0][0]]["nom"])
    sin_foto = sum(1 for p in perfiles if not p.get("foto"))
    if sin_foto:
        r.append("%d perfiles sin foto: los perfiles con foto reciben más quedadas; recordar subirla." % sin_foto)
    if perfiles and premium / float(len(perfiles)) < 0.05:
        r.append("Menos del 5 %% es Premium (%d de %d): probar una oferta de lanzamiento." % (premium, len(perfiles)))
    return r


def main():
    db = None
    try:
        db = firebase()
    except Exception as ex:
        print("Aviso: Firebase no disponible:", ex)
    perfiles = leer_perfiles(db)
    conteo = contar(perfiles)
    premium = sum(1 for p in perfiles if p.get("premium"))
    hace1 = (AHORA - timedelta(days=1)).timestamp() * 1000
    nuevos = sum(1 for p in perfiles if (p.get("creado") or 0) >= hace1)
    print("Perfiles: %d · Premium: %d · Nuevos 24 h: %d" % (len(perfiles), premium, nuevos))

    os.makedirs("planes", exist_ok=True)
    archivos = []
    for p in PLANES.values():
        ruta = "planes/%s.html" % p["id"]
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(pagina_plan(p, conteo[p["id"]]))
        archivos.append(ruta)
    with open("planes/index.html", "w", encoding="utf-8") as f:
        f.write(pagina_indice(conteo))
    archivos.append("planes/index.html")

    urls = [BASE, BASE + "planes/"] + [BASE + "planes/%s.html" % k for k in PLANES]
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write("  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq></url>\n" % (e(u), HOY))
        f.write("</urlset>\n")
    with open("robots.txt", "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
    archivos += ["sitemap.xml", "robots.txt"]
    print("Páginas de planes: %d · sitemap con %d direcciones" % (len(PLANES), len(urls)))

    reco = recomendaciones(perfiles, conteo, premium)
    if db is not None:
        top = sorted(conteo.items(), key=lambda x: -x[1]["total"])[0]
        resumen = {"fecha": HOY, "usuarios": len(perfiles), "premium": premium, "nuevos_24h": nuevos,
                   "plan_estrella": PLANES[top[0]]["nom"] if top[1]["total"] else "",
                   "paginas": len(PLANES) + 1, "recomendaciones": reco, "revisado": AHORA.isoformat()}
        db.collection("panel").document("mejora").set(resumen)
        db.collection("historia").document(HOY).set(resumen)
    for x in reco:
        print("Mejora recomendada:", x)

    if subir("Mejora diaria %s: páginas de planes y mapa de la web" % HOY, archivos):
        print("Cambios publicados en la web.")
    else:
        print("Sin cambios que publicar.")


if __name__ == "__main__":
    main()
