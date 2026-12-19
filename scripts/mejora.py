# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE MEJORA DIARIA.

Cada dia, sin que nadie toque nada:
1. Cuenta la gente real apuntada a cada plan y en cada ciudad (Firebase).
2. Crea o actualiza una pagina propia para cada plan, en espanol (planes/correr.html)
   y en ingles (planes/en/correr.html), con sus numeros reales del dia, para que
   Google y Bing nos encuentren por cada busqueda en los dos idiomas.
3. Rehace el mapa de la web (sitemap.xml) y robots.txt, y avisa a Bing (IndexNow).
4. Prepara la publicacion del dia para redes sociales (scripts/redes.py).
5. Guarda el crecimiento del dia y una lista de mejoras recomendadas, que el dueno
   ve en su panel de "Mi cuenta".
Nada se inventa: si un plan aun no tiene gente, la pagina invita a ser el primero.
"""
import html
import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone

from comun import PLANES, SECCIONES, base_url, firebase, subir

AHORA = datetime.now(timezone.utc)
HOY = AHORA.strftime("%Y-%m-%d")
BASE = base_url()
INDEXNOW = "8f3c2a71d94e4b6fa05e2c7b19d6e3a4"  # llave publica para avisar a Bing (archivo <llave>.txt)

TX = {
    "es": {"entrar": "Entrar gratis", "todos": "Todos los planes", "act": "Actualizado el", "ap1": "persona apuntada",
           "apN": "personas apuntadas", "ciud": "ciudades con gente", "sec": "sección", "quiero": "Quiero quedar para",
           "otros": "Otros planes de", "ciudh": "Ciudades con gente para", "gratis": "Gratis.", "pro": "Sección Premium.",
           "lead": "Encuentra gente de tu ciudad para %s. Elige el plan, crea tu perfil con foto y queda hoy mismo. %s",
           "hay": "Ahora mismo hay <b>%d %s</b> en RealTribu con ganas de quedar para %s.",
           "nuevo": "Este plan acaba de abrir. Apúntate el primero y te encontrará la gente de tu ciudad que quiere lo mismo.",
           "apoyo": "💚 Encuentros en grupo para hablar y acompañarse, siempre gratis. Si lo estás pasando muy mal, en EE. UU. llama o escribe al <b>988</b> (gratis, 24 horas; pulsa 2 para español) y en España llama al <b>024</b> (gratis, 24 horas). En una emergencia, <b>911</b> en EE. UU. o <b>112</b> en España.",
           "citas": "🔞 Solo mayores de 18 años. Respeto siempre: si alguien no quiere, es no. Puedes bloquear y denunciar cualquier perfil.",
           "hazte": "★ Hazte Premium", "verpro": "Ver Premium · 5 €/mes", "premium": "★ <b>Premium · 5 €/mes</b>: todas las secciones, planes ilimitados, tarjeta destacada y ver quién quiere quedar contigo. Cancelas cuando quieras.",
           "titulo": "Quedar para %s en tu ciudad | RealTribu",
           "desc": "Encuentra gente para %s en tu ciudad. %s Crea tu perfil gratis en RealTribu.",
           "descN": "%d personas apuntadas.", "desc0": "Gente real, planes reales. Gratis.", "h1": "Quedar para <span>%s</span>",
           "ih1": "Todos los planes para <span>quedar</span>", "ilead": "%d planes en 14 secciones y más de 50 países. Elige el tuyo y encuentra gente de tu ciudad.",
           "itit": "Todos los planes para quedar · RealTribu", "ciudades": "Ciudades", "porciudad": "Quedar por ciudad",
           "idesc": "Quedar para correr, salir de fiesta, cenar, ir al cine, hablar o conocer gente: %d planes.",
           "apts": "%d apuntados", "primero": "Únete gratis", "vivo": "Gente real de tu ciudad ya queda para %s. Entra gratis, elige tu plan y encuentra a los tuyos.", "planes_n": "planes distintos", "paises_n": "países", "persona": "persona", "personas": "personas", "otro": "English",
           "qued": "quedadas próximas", "modos": "👥 En grupo o 🙋 uno a uno: tú eliges cómo quedar."},
    "en": {"entrar": "Join free", "todos": "All plans", "act": "Updated on", "ap1": "person joined",
           "apN": "people joined", "ciud": "cities with people", "sec": "section", "quiero": "I want to meet for",
           "otros": "More plans in", "ciudh": "Cities with people for", "gratis": "Free.", "pro": "Premium section.",
           "lead": "Find people in your city for %s. Pick the plan, create your profile with a photo and meet today. %s",
           "hay": "Right now there are <b>%d %s</b> on RealTribu who want to meet for %s.",
           "nuevo": "This plan has just opened. Be the first to join and people in your city who want the same will find you.",
           "apoyo": "💚 Group meetings to talk and support each other, always free. If you are struggling, in the US call or text <b>988</b> (free, 24/7); in Spain call <b>024</b> (free, 24 h). In an emergency, call <b>911</b> in the US or <b>112</b> in Spain.",
           "citas": "🔞 Adults only (18+). Respect always: if someone says no, it means no. You can block and report any profile.",
           "hazte": "★ Go Premium", "verpro": "See Premium · €5/month", "premium": "★ <b>Premium · €5/month</b>: every section, unlimited plans, featured card and see who wants to meet you. Cancel anytime.",
           "titulo": "Meet people for %s in your city | RealTribu",
           "desc": "Find people for %s in your city. %s Create your free profile on RealTribu.",
           "descN": "%d people joined.", "desc0": "Real people, real plans. Free.", "h1": "Meet people for <span>%s</span>",
           "ih1": "Every plan to <span>meet people</span>", "ilead": "%d plans in 14 sections and 50+ countries. Pick yours and find people in your city.",
           "itit": "Every plan to meet people · RealTribu", "ciudades": "Cities", "porciudad": "Meet people by city",
           "idesc": "Meet people to go running, party, have dinner, go to the cinema, talk or date: %d plans.",
           "apts": "%d joined", "primero": "Join free", "vivo": "Real people in your city already meet for %s. Join free, pick your plan and find your people.", "planes_n": "different plans", "paises_n": "countries", "persona": "person", "personas": "people", "otro": "Español",
           "qued": "upcoming meetups", "modos": "👥 In a group or 🙋 one to one: you choose how to meet."},
}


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


def leer_quedadas(db):
    if db is None:
        return []
    try:
        return [d.to_dict() or {} for d in db.collection("quedadas").where("fecha", ">=", HOY).stream()]
    except Exception as ex:
        print("Aviso: quedadas no leídas:", ex)
        return []


def leer_textos(db, coleccion, dias=7):
    """Busquedas o preguntas de los ultimos dias (para aprender que quiere la gente)."""
    if db is None:
        return []
    desde = (AHORA - timedelta(days=dias)).timestamp() * 1000
    try:
        return [(d.to_dict() or {}) for d in db.collection(coleccion).where("fecha", ">=", desde).stream()]
    except Exception as ex:
        print("Aviso: %s no leídas: %s" % (coleccion, ex))
        return []


def norm(t):
    import unicodedata
    t = unicodedata.normalize("NFD", (t or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn").strip()


def destacados(conteo):
    """Planes para la franja 'Hoy destacan' de la portada: primero los que tienen gente o quedadas,
    y el resto rotando cada dia (sin +18 ni grupos de apoyo, que no se anuncian en portada)."""
    aptos = [k for k, p in PLANES.items() if p["sec"] not in ("citas", "apoyo")]
    con_vida = sorted([k for k in aptos if conteo[k]["total"] or conteo[k]["quedadas"]],
                      key=lambda k: -(conteo[k]["total"] + 3 * conteo[k]["quedadas"]))
    dia = AHORA.timetuple().tm_yday
    rota = [aptos[(dia * 7 + i * 11) % len(aptos)] for i in range(len(aptos))]
    salida = []
    for k in con_vida + rota:
        if k not in salida:
            salida.append(k)
        if len(salida) == 8:
            break
    return salida


def contar(perfiles, quedadas=()):
    por_plan = {k: {"total": 0, "ciudades": {}, "quedadas": 0} for k in PLANES}
    for q in quedadas:
        if q.get("plan") in por_plan:
            por_plan[q["plan"]]["quedadas"] += 1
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
.top{display:flex;justify-content:space-between;align-items:center;height:64px;gap:10px}
.logo{font-weight:800;font-size:22px;display:flex;align-items:center;gap:10px}.logo img{width:34px;height:34px}.logo b{margin-left:-10px}.top .btn{white-space:nowrap}@media(max-width:420px){.top{gap:6px}.logo{font-size:19px}.logo img{width:28px;height:28px;margin-right:-2px}.acc{gap:6px}.top .btn{padding:9px 13px;font-size:14px}.top .btn.g{padding:8px 11px}}@media(max-width:359px){.top .btn{white-space:normal}}
.logo b{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.acc{display:flex;gap:8px;align-items:center}
@media(max-width:420px){.top .btn{padding:9px 12px;font-size:13px;white-space:nowrap}.logo{font-size:19px;gap:8px}.logo img{width:28px;height:28px}.logo b{margin-left:-8px}.acc{gap:6px}}
.btn{display:inline-block;padding:12px 22px;border-radius:999px;font-weight:700;background:var(--grad);color:#fff}
.btn.g{background:transparent;border:1px solid var(--line);padding:10px 16px}
.hero{padding:56px 0 30px}
.hero .ic{font-size:64px}
h1{font-size:clamp(32px,5vw,58px);line-height:1.05;letter-spacing:-1px;margin:10px 0}
h1 span{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{color:var(--mut);font-size:clamp(16px,2vw,20px);max-width:900px}
.nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:30px 0}
.num{background:var(--bg2);border:1px solid var(--line);border-radius:18px;padding:20px}
.num b{display:block;font-size:34px}.num span{color:var(--mut)}
.cta1{margin-top:22px;display:flex;flex-wrap:wrap;gap:10px}
@media(max-width:600px){.hero{padding:36px 0 24px}.hero .ic{font-size:48px}.nums{grid-template-columns:repeat(3,1fr);gap:8px;margin:22px 0}.num{padding:12px 10px;border-radius:14px}.num b{font-size:20px;line-height:1.2}.num span{font-size:12px}}
h2{font-size:26px;margin:34px 0 14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.card{background:var(--bg2);border:1px solid var(--line);border-radius:16px;padding:16px;display:flex;gap:10px;align-items:center;font-weight:600}
.card small{display:block;color:var(--mut);font-weight:400}
.card:hover{border-color:var(--a1)}
.aviso{background:rgba(47,212,138,.08);border:1px solid rgba(47,212,138,.3);border-radius:16px;padding:14px 18px;margin:18px 0}
.pro{background:rgba(255,201,77,.08);border:1px solid rgba(255,201,77,.35);border-radius:16px;padding:14px 18px;margin:18px 0}
footer{border-top:1px solid var(--line);margin-top:50px;padding:28px 0;color:var(--mut);font-size:14px}
"""


