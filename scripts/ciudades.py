# -*- coding: utf-8 -*-
"""RealTribu - PAGINAS DE CIUDAD para captar gente desde Google y Bing.

Crea una pagina por ciudad en espanol (ciudades/miami.html) y en ingles
(ciudades/en/miami.html) para lo que la gente busca: "make friends in Miami",
"meet new people in Miami", "conocer gente en Miami", "amigos en Miami"...
Prioridad: Estados Unidos (mercado principal de Community16), y tambien Espana.
Nada se inventa: no hay cifras de gente ni opiniones; solo lo que la web hace de verdad.
La llama el motor de mejora diaria; devuelve las rutas creadas para el mapa del sitio.
"""
import html
import json
import os
import re
import unicodedata

from comun import PLANES

# (nombre, estado o region, pais, costa)
CIUDADES = [
    ("Miami", "Florida", "us", True), ("New York", "New York", "us", False), ("Los Angeles", "California", "us", True),
    ("Chicago", "Illinois", "us", False), ("Houston", "Texas", "us", False), ("Dallas", "Texas", "us", False),
    ("Austin", "Texas", "us", False), ("San Antonio", "Texas", "us", False), ("Orlando", "Florida", "us", False),
    ("Tampa", "Florida", "us", True), ("Fort Lauderdale", "Florida", "us", True), ("Atlanta", "Georgia", "us", False),
    ("Phoenix", "Arizona", "us", False), ("San Diego", "California", "us", True), ("San Francisco", "California", "us", True),
    ("Seattle", "Washington", "us", False), ("Denver", "Colorado", "us", False), ("Las Vegas", "Nevada", "us", False),
    ("Boston", "Massachusetts", "us", False), ("Washington DC", "District of Columbia", "us", False),
    ("Philadelphia", "Pennsylvania", "us", False),
    ("Madrid", "Comunidad de Madrid", "es", False), ("Barcelona", "Cataluña", "es", True), ("Valencia", "Comunidad Valenciana", "es", True),
    ("Sevilla", "Andalucía", "es", False), ("Málaga", "Andalucía", "es", True), ("Bilbao", "País Vasco", "es", False),
]

PLANES_CIUDAD = ["conocer", "desconocidos", "correr", "gimnasio", "padel", "senderismo", "cenar", "brunch", "cafe",
                 "fiesta", "cine", "tandem", "amigosmundo", "cita"]

