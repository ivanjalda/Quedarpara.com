# -*- coding: utf-8 -*-
"""RealTribu - PAGINAS DE TEMPORADA POR CIUDAD (las crea el motor de mejora con las de ciudad).

En fechas señaladas mucha gente busca "qué hacer en Nochevieja en Miami" o "make friends for Christmas in New York".
Mientras dura cada temporada (y desde 30 dias antes) se crea una pagina por ciudad y por idioma con los planes
de RealTribu que encajan. No se inventa nada: ni eventos, ni lugares, ni cifras; solo planes que existen en la web.
Fuera de temporada la pagina se mantiene (Google la reconoce el año siguiente) pero deja de enlazarse desde la ciudad.
"""
import datetime

from comun import PLANES

# (id, desde (mes, dia), hasta (mes, dia), planes)
TEMPORADAS = [
    ("navidad", (11, 1), (1, 6), ["cenar", "desconocidos", "fiesta", "conciertos", "brunch", "patinaje", "amigosmundo", "soledad", "perdida"]),
]

TX = {
    "navidad": {
        "es": {"slug": "navidad", "titulo": "Navidad y Nochevieja en %s: gente para quedar | RealTribu",
               "corto": "Navidad y Nochevieja en %s | RealTribu",
               "desc": "¿Pasas las fiestas en %s y quieres plan? Cenas, fiesta de Nochevieja, conciertos o simplemente compañía: encuentra gente de tu ciudad que quiere lo mismo.",
               "h1": "Navidad y Nochevieja en <span>%s</span>",
               "lead": "Si estas fiestas estás en %s lejos de casa, acabas de llegar o tus amigos se van, no tienes por qué pasarlas solo. En RealTribu eliges el plan y encuentras gente real de la ciudad que busca exactamente lo mismo.",
               "planes": "Planes para estas fiestas en %s", "apoyo": "Si estas fechas se te hacen cuesta arriba, en Grupos de apoyo (gratis) hay gente que se acompaña con respeto.",
               "cta": "Buscar plan para las fiestas", "ciudad": "Más planes en %s", "banner": "🎄 Planes para Navidad y Nochevieja en %s"},
        "en": {"slug": "christmas", "titulo": "Christmas & New Year's Eve in %s: meet people | RealTribu",
               "corto": "Christmas & New Year's Eve in %s | RealTribu",
               "desc": "Spending the holidays in %s and want plans? Dinners, a New Year's Eve party, concerts or just company: find people in your city who want the same.",
               "h1": "Christmas & New Year's Eve in <span>%s</span>",
               "lead": "If you're in %s for the holidays far from home, just moved, or your friends are away, you don't have to spend them alone. On RealTribu you pick a plan and find real people in the city who want exactly the same.",
               "planes": "Holiday plans in %s", "apoyo": "If this time of year feels hard, Support groups (free) are a respectful place to keep each other company.",
               "cta": "Find a holiday plan", "ciudad": "More plans in %s", "banner": "🎄 Christmas & New Year's Eve plans in %s"},
    },
}


def activas(hoy=None):
    """Temporadas cuyo periodo (desde 30 dias antes) incluye hoy."""
    hoy = hoy or datetime.date.today()
    out = []
    for tid, (m1, d1), (m2, d2), planes in TEMPORADAS:
        ini = datetime.date(hoy.year, m1, d1)
        fin = datetime.date(hoy.year + (1 if (m2, d2) < (m1, d1) else 0), m2, d2)
        if (m2, d2) < (m1, d1) and hoy < datetime.date(hoy.year, m1, d1) - datetime.timedelta(days=30):
            ini, fin = datetime.date(hoy.year - 1, m1, d1), datetime.date(hoy.year, m2, d2)
        if ini - datetime.timedelta(days=30) <= hoy <= fin:
            out.append((tid, [p for p in planes if p in PLANES]))
    return out


def ruta(tid, c, lang, ciudades):
    return ciudades.TX[lang]["pref"] + "%s-%s.html" % (TX[tid][lang]["slug"], ciudades.slug(c))


def pagina(tid, planes, c, pais, lang, base, ciudades):
    e, t = ciudades.e, TX[tid][lang]
    raiz = "../" if lang == "es" else "../../"
    app = raiz + "index.html?lang=%s&pais=%s&ciudad=%s" % (lang, pais, e(c).replace(" ", "+"))
    tarjetas = "".join('<a class="card" href="%splanes/%s%s.html">%s<small>%s</small></a>' % (
        raiz, "" if lang == "es" else "en/", p, e(PLANES[p]["nom"] if lang == "es" else PLANES[p]["en"]),
        e(PLANES[p]["sec_nom"] if lang == "es" else PLANES[p]["sec_en"])) for p in planes)
    cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p><div class="ctas"><a class="btn" href="%s">%s</a></div></section>' % (
        t["h1"] % e(c), e(t["lead"] % c), app, e(t["cta"])) +
        '<h2>%s</h2><div class="grid">%s</div>' % (e(t["planes"] % c), tarjetas) +
        '<div class="aviso">%s</div>' % e(t["apoyo"]) +
        '<div class="aviso">%s</div>' % ciudades.TX[lang]["gratis"] +
        '<h2><a href="__CIUDAD__">%s</a></h2>' % e(t["ciudad"] % c))
    titulo = t["titulo"] % c
    if len(titulo) > 65:
        titulo = t["corto"] % c
    if len(titulo) > 65:
        titulo = "%s · %s" % (c, "RealTribu")
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": titulo, "inLanguage": lang,
          "url": base + ruta(tid, c, lang, ciudades)}
    html = ciudades.plantilla(lang, base, titulo, t["desc"] % c, c, cuerpo, ld)
    propio = ciudades.slug(c) + ".html"
    html = html.replace(propio, "%s-%s" % (TX[tid][lang]["slug"], propio))
    if lang == "es":  # el enlace al otro idioma apunta al nombre de la otra version
        html = html.replace("en/navidad-", "en/christmas-")
    else:
        html = html.replace("../christmas-", "../navidad-")
        html = html.replace('es" href="%sciudades/christmas-' % base, 'es" href="%sciudades/navidad-' % base)
        html = html.replace(base + "ciudades/christmas-", base + "ciudades/navidad-")
    if lang == "es":
        html = html.replace(base + "ciudades/en/navidad-", base + "ciudades/en/christmas-")
    return html.replace("__CIUDAD__", propio)


def generar(base, ciudades):
    """Escribe las paginas de las temporadas activas; devuelve sus rutas."""
    rutas = []
    for tid, planes in activas():
        for lang in ("es", "en"):
            for c, region, pais, costa in ciudades.CIUDADES:
                r = ruta(tid, c, lang, ciudades)
                with open(r, "w", encoding="utf-8") as f:
                    f.write(pagina(tid, planes, c, pais, lang, base, ciudades))
                rutas.append(r)
    return rutas


def banner(c, lang, ciudades):
    """Enlace destacado desde la pagina de la ciudad mientras dura la temporada."""
    out = ""
    for tid, _ in activas():
        out += '<div class="aviso"><a href="%s-%s.html"><b>%s</b></a></div>' % (
            TX[tid][lang]["slug"], ciudades.slug(c), ciudades.e(TX[tid][lang]["banner"] % c))
    return out