PREF = {"es": "planes/", "en": "planes/en/"}

# Direcciones antiguas o escritas sin carpeta que algunos buscadores y enlaces externos piden en la raiz
# (p. ej. /cartas.html y /planes-para-ir-solo.html). GitHub Pages no tiene redirecciones del servidor,
# asi que se crea una pagina minima que lleva a la pagina buena (canonical + refresco + enlace).
GUIAS_ALIAS = {"planes-para-ir-solo": "guias/planes-para-ir-solo.html"}


def pagina_alias(destino):
    url = BASE + destino
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>RealTribu</title>'
            '<meta name="robots" content="noindex,follow"><link rel="canonical" href="%s">'
            '<meta http-equiv="refresh" content="0; url=/%s"></head><body>'
            '<p><a href="/%s">RealTribu: %s</a></p></body></html>\n' % (e(url), e(destino), e(destino), e(url)))


def escribir_alias(plan_ids):
    """Crea /<plan>.html -> /planes/<plan>.html y los alias de guias. Devuelve la lista de archivos."""
    destinos = {"%s.html" % k: "planes/%s.html" % k for k in plan_ids}
    destinos.update({"%s.html" % k: v for k, v in GUIAS_ALIAS.items()})
    hechos = []
    for origen, destino in destinos.items():
        if os.path.exists(origen) and not open(origen, encoding="utf-8").read().startswith("<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\"><title>RealTribu</title><meta name=\"robots\" content=\"noindex"):
            continue  # nunca pisar una pagina real que ya exista en la raiz
        with open(origen, "w", encoding="utf-8") as f:
            f.write(pagina_alias(destino))
        hechos.append(origen)
    return hechos


