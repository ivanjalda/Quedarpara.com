#!/usr/bin/env python3
"""Páginas de aterrizaje para quien llega desde Instagram, TikTok o Pinterest (ES y EN).

Motor cro_landings_canal: cada red no tenía página propia. Cada página repite
la promesa de las publicaciones (planes reales con gente de tu ciudad) y deja
una sola acción clara. Usa los mismos textos, precio y enlaces que las guías
ya publicadas; no crea precios ni enlaces de pago nuevos. Sin categorías +18.

Uso: python3 scripts/landing_redes.py  (genera instagram, tiktok y pinterest .html y en/*.html)
"""
import html
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://realtribu.com"

# Estilos y cabecera: los mismos de las guías (se copian del archivo publicado).
GUIA = os.path.join(RAIZ, "guias", "propositos-ano-nuevo-hacer-amigos.html")

PLANES = ["desconocidos", "afterwork", "brunch", "correr", "padel", "idiomas",
          "senderismo", "nuevociudad"]
CIUDADES = ["madrid", "barcelona", "miami", "new-york", "los-angeles", "houston"]

T0 = {
    "es": {
        "lang": "es", "otro": "en", "url": "/instagram.html", "url_otro": "/en/instagram.html",
        "title": "Vienes de Instagram: encuentra gente real para tu plan | RealTribu",
        "desc": "Bienvenido desde Instagram. En RealTribu quedas con gente real de tu ciudad para correr, cenar, hacer deporte o conocer gente nueva. Crea tu perfil gratis.",
        "otro_txt": "English", "entrar": "Entrar gratis",
        "h1": "¿Vienes de Instagram? <span>Ahora, el plan de verdad</span>",
        "lead": "Lo que te ha traído hasta aquí se vive fuera de la pantalla: gente real de tu ciudad que queda para correr, cenar, hacer deporte o simplemente conocer a alguien nuevo. Crea tu perfil gratis y elige tu primer plan.",
        "cta1": "Crear mi perfil gratis", "cta2": "Ver Premium · 5 €/mes",
        "como": "Cómo funciona en 3 pasos",
        "pasos": [
            ("1. Crea tu perfil gratis", "Con tu correo o tu cuenta de Google, en un minuto. Eliges tu ciudad y lo que te apetece hacer."),
            ("2. Elige un plan", "Deportes, comer y beber, cultura, naturaleza o grupos de apoyo: busca gente con tus mismas ganas."),
            ("3. Queda en un sitio público", "Habla por el chat privado y quedad en un lugar público. La primera vez, avisa a alguien de confianza."),
        ],
        "h_planes": "Planes para empezar",
        "h_ciudades": "Gente en tu ciudad",
        "gratis": "<b>Gratis:</b> perfil, Deportes, Grupos de apoyo, chat privado y avisos en Telegram. <b>Premium (5 €/mes):</b> las 14 secciones, la sección Internacional, tarjeta destacada y modo incógnito.",
        "seguro": "🔒 Pago seguro con Stripe. Sin permanencia: cancelas cuando quieras. Solo mayores de 18 años.",
        "h_faq": "Preguntas de quien llega desde Instagram",
        "faq": [
            ("¿Es gratis?", "Sí. Crear el perfil es gratis, y también Deportes, Grupos de apoyo, el chat privado y los avisos en Telegram. Premium cuesta 5 €/mes y abre las 14 secciones."),
            ("¿Quién hay en RealTribu?", "Personas mayores de 18 años que quieren hacer planes reales: deporte, salir, comer, cultura o conocer gente nueva en su ciudad o al viajar."),
            ("¿Es seguro quedar con gente nueva?", "Queda siempre en un sitio público, habla antes por el chat privado y avisa a alguien de confianza. En la guía «Primera quedada con gente nueva» tienes todos los consejos."),
            ("¿Y si voy solo?", "Es lo más normal: mucha gente llega sola a su primera quedada. Mira la guía «Planes para ir solo y conocer gente»."),
        ],
        "h_guias": "Guías gratis",
        "guias": [
            ("/guias/propositos-ano-nuevo-hacer-amigos.html", "🎆 Propósito 2027: hacer amigos nuevos"),
            ("/guias/primera-quedada-segura.html", "📖 Primera quedada con gente nueva"),
            ("/guias/planes-para-ir-solo.html", "📖 Planes para ir solo y conocer gente"),
            ("/guias/amigos-ciudad-nueva.html", "📖 Cómo hacer amigos en una ciudad nueva"),
        ],
        "home": "/index.html?lang=es", "planes_dir": "/planes/", "ciud_dir": "/ciudades/",
        "small_plan": "Ver gente", "small_ciudad": "Planes y gente",
        "legal": '<a href="/legal/privacy/">Privacidad</a> · <a href="/legal/terms/">Términos</a>',
        "titulo_pre": "Quedar para ",
    },
    "en": {
        "lang": "en", "otro": "es", "url": "/en/instagram.html", "url_otro": "/instagram.html",
        "title": "Coming from Instagram? Meet real people for your next plan | RealTribu",
        "desc": "Welcome from Instagram. On RealTribu you meet real people in your city to run, have dinner, play sports or make new friends. Create your free profile.",
        "otro_txt": "Español", "entrar": "Join free",
        "h1": "Coming from Instagram? <span>Now make the plan real</span>",
        "lead": "What brought you here happens off the screen: real people in your city meeting up to run, have dinner, play sports or simply meet someone new. Create your free profile and pick your first plan.",
        "cta1": "Create my free profile", "cta2": "See Premium · €5/month",
        "como": "How it works in 3 steps",
        "pasos": [
            ("1. Create your free profile", "With your email or Google account, in a minute. Pick your city and what you feel like doing."),
            ("2. Pick a plan", "Sports, food and drink, culture, nature or support groups: find people who want the same."),
            ("3. Meet in a public place", "Chat privately first and meet somewhere public. The first time, let someone you trust know."),
        ],
        "h_planes": "Plans to get started",
        "h_ciudades": "People in your city",
        "gratis": "<b>Free:</b> profile, Sports, Support groups, private chat and Telegram alerts. <b>Premium (€5/month):</b> all 14 sections, the International section, featured card and incognito mode.",
        "seguro": "🔒 Secure payment with Stripe. No commitment: cancel any time. Adults 18+ only.",
        "h_faq": "Questions from people coming from Instagram",
        "faq": [
            ("Is it free?", "Yes. Creating your profile is free, and so are Sports, Support groups, private chat and Telegram alerts. Premium is €5/month and opens all 14 sections."),
            ("Who is on RealTribu?", "Adults 18+ who want real plans: sports, going out, food, culture or meeting new people in their city or while travelling."),
            ("Is it safe to meet new people?", "Always meet in a public place, chat privately first and let someone you trust know. The guide \"First meetup with someone new\" has all the tips."),
            ("What if I go alone?", "That's completely normal: lots of people arrive alone at their first meetup. See the guide \"Things to do alone and meet people\"."),
        ],
        "h_guias": "Free guides",
        "guias": [
            ("/guias/en/new-years-resolution-make-new-friends.html", "🎆 2027 resolution: make new friends"),
            ("/guias/en/first-meetup-safety-tips.html", "📖 First meetup with someone new"),
            ("/guias/en/things-to-do-alone-and-meet-people.html", "📖 Things to do alone and meet people"),
            ("/guias/en/how-to-make-friends-in-a-new-city.html", "📖 How to make friends in a new city"),
        ],
        "home": "/index.html?lang=en", "planes_dir": "/planes/en/", "ciud_dir": "/ciudades/en/",
        "small_plan": "See people", "small_ciudad": "Plans and people",
        "legal": '<a href="/en/legal/privacy/">Privacy</a> · <a href="/en/legal/terms/">Terms</a>',
        "titulo_pre": "Meet people for ",
    },
}

