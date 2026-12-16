# -*- coding: utf-8 -*-
"""Ola 150 · motores propios de RealTribu (equipo Fogata). Plataforma solo para mayores de 18 anos.
REGLA DEL DUENO: las categorias para adultos (citas, citas en grupo, swinger, trios, sexo en grupo, liberal, ban nocturno, speed dating)
no se promocionan nunca en redes ni en las portadas y centros (hubs) de la web: todo motor de este archivo las excluye de forma explicita."""
import hashlib
import json
import re
import threading
from collections import Counter, defaultdict

from base import *
from m_o1_seo import adulta, cta_url, indexables, semillas, seguras, slug, tabla, tokens
from m_ventas import frase_titulo

_C = threading.Lock()
LOGO = "foto de aspecto real o captura real con el logo de RealTribu; nada de renders planos ni recortes con borde feo"
ADULTAS_PALABRAS = r"\b(citas?|dating|swinger|tr[ií]os?|threesomes?|sexo|sex|liberal(?:es)?|ligar|hookups?|speed dating|ban[oñ]o nocturno|night bath|\+18)\b"


def palabras_adultas(ctx):
    return re.compile(ctx.cfg.get("adultas_palabras") or ADULTAS_PALABRAS, re.I)


def secciones(ctx):
    """{slug_plan: {"seccion": nombre, "premium": bool, "adulta": bool, "nombre": texto}} leido de planes/index.html (portada de los planes)."""
    with _C:
        c = getattr(ctx, "_tribu_sec", None)
        if c is not None:
            return c
        h = leer_texto("planes/index.html")
        out = {}
        for tit, cuerpo in re.findall(r"(?is)<h2>([^<]+)</h2>\s*<div class=\"grid\">(.*?)</div>", h):
            premium = "premium" in tit.lower()
            adult = "+18" in tit
            nombre = re.sub(r"\s*·\s*Premium", "", tit).strip()
            for href, txt in re.findall(r'(?is)<a class="card" href="/planes/([a-z0-9-]+)\.html">(.*?)</a>', cuerpo):
                out[href] = {"seccion": nombre, "premium": premium, "adulta": adult, "nombre": limpia(re.sub(r"<small>.*", "", txt, flags=re.S)).strip()}
        ctx._tribu_sec = out
        return out


def nombres_en_planes(ctx):
    """{slug_plan: nombre en ingles} leido de planes/en/index.html, para que las paginas en ingles no enseñen nombres en español."""
    with _C:
        c = getattr(ctx, "_tribu_sec_en", None)
        if c is not None:
            return c
        h = leer_texto("planes/en/index.html") or ""
        out = {}
        for href, txt in re.findall(r'(?is)<a class="card" href="/planes/en/([a-z0-9-]+)\.html">(.*?)</a>', h):
            out[href] = limpia(re.sub(r"<small>.*", "", txt, flags=re.S)).strip()
        ctx._tribu_sec_en = out
        return out


def ciudades(ctx):
    """{slug: {"nombre": Madrid, "es": ruta, "en": ruta, "navidad": ruta}} de las paginas de ciudad."""
    with _C:
        c = getattr(ctx, "_tribu_ciu", None)
        if c is not None:
            return c
        pr = ctx.sitio.por_ruta()
        out = {}
        for r, p in pr.items():
            m = re.match(r"^ciudades/(en/)?([a-z0-9-]+)\.html$", r)
            if not m or m.group(2) == "index" or m.group(2).startswith(("navidad-", "christmas-")) or getattr(p, "redireccion", False):
                continue
            d = out.setdefault(m.group(2), {"nombre": None, "es": None, "en": None})
            d["en" if m.group(1) else "es"] = r
            h = p.h1[0] if p.h1 else ""
            mm = re.search(r"(?:\ben\b|\bin\b)\s+(.+)$", h.strip())
            if mm and not m.group(1):
                d["nombre"] = mm.group(1).strip()
            elif mm and not d["nombre"]:
                d["nombre"] = mm.group(1).strip()
        for k, d in out.items():
            d["nombre"] = d["nombre"] or k.replace("-", " ").title()
        ctx._tribu_ciu = out
        return out


def planes_seguros(ctx, solo_gratis=False):
    return {s: v for s, v in secciones(ctx).items() if not v["adulta"] and not adulta(ctx, "planes/%s.html" % s) and (not solo_gratis or not v["premium"])}