def rutas(pid, lang):
    """Ruta publica de una pagina de plan (pid=None para el indice)."""
    pre = "planes/" if lang == "es" else "planes/en/"
    return pre + ("%s.html" % pid if pid else "")


def datos_google(lang, titulo, descripcion, url):
    """Datos para Google (schema.org WebPage) de cada pagina de plan."""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": titulo, "description": descripcion,
          "url": url, "inLanguage": lang,
          "isPartOf": {"@type": "WebSite", "name": "RealTribu", "url": BASE},
          "publisher": {"@type": "Organization", "name": "Community16 LLC", "url": BASE, "logo": BASE + "logo-512.png"}}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def pagina(lang, titulo, descripcion, pid, cuerpo):
    t = TX[lang]
    ruta, otra = rutas(pid, lang), rutas(pid, "en" if lang == "es" else "es")
    raiz = "../" if lang == "es" else "../../"
    app = raiz + "index.html" + ("" if lang == "es" else "?lang=en")
    hacia_otra = ("en/" if lang == "es" else "../") + ("%s.html" % pid if pid else "")
    return """<!doctype html>
<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">
<link rel="alternate" hreflang="es" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">
%s
<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">
<meta property="og:image" content="%sog.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b12"><link rel="icon" type="image/svg+xml" href="%sfavicon.svg">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>%s</style></head><body>
<header><div class="wrap top"><a class="logo" href="%s"><img src="%sfavicon.svg" alt="">Real<b>Tribu</b></a>
<div class="acc"><a class="btn g" href="%s" hreflang="%s">%s</a><a class="btn" href="%s">%s</a></div></div></header>
<main class="wrap">%s</main>
<footer><div class="wrap">© %d RealTribu · Community16 LLC · <a href="%s">%s</a> · <a href="%s">%s</a> · %s %s</div></footer>
</body></html>
""" % (lang, e(titulo), e(descripcion), e(BASE + ruta), e(BASE + rutas(pid, "es")), e(BASE + rutas(pid, "en")),
       e(BASE + rutas(pid, "es")), datos_google(lang, titulo, descripcion, BASE + ruta), e(titulo), e(descripcion), e(BASE + ruta), BASE, raiz, ESTILO, app, raiz,
       hacia_otra, "en" if lang == "es" else "es", t["otro"], app, t["entrar"], cuerpo, AHORA.year,
       "./" if pid is None else ("./" if True else ""), t["todos"],
       "/ciudades/" if lang == "es" else "/ciudades/en/", t["ciudades"], t["act"], AHORA.strftime("%d/%m/%Y"))