CANALES = {
    "instagram": {"nombre": "Instagram", "emoji": "📸"},
    "tiktok": {"nombre": "TikTok", "emoji": "🎵"},
    "pinterest": {"nombre": "Pinterest", "emoji": "📌"},
}
GANCHO = {
    "es": {"instagram": "Ahora, el plan de verdad", "tiktok": "Del vídeo al plan de verdad", "pinterest": "De la idea al plan de verdad"},
    "en": {"instagram": "Now make the plan real", "tiktok": "From the video to a real plan", "pinterest": "From the idea to a real plan"},
}


def textos(canal):
    """Textos de un canal: copia los de Instagram cambiando solo el nombre de la red y el gancho."""
    import copy
    n = CANALES[canal]["nombre"]
    r = copy.deepcopy(T0)
    for l, c in r.items():
        c["canal"] = canal
        c["emoji"] = CANALES[canal]["emoji"]
        c["nombre"] = n
        c["url"] = c["url"].replace("instagram", canal)
        c["url_otro"] = c["url_otro"].replace("instagram", canal)
        for k in ("title", "desc", "h_faq"):
            c[k] = c[k].replace("Instagram", n)
        c["h1"] = c["h1"].replace("Instagram", n).replace(T0[l]["h1"].split("<span>")[1][:-7], GANCHO[l][canal])
    return r


T = textos("instagram")