TX = {
    "es": {
        "titulo": "Conocer gente en %s: amigos, planes y citas | RealTribu",
        "desc": "Haz amigos y conoce gente nueva en %s: deporte, cenas, fiesta, intercambio de idiomas o citas. Elige tu plan y queda hoy. Gratis.",
        "h1": "Conocer gente en <span>%s</span>",
        "lead": "¿Acabas de llegar a %s o quieres ampliar tu círculo? En RealTribu eliges un plan —correr, cenar, salir, practicar idiomas o conocer a alguien— y encuentras gente real de la ciudad que quiere exactamente lo mismo.",
        "cta": "Encontrar gente en %s", "pro": "Ver Premium · 5 €/mes",
        "planes": "Planes para hacer en %s", "como": "Cómo funciona",
        "pasos": ["Elige tu plan entre 154 en 14 secciones.", "Mira quién quiere lo mismo cerca de ti, con filtros de distancia y edad.",
                  "Escríbele por el chat privado o apúntate a una quedada con fecha."],
        "gratis": "<b>Gratis:</b> perfil, Deportes, Grupos de apoyo, chat privado y avisos en Telegram. <b>Premium (5 €/mes):</b> las 14 secciones, la sección Internacional, tarjeta destacada y modo incógnito.",
        "faq": [("¿Es gratis conocer gente en %s con RealTribu?", "Sí. Crear el perfil y usar Deportes, Grupos de apoyo, el chat privado y los avisos en Telegram es gratis. Premium cuesta 5 € al mes y se cancela cuando quieras."),
                ("¿Puedo ir con un amigo o con mi pareja?", "Sí. En tu perfil indicas si vas solo, con un amigo o amiga o en pareja, y puedes filtrar por eso."),
                ("¿Es seguro?", "Solo mayores de 18, chats privados entre dos personas, bloqueo y denuncia con un toque, y tu ubicación nunca es exacta.")],
        "otras": "Otras ciudades", "todas": "Todas las ciudades", "otro": "English", "entrar": "Entrar gratis",
        "itit": "Conocer gente en tu ciudad | RealTribu", "ih1": "Conocer gente en <span>tu ciudad</span>",
        "idesc": "Haz amigos y conoce gente nueva en Miami, Nueva York, Los Ángeles, Madrid, Barcelona y más ciudades.",
        "us": "Estados Unidos", "es": "España", "pref": "ciudades/", "copy": "Community16 LLC",
    },
    "en": {
        "titulo": "Meet people in %s: friends, plans & dates | RealTribu",
        "desc": "Make friends and meet new people in %s: sports, dinners, nightlife, language exchange or dates. Pick your plan and meet today. Free.",
        "h1": "Make friends in <span>%s</span>",
        "lead": "New in %s or want to grow your circle? On RealTribu you pick a plan —running, dinner, a night out, language exchange or meeting someone— and find real people in the city who want exactly the same.",
        "cta": "Find people in %s", "pro": "See Premium · €5/month",
        "planes": "Things to do with new people in %s", "como": "How it works",
        "pasos": ["Pick your plan from 154 in 14 sections.", "See who wants the same near you, with distance and age filters.",
                  "Message them in private chat or join a meetup with a date."],
        "gratis": "<b>Free:</b> profile, Sports, Support groups, private chat and Telegram alerts. <b>Premium (€5/month):</b> all 14 sections, the International section, featured card and incognito mode.",
        "faq": [("Is it free to meet people in %s with RealTribu?", "Yes. Your profile, Sports, Support groups, private chat and Telegram alerts are free. Premium is €5 a month and you can cancel anytime."),
                ("Can I go with a friend or my partner?", "Yes. On your profile you say whether you come alone, with a friend or as a couple, and you can filter by it."),
                ("Is it safe?", "18+ only, private one-to-one chats, block and report in one tap, and your location is never exact.")],
        "otras": "Other cities", "todas": "All cities", "otro": "Español", "entrar": "Join free",
        "itit": "Meet new people in your city | RealTribu", "ih1": "Make friends in <span>your city</span>",
        "idesc": "Make friends and meet new people in Miami, New York, Los Angeles, Chicago, Madrid, Barcelona and more cities.",
        "us": "United States", "es": "Spain", "pref": "ciudades/en/", "copy": "Community16 LLC",
    },
}


def e(s):
    return html.escape(str(s), quote=True)