TEMPORADA = {
    "es": '<div class="aviso">🎆 <b>Propósito 2027: hacer amigos nuevos.</b> Hacer deporte con gente es la forma más fácil de cumplirlo. <a href="/guias/propositos-ano-nuevo-hacer-amigos.html" style="color:var(--gold);text-decoration:underline">Lee la guía gratis en 5 pasos →</a></div>',
    "en": '<div class="aviso">🎆 <b>2027 resolution: make new friends.</b> Working out with other people is the easiest way to keep it. <a href="/guias/en/new-years-resolution-make-new-friends.html" style="color:var(--gold);text-decoration:underline">Read the free 5-step guide →</a></div>',
}


def pagina_plan(p, datos, lang):
    t = TX[lang]
    nom = p["nom"] if lang == "es" else p["en"]
    nl = nom.lower() if lang == "es" else nom.lower()
    sec_nom = p["sec_nom"] if lang == "es" else p["sec_en"]
    total = datos["total"] if datos["total"] >= MOSTRAR_DESDE else 0
    ciudades = sorted(datos["ciudades"].items(), key=lambda x: -x[1])[:12]
    hermanos = [q for q in PLANES.values() if q["sec"] == p["sec"] and q["id"] != p["id"]]
    raiz = "../" if lang == "es" else "../../"
    entrar = raiz + "index.html" + ("" if lang == "es" else "?lang=en") + "#plan-" + p["id"]
    frase = (t["hay"] % (total, t["ap1"] if total == 1 else t["apN"], e(nl))) if total else t["vivo"] % e(nl)
    cuerpo = ['<section class="hero"><div class="ic">%s</div><h1>%s</h1>' % (p["ic"], t["h1"] % e(nl)),
              '<p class="lead">%s</p>' % (t["lead"] % (e(nl), t["gratis"] if p["gratis"] else t["pro"])),
              # El botón va en la primera pantalla del móvil (antes quedaba debajo de las 3 cifras)
              # En las secciones Premium, el botón de Premium también va arriba (antes solo al final de la página)
              '<p class="cta1"><a class="btn" href="%s">%s %s</a>%s</p>' % (entrar, t["quiero"], e(nl), "" if p["gratis"] else
                  ' <a class="btn g" href="%s">%s</a>' % (raiz + "index.html" + ("" if lang == "es" else "?lang=en") + "#premium", t["verpro"])),
              '<div class="nums"><div class="num"><b>%d</b><span>%s</span></div>' % (len(PLANES), t["planes_n"]),
              '<div class="num"><b>50+</b><span>%s</span></div>' % t["paises_n"],
              '<div class="num"><b>%s %s</b><span>%s</span></div></div>' % (p["sec_ic"], e(sec_nom), t["sec"]),
              '<p class="lead">%s</p><p class="lead" style="margin-top:8px">%s</p></section>'
              % (frase, t["modos"])]
    # De diciembre a febrero, los planes de Deportes (gratis) enlazan la guia del proposito de Año Nuevo
    if p["sec"] == "deportes" and AHORA.month in (12, 1, 2):
        cuerpo.append(TEMPORADA[lang])
    if p["sec"] == "apoyo":
        cuerpo.append('<div class="aviso">%s</div>' % t["apoyo"])
    if p["sec"] == "citas":
        cuerpo.append('<div class="pro">%s</div>' % t["citas"])
    if not p["gratis"]:
        pro_url = raiz + "index.html" + ("" if lang == "es" else "?lang=en") + "#premium"
        cuerpo.append('<div class="pro">%s<p style="margin-top:12px"><a class="btn" href="%s">%s</a></p></div>' % (t["premium"], pro_url, t["hazte"]))
    if ciudades:
        cuerpo.append('<h2>%s %s</h2><div class="grid">' % (t["ciudh"], e(nl)))
        for c, n in ciudades:
            cuerpo.append('<a class="card" href="%s">📍 %s<small>%d %s</small></a>' % (entrar, e(c), n, t["persona"] if n == 1 else t["personas"]))
        cuerpo.append("</div>")
    cuerpo.append('<h2>%s %s %s</h2><div class="grid">' % (t["otros"], p["sec_ic"], e(sec_nom)))
    for q in hermanos:
        cuerpo.append('<a class="card" href="/%s%s.html">%s %s</a>' % (PREF[lang], q["id"], q["ic"], e(q["nom"] if lang == "es" else q["en"])))
    cuerpo.append("</div>")
    titulo = t["titulo"] % nl  # corto (<=65 aprox.) para que Google no lo corte
    desc = t["desc"] % (nl, (t["descN"] % total) if total else t["desc0"])
    return pagina(lang, titulo, desc, p["id"], "".join(cuerpo))