def titulo_de(ruta, pre):
    """Nombre corto del plan o ciudad leído de su propia página (h1 o title)."""
    s = open(os.path.join(RAIZ, ruta.lstrip("/")), encoding="utf-8").read()
    i = s.find("<title>") + 7
    t = html.unescape(s[i:s.find("</title>", i)]).split("|")[0].split("·")[0].strip()
    return t[len(pre):] if t.startswith(pre) else t


def estilos():
    s = open(GUIA, encoding="utf-8").read()
    return s[s.find("<style>"):s.find("</style>") + 8]


def pagina(c):
    e = html.escape
    url = BASE + c["url"]
    planes = "".join(
        '<a class="card" href="%s%s.html">%s<small>%s</small></a>' % (
            c["planes_dir"], p, e(titulo_de(c["planes_dir"] + p + ".html", c["titulo_pre"]).capitalize()), c["small_plan"])
        for p in PLANES)
    ciudades = "".join(
        '<a class="card" href="%s%s.html">%s<small>%s</small></a>' % (
            c["ciud_dir"], ci, e(ci.replace("-", " ").title()), c["small_ciudad"])
        for ci in CIUDADES if os.path.exists(os.path.join(RAIZ, c["ciud_dir"].strip("/"), ci + ".html")))
    pasos = "".join('<div class="paso"><b>%s</b><p>%s</p></div>' % (e(a), e(b)) for a, b in c["pasos"])
    faq = "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(r)) for q, r in c["faq"])
    guias = "".join('<a class="card" href="%s">%s</a>' % (u, e(t)) for u, t in c["guias"])
    import json
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": c["lang"],
                     "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in c["faq"]]},
                    ensure_ascii=False)
    ctas = ('<div class="ctas"><a class="btn" href="%s">%s</a><a class="btn g" href="%s#premium">%s</a></div>'
            % (c["home"], e(c["cta1"]), c["home"], e(c["cta2"])))
    return f"""<!doctype html>
<html lang="{c['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(c['title'])}</title><meta name="description" content="{e(c['desc'])}"><link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es" href="{BASE}/{c['canal']}.html"><link rel="alternate" hreflang="en" href="{BASE}/en/{c['canal']}.html"><link rel="alternate" hreflang="x-default" href="{BASE}/{c['canal']}.html">
<meta property="og:title" content="{e(c['title'])}"><meta property="og:description" content="{e(c['desc'])}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b12"><link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap" rel="stylesheet">
{estilos()}
<style>.ctas{{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0}}.ig{{display:inline-block;font-size:14px;color:var(--mut);border:1px solid var(--line);border-radius:999px;padding:4px 12px}}</style>
<script type="application/ld+json">{ld}</script>
</head><body>
<header><div class="wrap top"><a class="logo" href="{c['home']}"><img src="/favicon.svg" alt="RealTribu">Real<b>Tribu</b></a>
<div class="acc"><a class="btn g" href="{c['url_otro']}" hreflang="{c['otro']}">{c['otro_txt']}</a><a class="btn" href="{c['home']}">{e(c['entrar'])}</a></div></div></header>
<main class="wrap"><section class="hero"><span class="ig">{c['emoji']} {c['nombre']} → RealTribu</span><h1>{c['h1']}</h1><p class="lead">{e(c['lead'])}</p>{ctas}<p style="color:var(--mut);font-size:14px">{e(c['seguro'])}</p></section>
<h2>{e(c['como'])}</h2><div class="pasos">{pasos}</div>
<h2>{e(c['h_planes'])}</h2><div class="grid">{planes}</div>
<h2>{e(c['h_ciudades'])}</h2><div class="grid">{ciudades}</div>
<div class="aviso">{c['gratis']}</div>
{ctas}
<h2>{e(c['h_faq'])}</h2>{faq}
<h2>{e(c['h_guias'])}</h2><div class="grid">{guias}</div>
</main>
<footer><div class="wrap">© RealTribu · Community16 LLC · <a href="mailto:hola@realtribu.com">hola@realtribu.com</a></div></footer>
<script>window.LANG=(document.documentElement.lang||'es').slice(0,2)==='en'?'en':'es'</script><script src="/asistente.js" defer></script>
<!--c16:legales--><nav aria-label="Legal" style="width:100%;padding:12px clamp(16px,3vw,48px);font-size:.85rem;opacity:.85">{c['legal']} · Community16 LLC</nav><!--/c16:legales--></body></html>
"""


def main():
    for canal in CANALES:
        for c in textos(canal).values():
            destino = os.path.join(RAIZ, c["url"].lstrip("/"))
            with open(destino, "w", encoding="utf-8") as f:
                f.write(pagina(c))
            print("escrita", c["url"])


if __name__ == "__main__":
    main()