# ------------------------------------------------------------------ guardia de categorias para adultos
@motor("tribu_hubs_adultas_propuesta", "cumplimiento", "Regla del dueno: localiza los enlaces y textos que promocionan categorias para adultos en portadas y centros (ciudades, indice de planes) y deja un parche listo, sin aplicarlo.")
def tribu_hubs_adultas_propuesta(ctx):
    rx_url = re.compile(ctx.cfg.get("evitar_en_redes", r"^$"), re.I)
    rx_pal = palabras_adultas(ctx)
    hubs, parche = [], []
    for p in indexables(ctx):
        if rx_url.search(p.ruta):
            continue
        es_hub = p.ruta in ctx.cfg.get("portadas", []) or p.ruta.endswith("index.html") or re.match(r"^ciudades/(en/)?[a-z0-9-]+\.html$", p.ruta) or re.match(r"^(planes/(en/)?index|guias/(en/)?index)\.html$", p.ruta)
        if not es_hub:
            continue
        h = leer_texto(p.ruta)
        anclas = []
        for m in re.finditer(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>.*?</a>', h):
            href = m.group(1).split("#")[0].split("?")[0].lstrip("/")
            href = re.sub(r"^(\.\./)+", "", href)
            if rx_url.search(href) or rx_url.search("planes/" + href):
                anclas.append(m.group(0)[:200])
        txt_meta = " ".join([p.titulo, p.desc] + p.h1)
        pal = sorted(set(x.group(0).lower() for x in rx_pal.finditer(txt_meta)))
        if anclas or pal:
            hubs.append((p.ruta, len(anclas), ", ".join(pal)))
            parche.append({"archivo": p.ruta, "quitar_enlaces": anclas, "palabras_en_titulo_o_descripcion": pal})
    guardar_json("propuestas/tribu_hubs_adultas_propuesta/parche.json", {"fecha": hoy(), "regla": "quitar de portadas y centros los enlaces a categorias para adultos; la seccion sigue existiendo y accesible desde su propia pagina", "archivos": parche})
    por_tipo = Counter(("ciudades" if r.startswith("ciudades") else "planes" if r.startswith("planes") else "otros") for r, _, _ in hubs)
    cuerpo = "Centros y portadas con enlaces o palabras de categorias para adultos: **%d** (%s).\n\n" % (len(hubs), dict(por_tipo)) + tabla(["Pagina", "Enlaces a quitar", "Palabras en titulo o descripcion"], hubs[:40])
    cuerpo += "\n\nParche listo (sin aplicar) en `propuestas/tribu_hubs_adultas_propuesta/parche.json`. Decision del dueno: confirmar que se quitan estos enlaces y la palabra «citas» de titulos y descripciones; las paginas de esas categorias seguirian existiendo con su aviso +18.\n"
    ctx.propuesta("tribu_hubs_adultas_propuesta", "Categorias para adultos en portadas y centros", cuerpo, "informe")
    ctx.estado("tribu_hubs_adultas_propuesta", {"hubs_afectados": len(hubs), "por_tipo": dict(por_tipo), "ejemplos": [h[0] for h in hubs[:10]]})
    return R("%d portadas o centros promocionan categorias para adultos (parche listo, sin aplicar)" % len(hubs), len(hubs), 1 if hubs else 0,
             top=("Decidir si se quitan de %d centros los enlaces a categorias para adultos (parche listo)" % len(hubs)) if hubs else None)


@motor("tribu_guardia_adultas_total", "cumplimiento", "Escanea propuestas, estado, datos y bloques automaticos: ninguna pieza de redes, correo, captacion o enlace interno automatico puede nombrar o enlazar categorias para adultos.")
def tribu_guardia_adultas_total(ctx):
    import os
    rx_url = re.compile(ctx.cfg.get("evitar_en_redes", r"^$"), re.I)
    rx_pal = palabras_adultas(ctx)
    EXENTOS = {"tribu_hubs_adultas_propuesta.md", "tribu_guardia_adultas_total.md", "tribu_seguridad_categorias.md", "evolucion.md", "aprendizaje.md", "tribu_reglas_comunidad_cobertura.md", "tribu_titulos_ciudad_sin_citas.md", "leg_avisos_pie.md"}
    fugas = []
    for carp, exts in (("propuestas", (".md", ".html", ".csv")), ("estado", (".json",)), ("data", (".json",))):
        base = os.path.join(RAIZ, carp)
        for dp, ds, fs in os.walk(base):
            ds[:] = [d for d in ds if d != "historial"]
            for f in fs:
                rel = os.path.relpath(os.path.join(dp, f), RAIZ).replace(os.sep, "/")
                if f in EXENTOS or not f.endswith(exts) or "tribu_hubs_adultas_propuesta" in rel or "adulta" in f:
                    continue
                t = leer_texto(rel)
                urls = [u for u in re.findall(r"https?://[^\s\"')<>]+|/(?:planes|ciudades)/[^\s\"')<>]+", t) if rx_url.search(re.sub(r"^https?://[^/]+", "", u).lstrip("/"))]
                if urls:
                    fugas.append((rel, "enlace", urls[0][:70]))
                elif carp == "propuestas" and re.match(r"^(soc_|mail_|captacion_|cro_|com_|tribu_)", f) and rx_pal.search(t):
                    m = rx_pal.search(t)
                    fugas.append((rel, "palabra", t[max(0, m.start() - 20):m.end() + 20].replace("\n", " ")))
    marcados = []
    for p in indexables(ctx):
        if rx_url.search(p.ruta):
            continue
        h = leer_texto(p.ruta)
        for blk in re.findall(r"(?s)<!--c16:(?:rel|xsell|ciudades|planes)-->(.*?)<!--/c16:(?:rel|xsell|ciudades|planes)-->", h):
            if any(rx_url.search(re.sub(r"^(\.\./)+", "", x.lstrip("/"))) or rx_url.search("planes/" + x.lstrip("/")) for x in re.findall(r'href="([^"]+)"', blk)):
                marcados.append(p.ruta)
                break
    cuerpo = "Fugas en propuestas, estado y datos: %d. Bloques automaticos con enlaces a categorias para adultos: %d.\n\n" % (len(fugas), len(marcados)) + tabla(["Archivo", "Tipo", "Detalle"], fugas[:30]) + "\n\nBloques automaticos: " + ", ".join(marcados[:20])
    ctx.propuesta("tribu_guardia_adultas_total", "Guardia total: categorias para adultos", cuerpo, "informe")
    ctx.estado("tribu_guardia_adultas_total", {"fugas": fugas[:30], "bloques_automaticos_con_enlaces": marcados[:30]})
    mal = len(fugas) + len(marcados)
    return R("%d fugas de categorias para adultos en propuestas/datos y %d bloques automaticos que las enlazan" % (len(fugas), len(marcados)), mal, 1 if mal else 0,
             top=("Retirar fuga de categorias para adultos: %s" % (fugas[0][0] if fugas else marcados[0])) if mal else None)


@motor("tribu_titulos_ciudad_sin_citas", "seo", "Reescribe (como propuesta) los titulos y descripciones de las paginas de ciudad que usan «citas» o similares, para que el escaparate hable de amigos, deporte y planes.", ventas=True)
def tribu_titulos_ciudad_sin_citas(ctx):
    rx = palabras_adultas(ctx)
    filas, json_ = [], []
    for p in indexables(ctx):
        if not re.match(r"^ciudades/(en/)?[a-z0-9-]+\.html$", p.ruta) or adulta(ctx, p.ruta):
            continue
        if rx.search(p.titulo) or rx.search(p.desc or ""):
            nt = re.sub(r",?\s*(y |and )?(citas?|dating)\b", "", p.titulo, flags=re.I)
            nt = re.sub(r"\s{2,}", " ", nt).replace(": amigos, planes ", ": amigos y planes ").replace(": friends, plans ", ": friends and plans ")
            nd = re.sub(r",?\s*(o |or )?(citas?|dating)\b", "", p.desc or "", flags=re.I)
            nd = re.sub(r"\s+,", ",", re.sub(r"\s{2,}", " ", nd)).replace(" ,", ",")
            filas.append((p.ruta, p.titulo, nt))
            json_.append({"archivo": p.ruta, "titulo_actual": p.titulo, "titulo_propuesto": nt, "descripcion_actual": p.desc, "descripcion_propuesta": nd})
    guardar_json("propuestas/tribu_titulos_ciudad_sin_citas/cambios.json", {"fecha": hoy(), "cambios": json_})
    ctx.propuesta("tribu_titulos_ciudad_sin_citas", "Titulos de ciudad sin la palabra «citas»", "Paginas de ciudad con palabras de citas en titulo o descripcion: %d. Cambios listos (sin aplicar) en `propuestas/tribu_titulos_ciudad_sin_citas/cambios.json`.\n\n" % len(filas) + tabla(["Pagina", "Titulo actual", "Titulo propuesto"], filas[:25]))
    ctx.estado("tribu_titulos_ciudad_sin_citas", {"paginas": len(filas)})
    return R("%d paginas de ciudad con «citas» en titulo o descripcion (cambios listos, sin aplicar)" % len(filas), len(filas), 1 if filas else 0, top=("Decidir el cambio de titulo en %d paginas de ciudad (sin «citas»)" % len(filas)) if filas else None)


# ------------------------------------------------------------------ venta cruzada interna (aplica; nunca enlaza categorias para adultos)
@motor("tribu_cross_sell_ciudad_plan", "negocio", "Anade enlaces cruzados dentro de RealTribu: en cada plan «este plan en tu ciudad» y en cada ciudad «planes populares aqui», siempre con planes que no son para adultos.", ventas=True, aplica=True)
def tribu_cross_sell_ciudad_plan(ctx):
    ctx.limite = max(ctx.limite, 120)
    sec = planes_seguros(ctx)
    ciu = ciudades(ctx)
    pr = ctx.sitio.por_ruta()
    cand = []
    for p in indexables(ctx):
        m = re.match(r"^planes/(en/)?([a-z0-9-]+)\.html$", p.ruta)
        if m and m.group(2) in sec and not adulta(ctx, p.ruta):
            cand.append(p)
        elif re.match(r"^ciudades/(en/)?[a-z0-9-]+\.html$", p.ruta) and not re.match(r"^ciudades/(en/)?(index|navidad-|christmas-)", p.ruta):
            cand.append(p)
    slugs_pop = [s for s, v in sec.items() if v["seccion"] in ("🏃 Deportes", "🍽️ Comer y beber", "🌍 Internacional", "🎨 Cultura y aprender", "🏕️ Naturaleza y aventura") or "Deportes" in v["seccion"] or "Comer" in v["seccion"]]

    def rot(clave, lista, n):
        if not lista:
            return []
        i = int(hashlib.md5(clave.encode()).hexdigest(), 16) % len(lista)
        return [lista[(i + k * 3) % len(lista)] for k in range(min(n, len(lista)))]

    def tr(html, p):
        if tiene_marca(html, "xsell"):
            return None
        en = p.lang == "en"
        m = re.match(r"^planes/(?:en/)?([a-z0-9-]+)\.html$", p.ruta)
        if m:
            claves = sorted(k for k, v in ciu.items() if v["en" if en else "es"])
            sel = rot(m.group(1), claves, 6)
            if len(sel) < 4:
                return None
            nombre = (p.h1[0] if p.h1 else m.group(1))
            li = "".join('<a class="card" href="/%s">📍 %s</a>' % (ciu[k]["en" if en else "es"], esc(ciu[k]["nombre"])) for k in sel)
            tit = ("Find people for this plan in your city" if en else "Encuentra gente para este plan en tu ciudad")
        else:
            cm = re.match(r"^ciudades/(?:en/)?([a-z0-9-]+)\.html$", p.ruta)
            pool = [s for s in slugs_pop if ("planes/en/%s.html" % s if en else "planes/%s.html" % s) in pr]
            sel = rot(cm.group(1), pool, 6)
            if len(sel) < 4:
                return None
            n_en = nombres_en_planes(ctx) if en else {}
            li = "".join('<a class="card" href="/%s">%s</a>' % ("planes/en/%s.html" % s if en else "planes/%s.html" % s, esc(n_en.get(s) or sec[s]["nombre"])) for s in sel)
            tit = ("Popular plans in %s" % ciu.get(cm.group(1), {}).get("nombre", "")) if en else ("Planes populares en %s" % ciu.get(cm.group(1), {}).get("nombre", ""))
        b = bloque_marcado("xsell", '<section style="width:100%%;margin:28px 0"><h2>%s</h2><div class="grid">%s</div></section>' % (esc(tit), li))
        return insertar_antes(html, "</main>", b)
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    ctx.estado("tribu_cross_sell_ciudad_plan", {"candidatas": len(cand), "aplicadas_hoy": n, "planes_usados": len(slugs_pop)})
    return R("%d paginas con enlaces cruzados ciudad-plan anadidos hoy (%d candidatas); sin categorias para adultos" % (n, len(cand)), len(cand), 0)


# ------------------------------------------------------------------ ventas: arranque de cada ciudad y captacion local
def top_ciudades(ctx, n=10):
    existentes = ciudades(ctx)
    pref = [slug(c) for c in ctx.cfg.get("ciudades_deseadas", [])]
    orden = [c for c in pref if c in existentes] + [c for c in sorted(existentes) if c not in pref]
    return [(c, existentes[c]["nombre"]) for c in orden[:n]]


@motor("tribu_plan_semilla", "negocio", "Plan de arranque por ciudad: 3 quedadas semilla a la semana (deporte y cafe, siempre en sitio publico y de acceso gratuito) para que el primer usuario encuentre ya gente.", ventas=True)
def tribu_plan_semilla(ctx):
    libres = planes_seguros(ctx, solo_gratis=True)
    base = [s for s in ("correr", "caminar", "senderismo", "bici", "yoga", "futbol", "padel", "tenis", "baloncesto", "gimnasio") if s in libres]
    cafe = [s for s in ("cafe", "cenar", "brunch", "juegosmesa", "idiomas") if s in secciones(ctx) and not secciones(ctx)[s]["adulta"]]
    dias = [("sabado", "9:30", "parque o paseo conocido"), ("domingo", "11:00", "cafeteria con terraza"), ("jueves", "19:30", "zona deportiva o plaza publica")]
    ciu = top_ciudades(ctx, 10)
    out = []
    for i, (slg, nom) in enumerate(ciu):
        act = [base[(i + k) % len(base)] for k in range(2)] if base else []
        act += [cafe[i % len(cafe)]] if cafe else []
        filas = ["- %s %s · %s · punto de encuentro: %s (lugar publico y visible)" % (dias[k][0], dias[k][1], secciones(ctx).get(a, {}).get("nombre", a), dias[k][2]) for k, a in enumerate(act)]
        out.append("### %s\n%s\n- Primera semana: anunciar las 3 quedadas en la pagina de ciudad y en Telegram; objetivo: 10 personas apuntadas\n- Anfitrion: persona de confianza del equipo o voluntario con la guia de seguridad leida\n- Medida de exito: asistentes por quedada y cuantos repiten en 14 dias" % (nom, "\n".join(filas)))
    cuerpo = "Solo planes de la parte **gratuita** (Deportes y similares) para que cualquiera pueda probar sin pagar, y nunca categorias para adultos.\n\n" + "\n\n".join(out)
    ctx.propuesta("tribu_plan_semilla", "Quedadas semilla por ciudad", cuerpo)
    ctx.estado("tribu_plan_semilla", {"ciudades": [c[1] for c in ciu], "planes_gratis_usados": base[:6]})
    return R("quedadas semilla para %d ciudades con %d planes gratuitos" % (len(ciu), len(base)), 0, len(ciu), top="Arrancar las quedadas semilla en la primera ciudad" if ciu else None)


@motor("tribu_embajadores_ciudad", "captacion", "Programa de embajadores por ciudad: perfil, tareas mensuales, formacion en seguridad y mensajes de invitacion; sin pagos (los beneficios los decide el dueno).", ventas=True)
def tribu_embajadores_ciudad(ctx):
    ciu = top_ciudades(ctx, 10)
    fuentes = ctx.cfg.get("alianzas") or []
    cuerpo = ("## Perfil\nMayor de 18 anos, activo en su ciudad, con un grupo propio (club, idiomas, deporte) y sin antecedentes de conflictos en la plataforma.\n\n## Tareas mensuales\n- Organizar 2 quedadas en lugares publicos\n- Dar la bienvenida a los nuevos de su ciudad en Telegram\n- Avisar de cualquier incidencia por el canal de soporte\n\n"
              "## Formacion obligatoria\nGuia «primera quedada segura» + normas de la comunidad + protocolo de bloqueo y denuncia.\n\n## Beneficios (decision del dueno; no hay pagos desde aqui)\nInsignia visible, acceso anticipado a novedades y, si lo decide el dueno, Premium sin coste mientras sea embajador.\n\n"
              "## Donde encontrarlos\n%s\n\n## Mensaje de invitacion (ES)\n«Hola, vi que organizas quedadas en {ciudad}. En RealTribu buscamos embajadores que ayuden a que mas gente encuentre plan. Si te interesa, te cuento como funciona; sin compromiso.»\n\n## Mensaje de invitacion (EN)\n\"Hi, I saw you organise meetups in {city}. RealTribu is looking for ambassadors to help more people find plans. If you are interested I'll tell you how it works; no strings attached.\"\n\n## Ciudades prioritarias\n%s\n") % (
        "\n".join("- " + f for f in fuentes), ", ".join(c[1] for c in ciu))
    ctx.propuesta("tribu_embajadores_ciudad", "Programa de embajadores por ciudad", cuerpo)
    return R("programa de embajadores para %d ciudades prioritarias" % len(ciu), 0, 1, top="Decidir los beneficios del programa de embajadores")


NICHOS = [("Recien llegados a una ciudad", ["guias/amigos-ciudad-nueva.html", "planes/nuevociudad.html"], ["universidades (servicios de acogida)", "agencias de reubicacion", "coworkings"]),
          ("Ir solo a un plan", ["guias/planes-para-ir-solo.html", "planes-para-ir-solo.html"], ["blogs de viajes en solitario", "comunidades de running", "clubes de lectura"]),
          ("Amigos despues de los 30", ["guias/amigos-despues-de-los-30.html", "planes/mas40.html"], ["blogs de bienestar", "escuelas de idiomas para adultos", "clubes deportivos"]),
          ("Erasmus y estudiantes", ["planes/erasmus.html"], ["oficinas Erasmus", "asociaciones de estudiantes", "escuelas de idiomas"]),
          ("Expatriados y nomadas digitales", ["planes/expats.html", "planes/nomadas.html"], ["blogs de expatriados", "coworkings", "comunidades de nomadas"]),
          ("Intercambio de idiomas", ["planes/tandem.html", "planes/idiomas.html"], ["escuelas de idiomas", "bibliotecas", "cafeterias de intercambio"])]


@motor("tribu_nichos_alianzas", "captacion", "Segmentos de publico (recien llegados, ir solo, +30, Erasmus, expatriados, idiomas) con su pagina real de destino comprobada, socios posibles y mensaje de acercamiento.", ventas=True)
def tribu_nichos_alianzas(ctx):
    pr = ctx.sitio.conjunto()
    filas, out = [], []
    for nombre, paginas, socios in NICHOS:
        ex = [p for p in paginas if p in pr]
        filas.append((nombre, ", ".join(ex) or "SIN PAGINA", ", ".join(socios)))
        dest = ctx.sitio.url_de(ex[0]) if ex else cta_url(ctx, "es")
        out.append("### %s\n- Pagina de destino: %s%s\n- Socios posibles (negocios y organizaciones publicas): %s\n- Mensaje: «Hola, somos RealTribu, una plataforma para quedar con gente real. Preparamos una guia para %s que podria servir a vuestra comunidad: %s»" % (
            nombre, ex[0] if ex else "(crear)", "" if ex else "  ← hueco de contenido", ", ".join(socios), nombre.lower(), utm(dest, "alianza", "nicho")))
    huecos = [f[0] for f in filas if f[1] == "SIN PAGINA"]
    ctx.propuesta("tribu_nichos_alianzas", "Nichos de publico y alianzas", tabla(["Nicho", "Pagina de destino", "Socios posibles"], filas) + "\n\n" + "\n\n".join(out))
    ctx.estado("tribu_nichos_alianzas", {"nichos": len(NICHOS), "sin_pagina": huecos})
    return R("%d nichos; sin pagina propia: %s" % (len(NICHOS), ", ".join(huecos) or "ninguno"), len(huecos), len(NICHOS), top=("Crear pagina para el nicho «%s»" % huecos[0]) if huecos else None)


ESTACION = {"nieve": (12, 1, 2, 3), "esqui": (12, 1, 2, 3), "patinaje": (11, 12, 1, 2), "cenar": (11, 12, 1), "brunch": (3, 4, 5, 9, 10), "senderismo": (3, 4, 5, 9, 10), "acampada": (5, 6, 7, 8, 9), "barbacoa": (5, 6, 7, 8, 9),
            "playa": (6, 7, 8, 9), "surf": (6, 7, 8, 9), "nadar": (5, 6, 7, 8, 9), "correr": (3, 4, 5, 9, 10, 1), "bici": (4, 5, 6, 9, 10), "caminar": (1, 3, 4, 5, 9, 10), "yoga": (1, 9, 5), "gimnasio": (1, 9, 10), "idiomas": (9, 1, 10),
            "erasmus": (9, 2, 1), "tandem": (9, 10, 1), "cine": (11, 12, 1, 2), "juegosmesa": (11, 12, 1, 2), "museos": (10, 11, 3, 4)}


@motor("tribu_actividades_estacion", "negocio", "Que planes empujar cada mes segun la estacion en el hemisferio norte y sur, con las paginas reales de cada plan y las ciudades donde encajan mejor.", ventas=True)
def tribu_actividades_estacion(ctx):
    import datetime
    sec = planes_seguros(ctx)
    pr = ctx.sitio.conjunto()
    hoy_d = datetime.date.today()
    filas = []
    sur = [c for c in ctx.cfg.get("ciudades_deseadas", []) if c in ("Buenos Aires", "Santiago", "Montevideo", "Lima", "Sidney", "Melbourne", "Quito")]
    for k in range(3):
        mes = (hoy_d.month - 1 + k) % 12 + 1
        norte = [s for s, ms in ESTACION.items() if mes in ms and s in sec and "planes/%s.html" % s in pr]
        inv = {6: 12, 7: 1, 8: 2, 12: 6, 1: 7, 2: 8}
        mes_sur = (mes + 5 - 1) % 12 + 1
        sur_l = [s for s, ms in ESTACION.items() if mes_sur in ms and s in sec and "planes/%s.html" % s in pr]
        filas.append((mes, ", ".join(norte[:7]) or "-", ", ".join(sur_l[:7]) or "-"))
    cuerpo = tabla(["Mes", "Planes a empujar (hemisferio norte)", "Planes a empujar (hemisferio sur)"], filas)
    cuerpo += "\n\nCiudades del hemisferio sur en la lista de ciudades deseadas: %s.\n\nUso: calendario de redes (solo planes de esta lista), bloques de la portada de cada ciudad y campanas de correo. Nunca categorias para adultos.\n" % (", ".join(sur) or "ninguna")
    ctx.propuesta("tribu_actividades_estacion", "Planes de temporada por hemisferio", cuerpo)
    ctx.estado("tribu_actividades_estacion", {"meses": filas})
    return R("planes de temporada para los proximos 3 meses (norte: %s)" % filas[0][1][:60], 0, 3, top=("Empujar en redes esta temporada: %s" % filas[0][1].split(",")[0]) if filas[0][1] != "-" else None)


@motor("tribu_reglas_comunidad_cobertura", "cumplimiento", "Comprueba que las reglas de seguridad (sitio publico, avisar a alguien, denunciar, solo +18) estan escritas en la guia, los terminos y las secciones; lista donde faltan.")
def tribu_reglas_comunidad_cobertura(ctx):
    reglas = {"lugar publico": r"p[uú]blic[oa]s?|public place", "avisar a alguien": r"avisa|tell (someone|a friend)|persona de confianza|someone you trust", "denuncia o bloqueo": r"denunc|bloque|report|block", "mayores de 18": r"\+?18|mayores? de edad|adults? (only|aged)|over 18",
              "ubicacion no exacta": r"ubicaci[oó]n.{0,30}(exacta|aproximada)|location.{0,30}(exact|approximate)"}
    sitios = {"guia de seguridad": ["guias/primera-quedada-segura.html", "guias/en/first-meetup-safety-tips.html"], "terminos": ["legal/terms/index.html"], "portada": ["index.html", "en/index.html"], "faq de ciudad": ["ciudades/madrid.html", "ciudades/en/madrid.html"]}
    filas, falta = [], []
    for s, rutas in sitios.items():
        t = " ".join(leer_texto(r) for r in rutas)
        fila = [s]
        for k, rx in reglas.items():
            ok = bool(re.search(rx, t, re.I))
            fila.append("si" if ok else "NO")
            if not ok and s in ("guia de seguridad", "terminos"):
                falta.append((s, k))
        filas.append(fila)
    sec = secciones(ctx)
    ad = [p for p in indexables(ctx) if adulta(ctx, p.ruta) and re.match(r"^planes/(en/)?[a-z]+\.html$", p.ruta)]
    sin18 = [p.ruta for p in ad if not re.search(reglas["mayores de 18"], leer_texto(p.ruta), re.I)]
    cuerpo = tabla(["Lugar"] + list(reglas), filas) + "\n\nPaginas de categorias para adultos sin aviso +18: %d %s\n" % (len(sin18), ", ".join(sin18[:8]))
    ctx.propuesta("tribu_reglas_comunidad_cobertura", "Reglas de seguridad y comunidad: cobertura", cuerpo, "informe")
    ctx.estado("tribu_reglas_comunidad_cobertura", {"matriz": filas, "faltan_en_guia_o_terminos": falta, "paginas_adultas_sin_aviso_18": sin18[:20]})
    return R("%d reglas de seguridad ausentes en guia o terminos; %d paginas para adultos sin aviso +18" % (len(falta), len(sin18)), len(falta) + len(sin18), 1 if (falta or sin18) else 0,
             top=("Anadir al aviso o guia: %s" % ", ".join(k for _, k in falta[:3])) if falta else None)


@motor("tribu_confianza_seguridad_pagina", "conversion", "La seguridad es la duda n.1 antes de quedar con desconocidos: cuenta que planes y ciudades enlazan la guia de seguridad y propone el bloque exacto para los que no.", ventas=True)
def tribu_confianza_seguridad_pagina(ctx):
    guia = {"es": "guias/primera-quedada-segura.html", "en": "guias/en/first-meetup-safety-tips.html"}
    con, sin = [], []
    for p in seguras(ctx, indexables(ctx)):
        if not re.match(r"^(planes|ciudades)/", p.ruta) or re.match(r"^(planes|ciudades)/(en/)?(index|navidad-|christmas-)", p.ruta):
            continue
        h = leer_texto(p.ruta)
        (con if re.search(r"primera-quedada-segura|first-meetup-safety", h) else sin).append(p.ruta)
    tot = len(con) + len(sin)
    cuerpo = "Planes y ciudades revisados: %d. Enlazan la guia de seguridad: %d (%d %%). No la enlazan: %d.\n\n" % (tot, len(con), 100 * len(con) // max(1, tot), len(sin))
    cuerpo += "Bloque propuesto (cabe en una linea bajo el boton principal):\n- ES: «Quedar con seguridad: sitio publico, avisa a alguien y confia en tu instinto → [guia de primera quedada]»\n- EN: «Meet safely: public place, tell someone and trust your instinct → [first meetup guide]»\n\nEjemplos sin enlace: " + ", ".join(sin[:20])
    ctx.propuesta("tribu_confianza_seguridad_pagina", "Seguridad visible en planes y ciudades", cuerpo)
    ctx.estado("tribu_confianza_seguridad_pagina", {"con_enlace": len(con), "sin_enlace": len(sin)})
    return R("%d de %d planes y ciudades sin enlace a la guia de seguridad" % (len(sin), tot), len(sin), 1 if len(sin) > 20 else 0, top=("Enlazar la guia de seguridad desde %d planes y ciudades" % len(sin)) if len(sin) > 20 else None)


@motor("tribu_ciudades_duplicado", "seo", "Mide cuanto se parecen entre si las paginas de ciudad una vez cambiado el nombre: si son casi iguales, Google las trata como duplicadas; propone que dato local anadir a cada una.", ventas=True)
def tribu_ciudades_duplicado(ctx):
    ciu = ciudades(ctx)
    pr = ctx.sitio.por_ruta()

    def shingles(ruta, nombre):
        t = re.sub(re.escape(nombre), "CIUDAD", pr[ruta].texto, flags=re.I)
        w = re.findall(r"\w+", t.lower())
        return {" ".join(w[i:i + 5]) for i in range(max(0, len(w) - 4))}
    sets = {}
    for k, d in ciu.items():
        if d["es"] in pr:
            sets[k] = shingles(d["es"], d["nombre"])
    claves = sorted(sets)
    sims = []
    for i in range(len(claves)):
        for j in range(i + 1, min(len(claves), i + 12)):
            a, b = sets[claves[i]], sets[claves[j]]
            if a and b:
                sims.append((round(len(a & b) / len(a | b), 2), claves[i], claves[j]))
    media = sum(s for s, _, _ in sims) / max(1, len(sims))
    altos = [s for s in sims if s[0] > 0.9]
    cuerpo = "Ciudades comparadas: %d. Parecido medio (tras cambiar el nombre): %d %%. Parejas por encima del 90 %%: %d.\n\n" % (len(sets), int(media * 100), len(altos))
    cuerpo += "Cada ciudad deberia aportar al menos 3 datos propios: barrios o zonas con quedadas, clubes o locales habituales (solo reales), y la cifra real de planes activos en la ciudad. Sin eso, el contenido es una plantilla.\n\n" + tabla(["Parecido", "Ciudad A", "Ciudad B"], sorted(altos, reverse=True)[:20])
    ctx.propuesta("tribu_ciudades_duplicado", "Parecido entre paginas de ciudad", cuerpo)
    ctx.estado("tribu_ciudades_duplicado", {"ciudades": len(sets), "parecido_medio": round(media, 2), "parejas_sobre_90": len(altos)})
    return R("parecido medio entre ciudades: %d %% (%d parejas sobre el 90 %%)" % (int(media * 100), len(altos)), len(altos), 1 if media > 0.8 else 0,
             top=("Diferenciar las paginas de ciudad con datos locales reales (parecido medio %d %%)" % int(media * 100)) if media > 0.8 else None)


@motor("tribu_premium_claridad", "conversion", "Para cada seccion de planes dice si es gratis o Premium y comprueba que cada pagina de plan Premium lo explica y ofrece una alternativa gratuita; propone el texto exacto.", ventas=True)
def tribu_premium_claridad(ctx):
    sec = secciones(ctx)
    libres = [s for s, v in sec.items() if not v["premium"] and not v["adulta"]]
    sin_explicar, sin_alt = [], []
    n = 0
    for s, v in sec.items():
        if v["adulta"] or adulta(ctx, "planes/%s.html" % s) or not v["premium"]:
            continue
        for ruta in ("planes/%s.html" % s, "planes/en/%s.html" % s):
            if ruta not in ctx.sitio.conjunto():
                continue
            n += 1
            t = limpia(leer_texto(ruta))
            if not re.search(r"premium", t, re.I):
                sin_explicar.append(ruta)
            if not re.search(r"gratis|free", t, re.I):
                sin_alt.append(ruta)
    cuerpo = "Secciones: %d gratis, %d premium (una de ellas para adultos, no se promociona). Paginas de plan Premium revisadas: %d.\n\n- No explican que es Premium: %d\n- No ofrecen alternativa gratuita: %d\n\n" % (
        len({v['seccion'] for v in sec.values() if not v['premium']}), len({v['seccion'] for v in sec.values() if v['premium']}), n, len(sin_explicar), len(sin_alt))
    cuerpo += "Texto propuesto:\n- ES: «Este plan forma parte de Premium (5 €/mes, cancelas cuando quieras). Mientras tanto puedes usar gratis Deportes y Grupos de apoyo.»\n- EN: \"This plan is part of Premium (€5/month, cancel anytime). In the meantime you can use Sports and Support groups for free.\"\n\nEjemplos: " + ", ".join((sin_explicar + sin_alt)[:12])
    ctx.propuesta("tribu_premium_claridad", "Gratis y Premium: claridad por plan", cuerpo)
    ctx.estado("tribu_premium_claridad", {"planes_premium_revisados": n, "sin_explicar": len(sin_explicar), "sin_alternativa_gratis": len(sin_alt), "secciones_gratis": sorted({sec[s]["seccion"] for s in libres})})
    mal = len(sin_explicar) + len(sin_alt)
    return R("%d paginas de plan Premium: %d sin explicar Premium, %d sin alternativa gratis" % (n, len(sin_explicar), len(sin_alt)), mal, 1 if mal else 0, top=("Explicar Premium y la alternativa gratis en %d paginas de plan" % mal) if mal > 20 else None)


@motor("tribu_telegram_ciudades", "comunidad", "Plan de grupos de Telegram por ciudad con el bot oficial: nombre, mensaje fijado con las normas de seguridad, bienvenida y moderacion; solo ciudades con quedadas semilla.", ventas=True)
def tribu_telegram_ciudades(ctx):
    ciu = top_ciudades(ctx, 8)
    bot = "https://t.me/RealTribuBot" if "RealTribuBot" in leer_texto("index.html") else ctx.cfg.get("web", "")
    cuerpo = "Bot oficial: %s\n\n## Mensaje fijado (ES)\n«Bienvenido/a a RealTribu {ciudad}. Solo mayores de 18. Quedad siempre en lugares publicos, avisad a alguien de confianza y respetad a todos. Nada de contenido para adultos ni de publicidad. Para denunciar a alguien, escribe al bot.»\n\n## Mensaje fijado (EN)\n\"Welcome to RealTribu {city}. 18+ only. Always meet in public places, tell someone you trust and respect everyone. No adult content or advertising. To report someone, message the bot.\"\n\n" % bot
    cuerpo += "## Reglas de moderacion\n- Un moderador por cada 150 miembros; silenciar y expulsar sin discusion si hay acoso o contenido para adultos.\n- Los planes anunciados deben ser de la lista gratuita o de Premium, nunca categorias para adultos.\n- Mensaje semanal fijo con las 3 quedadas semilla.\n\n## Ciudades\n" + "\n".join("- RealTribu %s" % c[1] for c in ciu)
    ctx.propuesta("tribu_telegram_ciudades", "Grupos de Telegram por ciudad", cuerpo)
    return R("plan de grupos de Telegram para %d ciudades" % len(ciu), 0, len(ciu))


ROMPEHIELOS = {"Deportes": ["¿Cual es tu ritmo habitual? Asi formamos grupos parecidos.", "¿Prefieres quedar temprano o por la tarde?"], "Comer y beber": ["¿Hay algo que no comas? Elegimos sitio apto para todos.", "¿Prefieres un sitio tranquilo o animado?"],
               "Cultura y aprender": ["¿Que exposicion o libro te gustaria comentar?", "¿Vienes con alguien o vienes solo/a? Lo hablamos al llegar."], "Internacional": ["¿Que idioma quieres practicar y cual puedes ayudar a practicar?", "¿Cuanto tiempo llevas en la ciudad?"],
               "Naturaleza y aventura": ["¿Que nivel de dificultad te va bien?", "¿Llevas coche o nos organizamos?"], "Grupos de apoyo": ["Aqui nadie te juzga. ¿Quieres presentarte con lo que te apetezca contar?"]}


@motor("tribu_rompehielos", "comunidad", "Primeros mensajes y preguntas para romper el hielo por seccion de planes (ES/EN), educados y seguros; sin secciones para adultos. Mejora la asistencia a la primera quedada.", ventas=True)
def tribu_rompehielos(ctx):
    sec = {v["seccion"].split(" ", 1)[-1] for v in secciones(ctx).values() if not v["adulta"]}
    cuerpo = "".join("### %s\n%s\n\n" % (k, "\n".join("- " + x for x in v)) for k, v in ROMPEHIELOS.items() if any(k in s for s in sec))
    cuerpo += "## Reglas de estilo\nUna sola pregunta por mensaje, sin pedir telefono ni direccion en el primer contacto, proponer siempre sitio publico y hora concreta, y despedirse con «avisame cuando llegues».\n\n## Recordatorios de quedada\n- 24 h antes: «Manana quedas para {plan}. ¿Sigue en pie?»\n- 1 h antes: «En una hora: {plan} en {lugar}. Recuerda avisar a alguien de confianza.»\n- Despues: «¿Que tal fue? Tu opinion mejora las proximas quedadas.»\n"
    ctx.propuesta("tribu_rompehielos", "Mensajes para romper el hielo y recordatorios", cuerpo)
    return R("mensajes para %d secciones y 3 recordatorios de quedada" % len(ROMPEHIELOS), 0, len(ROMPEHIELOS))


@motor("tribu_invitar_amigos", "captacion", "Mecanismo de invitar amigos sin dinero de por medio: textos de compartir ES/EN con UTM, enlaces de WhatsApp/Telegram y recompensa de visibilidad (insignia), no de efectivo.", ventas=True)
def tribu_invitar_amigos(ctx):
    base = cta_url(ctx, "es").split("#")[0]
    es = "Me he apuntado a RealTribu para quedar con gente de mi ciudad (deporte, cafe, idiomas). Entra gratis aqui: " + utm(base, "invitacion", "amigos")
    en = "I joined RealTribu to meet people in my city (sports, coffee, languages). Join free here: " + utm(base + "?lang=en", "invitacion", "friends")
    import urllib.parse as up
    wa = "https://wa.me/?text=" + up.quote(es)
    tg = "https://t.me/share/url?url=%s&text=%s" % (up.quote(utm(base, "invitacion", "amigos_tg")), up.quote("Quedar con gente real en tu ciudad, gratis"))
    cuerpo = "## Textos\n- ES: %s\n- EN: %s\n\n## Enlaces de compartir\n- WhatsApp: %s\n- Telegram: %s\n\n## Reglas\n- Sin dinero ni premios en efectivo; reconocimiento con insignia «Trae gente» y prioridad en nuevas funciones.\n- Solo se invita a mayores de 18 anos; el mensaje no menciona categorias para adultos.\n- Medicion: clics con utm_source=invitacion en la analitica propia (con consentimiento).\n" % (es, en, wa, tg)
    ctx.propuesta("tribu_invitar_amigos", "Invitar amigos: textos y enlaces", cuerpo)
    return R("kit de invitacion listo (textos ES/EN, WhatsApp y Telegram)", 0, 1)