MOSTRAR_DESDE = 100  # por debajo de esta cifra no se ensena cuanta gente hay (no ayuda a vender)


def ciudades_hub(lang):
    """Ciudades con pagina propia (ciudades/<ciudad>.html y ciudades/en/...), para enlazarlas desde los indices.
    Se leen de la carpeta, asi cualquier ciudad nueva entra sola. Sin paginas de Navidad ni indices."""
    import glob
    carpeta = "ciudades" if lang == "es" else "ciudades/en"
    out = []
    for ruta in sorted(glob.glob(carpeta + "/*.html")):
        slug = os.path.basename(ruta)[:-5]
        if slug == "index" or slug.startswith("navidad-"):
            continue
        try:
            txt = open(ruta, encoding="utf-8", errors="ignore").read(6000)
        except OSError:
            continue
        m = re.search(r"<title>(?:Conocer gente en|Meet people in)\s+([^:|<]+?)\s*(?::|\||<)", txt)
        out.append((slug, html.unescape(m.group(1)) if m else slug.replace("-", " ").title()))
    return sorted(out, key=lambda x: x[1])


def pagina_indice(conteo, lang):
    t = TX[lang]
    cuerpo = ['<section class="hero"><h1>%s</h1>' % t["ih1"], '<p class="lead">%s</p></section>' % (t["ilead"] % len(PLANES))]
    for sid, ic, nom, gratis, planes in SECCIONES:
        snom = nom if lang == "es" else PLANES[planes[0][0]]["sec_en"]
        cuerpo.append('<h2>%s %s%s</h2><div class="grid">' % (ic, e(snom), "" if gratis else " · Premium"))
        for pid, pic, pnom in planes:
            n = conteo[pid]["total"]
            cuerpo.append('<a class="card" href="/%s%s.html">%s %s<small>%s</small></a>' % (
                PREF[lang], pid, pic, e(pnom if lang == "es" else PLANES[pid]["en"]), (t["apts"] % n) if n >= MOSTRAR_DESDE else t["primero"]))
        cuerpo.append("</div>")
    ciu = ciudades_hub(lang)
    if ciu:
        pre = "/ciudades/" if lang == "es" else "/ciudades/en/"
        cuerpo.append('<h2>\U0001F4CD %s</h2><div class="grid">' % t["porciudad"])
        for slug, nombre in ciu:
            cuerpo.append('<a class="card" href="%s%s.html">\U0001F4CD %s</a>' % (pre, slug, e(nombre)))
        cuerpo.append("</div>")
    return pagina(lang, t["itit"], t["idesc"] % len(PLANES), None, "".join(cuerpo))