def slug(nombre):
    s = unicodedata.normalize("NFD", nombre.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def ruta(c, lang):
    return TX[lang]["pref"] + ("%s.html" % slug(c) if c else "")


def plantilla(lang, base, titulo, desc, c, cuerpo, ld):
    t = TX[lang]
    otro = "en" if lang == "es" else "es"
    raiz = "../" if lang == "es" else "../../"
    hacia = ("en/" if lang == "es" else "../") + ("%s.html" % slug(c) if c else "")
    app = raiz + "index.html?lang=%s" % lang
    try:
        from mejora import ESTILO
    except Exception:
        ESTILO = ""
    return """<!doctype html>
<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">
<link rel="alternate" hreflang="es" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">
<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">
<meta property="og:image" content="%sog.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b12"><link rel="icon" type="image/svg+xml" href="%sfavicon.svg">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>%s .pasos{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px} .paso{background:var(--bg2);border:1px solid var(--line);border-radius:16px;padding:18px} details{background:var(--bg2);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:8px 0} summary{cursor:pointer;font-weight:600} .ctas{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0}</style>
<script type="application/ld+json">%s</script></head><body>
<header><div class="wrap top"><a class="logo" href="%s"><img src="%sfavicon.svg" alt="RealTribu">Real<b>Tribu</b></a>
<div class="acc"><a class="btn g" href="%s" hreflang="%s">%s</a><a class="btn" href="%s">%s</a></div></div></header>
<main class="wrap">%s</main>
<footer><div class="wrap">© RealTribu · %s · <a href="mailto:hola@realtribu.com">hola@realtribu.com</a></div></footer>
</body></html>
""" % (lang, e(titulo), e(desc), e(base + ruta(c, lang)), e(base + ruta(c, "es")), e(base + ruta(c, "en")),
       e(base + ruta(c, "en")), e(titulo), e(desc), e(base + ruta(c, lang)), base, raiz, ESTILO,
       json.dumps(ld, ensure_ascii=False), app, raiz, hacia, otro, t["otro"], app, t["entrar"], cuerpo, t["copy"])


def temporada_banner(c, lang):
    try:
        import sys
        import temporada
        return temporada.banner(c, lang, sys.modules[__name__])
    except Exception:
        return ""


def pagina_ciudad(c, region, pais, costa, lang, base):
    t = TX[lang]
    raiz = "../" if lang == "es" else "../../"
    app = raiz + "index.html?lang=%s&pais=%s&ciudad=%s" % (lang, pais, e(c).replace(" ", "+"))
    planes = [p for p in PLANES_CIUDAD if p in PLANES]
    if costa and "playa" in PLANES:
        planes.insert(3, "playa")
    tarjetas = "".join(
        '<a class="card" href="%splanes/%s%s.html">%s<small>%s</small></a>' % (
            raiz, "" if lang == "es" else "en/", p, e(PLANES[p]["nom"] if lang == "es" else PLANES[p]["en"]),
            e(PLANES[p]["sec_nom"] if lang == "es" else PLANES[p]["sec_en"]))
        for p in planes)
    otras = "".join('<a class="card" href="%s.html">📍 %s</a>' % (slug(x[0]), e(x[0])) for x in CIUDADES if x[2] == pais and x[0] != c)
    faq = [(q % c if "%s" in q else q, a) for q, a in t["faq"]]
    cuerpo = (
        '<section class="hero"><h1>%s</h1><p class="lead">%s</p>' % (t["h1"] % e(c), e(t["lead"] % c)) +
        '<div class="ctas"><a class="btn" href="%s">%s</a><a class="btn g" href="%s#premium">%s</a></div></section>' % (
            app, e(t["cta"] % c), app.split("?")[0] + "?lang=" + lang, e(t["pro"])) +
        '<div class="aviso">%s</div>' % t["gratis"] +
        temporada_banner(c, lang) +
        '<h2>%s</h2><div class="grid">%s</div>' % (e(t["planes"] % c), tarjetas) +
        '<h2>%s</h2><div class="pasos">%s</div>' % (e(t["como"]), "".join('<div class="paso"><b>%d.</b> %s</div>' % (i + 1, e(x)) for i, x in enumerate(t["pasos"]))) +
        '<h2>FAQ</h2>' + "".join("<details><summary>%s</summary><p>%s</p></details>" % (e(q), e(a)) for q, a in faq) +
        '<h2>%s</h2><div class="grid">%s<a class="card" href="./">🌍 %s</a></div>' % (e(t["otras"]), otras, e(t["todas"])))
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang,
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "RealTribu", "item": base},
              {"@type": "ListItem", "position": 2, "name": t["todas"], "item": base + ruta(None, lang)},
              {"@type": "ListItem", "position": 3, "name": c, "item": base + ruta(c, lang)}]}]
    titulo = t["titulo"] % c
    if len(titulo) > 65:  # que Google no lo corte
        titulo = titulo.split(":")[0] + " | RealTribu"
    return plantilla(lang, base, titulo, t["desc"] % c, c, cuerpo, ld)


def pagina_indice(lang, base):
    t = TX[lang]
    bloques = ""
    for pais in ("us", "es"):
        bloques += "<h2>%s</h2><div class=\"grid\">%s</div>" % (
            e(t[pais]), "".join('<a class="card" href="%s.html">📍 %s<small>%s</small></a>' % (slug(c), e(c), e(r))
                                for c, r, p, _ in CIUDADES if p == pais))
    cuerpo = '<section class="hero"><h1>%s</h1><p class="lead">%s</p></section>%s' % (t["ih1"], e(t["idesc"]), bloques)
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": t["itit"], "url": base + ruta(None, lang)}
    return plantilla(lang, base, t["itit"], t["idesc"], None, cuerpo, ld)


def generar(base):
    """Escribe todas las paginas de ciudad y devuelve sus rutas (para el mapa del sitio y el commit)."""
    rutas = []
    for lang in ("es", "en"):
        os.makedirs(TX[lang]["pref"], exist_ok=True)
        for c, region, pais, costa in CIUDADES:
            r = ruta(c, lang)
            with open(r, "w", encoding="utf-8") as f:
                f.write(pagina_ciudad(c, region, pais, costa, lang, base))
            rutas.append(r)
        r = ruta(None, lang) + "index.html"
        with open(r, "w", encoding="utf-8") as f:
            f.write(pagina_indice(lang, base))
        rutas.append(r)
    try:  # paginas de temporada (Navidad y Nochevieja...) mientras estan activas
        import sys
        import temporada
        rutas += temporada.generar(base, sys.modules[__name__])
    except Exception as ex:
        print("Aviso: páginas de temporada no generadas:", ex)
    return rutas