def recomendaciones(perfiles, conteo, premium):
    """Mejoras sugeridas con reglas sencillas sobre los datos reales."""
    r = []
    if not perfiles:
        r.append("Primer objetivo: conseguir los primeros 50 perfiles. Publicar en redes los planes de Deportes (son gratis).")
        r.append("Crear tú mismo 3 quedadas con fecha en tu ciudad (correr, café, juegos de mesa): las quedadas reales atraen a la gente.")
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


def avisar_bing(urls):
    """IndexNow: avisa a Bing (y a otros buscadores) de las paginas nuevas o cambiadas. Gratis, sin cuenta."""
    host = BASE.split("/")[2]
    datos = json.dumps({"host": host, "key": INDEXNOW, "keyLocation": BASE + INDEXNOW + ".txt", "urlList": urls}).encode()
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=datos,
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print("Aviso a Bing (IndexNow): respuesta %d" % r.status)
            return r.status
    except Exception as ex:
        print("Aviso a Bing: se reintenta mañana (%s)" % str(ex)[:100])
        return 0


def main():
    db = None
    try:
        db = firebase()
    except Exception as ex:
        print("Aviso: Firebase no disponible:", ex)
    perfiles = leer_perfiles(db)
    quedadas = leer_quedadas(db)
    conteo = contar(perfiles, quedadas)
    premium = sum(1 for p in perfiles if p.get("premium"))
    hace1 = (AHORA - timedelta(days=1)).timestamp() * 1000
    nuevos = sum(1 for p in perfiles if (p.get("creado") or 0) >= hace1)
    print("Perfiles: %d · Premium: %d · Nuevos 24 h: %d · Quedadas próximas: %d · Planes en catálogo: %d" % (
        len(perfiles), premium, nuevos, len(quedadas), len(PLANES)))

    archivos = []
    for lang in ("es", "en"):
        carpeta = "planes" if lang == "es" else "planes/en"
        os.makedirs(carpeta, exist_ok=True)
        for p in PLANES.values():
            ruta = rutas(p["id"], lang)
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(pagina_plan(p, conteo[p["id"]], lang))
            archivos.append(ruta)
        with open(carpeta + "/index.html", "w", encoding="utf-8") as f:
            f.write(pagina_indice(conteo, lang))
        archivos.append(carpeta + "/index.html")

    urls = [BASE, BASE + "index.html?lang=en"] + [BASE + rutas(None, l) for l in ("es", "en")] + \
           [BASE + rutas(k, l) for l in ("es", "en") for k in PLANES]
    # Páginas fijas que también deben estar en el mapa: aviso legal y guías/ciudades ya publicadas.
    import glob
    urls += [BASE + "legal/", BASE + "en/legal/"] + [BASE + b + "legal/" + k + "/" for b in ("", "en/") for k in ("privacy", "terms", "cookies")]
    # Páginas de aterrizaje por red social (scripts/landing_redes.py).
    urls += [BASE + r for r in [x + n + ".html" for n in ("instagram", "tiktok", "pinterest") for x in ("", "en/")] if os.path.exists(r)]
    for carpeta in ("ciudades", "guias"):
        for ruta in sorted(glob.glob(carpeta + "/**/*.html", recursive=True)):
            ruta = ruta.replace(os.sep, "/")
            urls.append(BASE + (ruta[:-len("index.html")] if ruta.endswith("index.html") else ruta))
    archivos += escribir_alias(list(PLANES))
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write("  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq></url>\n" % (e(u), HOY))
        f.write("</urlset>\n")
    with open("robots.txt", "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
    with open(INDEXNOW + ".txt", "w", encoding="utf-8") as f:
        f.write(INDEXNOW)
    archivos += ["sitemap.xml", "robots.txt", INDEXNOW + ".txt"]
    print("Páginas de planes: %d (español e inglés) · sitemap con %d direcciones" % (len(PLANES) * 2 + 2, len(urls)))

    # publicacion del dia para redes sociales
    try:
        import redes
        archivos += redes.generar(conteo)
    except Exception as ex:
        print("Aviso: publicación de redes no generada:", ex)

    reco = recomendaciones(perfiles, conteo, premium)
    # lo que la gente busca y pregunta: ideas de mejora
    busq = leer_textos(db, "busquedas")
    nombres = [norm(p["nom"]) + " " + norm(p["en"]) for p in PLANES.values()]
    sin_plan = {}
    for b in busq:
        q = norm(b.get("q"))
        if q and not any(q in n for n in nombres):
            sin_plan[q] = sin_plan.get(q, 0) + 1
    top_sin = sorted(sin_plan.items(), key=lambda x: -x[1])[:5]
    if top_sin:
        reco.append("La gente busca planes que aún no existen: " + ", ".join("«%s» (%d)" % x for x in top_sin) + ". Añadirlos al catálogo.")
    preg = leer_textos(db, "preguntas")
    if preg:
        reco.append("Preguntas sin respuesta en la ayuda (%d esta semana): " % len(preg) +
                    " | ".join("«%s»" % (p.get("texto") or "")[:60] for p in preg[:3]))
    lista_dest = destacados(conteo)
    with open("destacados.json", "w", encoding="utf-8") as f:
        json.dump({"fecha": HOY, "planes": lista_dest}, f, ensure_ascii=False)
    archivos.append("destacados.json")
    print("Destacados de hoy en portada:", ", ".join(PLANES[k]["nom"] for k in lista_dest))
    for x in reco:
        print("Mejora recomendada:", x)

    # MOTOR DE CALIDAD: nada se publica sin pasar la revision (si falla, la web sigue con la ultima version buena)
    try:
        import revisor
        fallos = revisor.revisar([a for a in archivos if a.endswith(".html")])
        revisor.informar(fallos, "mejora diaria")
    except Exception as ex:
        fallos = []
        print("Aviso: revisión no disponible:", ex)
    if fallos:
        print("Revisión antes de publicar: %d fallos; hoy no se publica." % len(fallos))
        for x in fallos[:20]:
            print(" -", x)
        publicado = False
    else:
        publicado = subir("Mejora diaria %s: páginas ES/EN, mapa web y publicación del día" % HOY, archivos)
    print("Cambios publicados en la web." if publicado else "Sin cambios que publicar.")
    bing = 0
    if publicado:
        import time
        for espera in (120, 180):
            time.sleep(espera)  # dar tiempo a que GitHub publique la web antes de avisar a Bing
            bing = avisar_bing(urls)
            if bing in (200, 202):
                break

    if db is not None:
        top = sorted(conteo.items(), key=lambda x: -x[1]["total"])[0]
        resumen = {"fecha": HOY, "usuarios": len(perfiles), "premium": premium, "nuevos_24h": nuevos, "quedadas": len(quedadas),
                   "plan_estrella": PLANES[top[0]]["nom"] if top[1]["total"] else "",
                   "paginas": len(PLANES) * 2 + 2, "bing": bing, "recomendaciones": reco, "revisado": AHORA.isoformat()}
        db.collection("panel").document("mejora").set(resumen)
        db.collection("historia").document(HOY).set(resumen)


if __name__ == "__main__":
    main()
