# -*- coding: utf-8 -*-
"""RealTribu - PUBLICACION DIARIA PARA REDES SOCIALES.

Cada dia prepara la publicacion del dia, lista para Instagram, Facebook, TikTok y Pinterest:
- Una imagen vertical 1080x1350 con el logo de RealTribu, en espanol y otra en ingles.
- El texto de la publicacion con sus etiquetas, en los dos idiomas, y el enlace a la pagina del plan.
El plan del dia va rotando (deporte, ocio y planes locos). Los numeros que aparecen son los reales.
Se guarda en publicaciones/AAAA-MM-DD/ y en publicaciones/ultima.json (el panel del dueno la muestra).
Cuando las cuentas de redes esten conectadas, el publicador automatico subira estos archivos.
"""
import json
import os
import shutil
from datetime import datetime, timezone

from comun import PLANES, base_url

AHORA = datetime.now(timezone.utc)
HOY = AHORA.strftime("%Y-%m-%d")
ROTA = [k for k, p in PLANES.items() if p["sec"] not in ("apoyo", "citas", "familia")]
GUARDAR_DIAS = 21

FUENTES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
FUENTES_N = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]

ETIQUETAS = {
    "es": "#RealTribu #quedadas #conocergente #planes #amigos #planesconamigos #ocio #%s",
    "en": "#RealTribu #meetpeople #makefriends #plans #socialclub #thingstodo #%s",
}


def fuente(tam, negrita=True):
    from PIL import ImageFont
    for f in (FUENTES if negrita else FUENTES_N):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default(size=tam)


def degradado(w, h, c1, c2):
    from PIL import Image
    img = Image.new("RGB", (w, h), c1)
    px = img.load()
    for y in range(h):
        for x in range(0, w, 1):
            t = (x / w * 0.5 + y / h * 0.5)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img


def logo(tam):
    """El logo de RealTribu (logo-512.png de la web), a tamano tam."""
    from PIL import Image
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logo-512.png")
    return Image.open(ruta).convert("RGBA").resize((tam, tam), Image.LANCZOS)


def partir(texto, f, ancho, d):
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        prueba = (actual + " " + p).strip()
        if d.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    return lineas


def imagen(plan, total, lang, ruta):
    from PIL import Image, ImageDraw
    W, H = 1080, 1350
    img = degradado(W, H, (11, 11, 18), (34, 16, 40)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # brillo de color
    brillo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(brillo)
    for i in range(40):
        a = int(3 + i * 0.6)
        bd.ellipse([W - 620 + i * 6, -260 + i * 6, W + 200 - i * 6, 560 - i * 6], fill=(255, 61, 127, a))
    img = Image.alpha_composite(img, brillo)
    d = ImageDraw.Draw(img)
    # cabecera con logo
    img.alpha_composite(logo(110), (80, 80))
    d.text((215, 102), "Real", font=fuente(56), fill=(243, 243, 248))
    w1 = d.textlength("Real", font=fuente(56))
    d.text((215 + w1, 102), "Tribu", font=fuente(56), fill=(255, 120, 90))
    # texto principal: "Plan de hoy" + nombre del plan
    nom = plan["nom"] if lang == "es" else plan["en"]
    d.text((80, 330), "PLAN DE HOY" if lang == "es" else "TODAY'S PLAN", font=fuente(44), fill=(255, 201, 77))
    y = 400
    tam = 120
    while tam > 76 and d.textlength(nom, font=fuente(tam)) > W - 160:
        tam -= 4
    for linea in partir(nom, fuente(tam), W - 160, d):
        d.text((80, y), linea, font=fuente(tam), fill=(255, 112, 100))
        y += int(tam * 1.17)
    sub = "Encuentra gente de tu ciudad que quiere lo mismo." if lang == "es" else "Find people in your city who want the same."
    y += 10
    for linea in partir(sub, fuente(52), W - 160, d):
        d.text((80, y), linea, font=fuente(52), fill=(243, 243, 248))
        y += 68
    # numeros reales
    if total >= 100:
        frase = ("%d personas ya se han apuntado." % total) if lang == "es" else ("%d people have already joined." % total)
    else:
        frase = "Gente real de tu ciudad ya está quedando." if lang == "es" else "Real people in your city are meeting up."
    y += 16
    d.text((80, y), frase, font=fuente(42, False), fill=(200, 200, 220))
    # tres pasos
    pasos = (["Elige tu plan", "Crea tu perfil gratis", "Queda hoy mismo"] if lang == "es"
             else ["Pick your plan", "Create your free profile", "Meet today"])
    py = max(H - 520, y + 70)
    for i, p in enumerate(pasos):
        cy = py + i * 82
        d.ellipse([80, cy, 136, cy + 56], fill=(255, 61, 127))
        n = str(i + 1)
        d.text((108 - d.textlength(n, font=fuente(34)) / 2, cy + 8), n, font=fuente(34), fill=(255, 255, 255))
        d.text((160, cy + 6), p, font=fuente(40, False), fill=(230, 230, 240))
    # boton
    texto_btn = "Entra en el enlace de la bio" if lang == "es" else "Tap the link in bio"
    f = fuente(46)
    bw = d.textlength(texto_btn, font=f) + 100
    by = H - 250
    boton = degradado(int(bw), 110, (255, 61, 127), (255, 154, 61)).convert("RGBA")
    m = Image.new("L", boton.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, boton.size[0] - 1, 109], radius=55, fill=255)
    img.paste(boton, (80, by), m)
    d = ImageDraw.Draw(img)
    d.text((130, by + 28), texto_btn, font=f, fill=(255, 255, 255))
    pie = ("%d planes · En grupo o uno a uno · Gratis" % len(PLANES)) if lang == "es" else ("%d plans · In a group or one to one · Free" % len(PLANES))
    d.text((80, H - 105), pie, font=fuente(34, False), fill=(154, 154, 179))
    img.convert("RGB").save(ruta, "PNG", optimize=True)


def textos(plan, total, base):
    url_es = base + "planes/%s.html" % plan["id"]
    url_en = base + "planes/en/%s.html" % plan["id"]
    nom_es, nom_en = plan["nom"].lower(), plan["en"].lower()
    gente_es = ("Ya hay %d personas apuntadas. " % total) if total >= 100 else "Gente real, planes reales. "
    gente_en = ("%d people have already joined. " % total) if total >= 100 else "Real people, real plans. "
    etiqueta = plan["id"]
    es = ("Plan de hoy: %s 🙌 ¿No tienes con quién?\n\n"
          "En RealTribu eliges tu plan y encuentras gente de tu ciudad que quiere exactamente lo mismo. %s"
          "Crear tu perfil es gratis.\n\n👉 %s\n\n%s") % (plan["nom"], gente_es, url_es, ETIQUETAS["es"] % etiqueta)
    en = ("Today's plan: %s 🙌 Nobody to go with?\n\n"
          "On RealTribu you pick your plan and find people in your city who want exactly the same. %s"
          "Creating your profile is free.\n\n👉 %s\n\n%s") % (plan["en"], gente_en, url_en, ETIQUETAS["en"] % etiqueta.replace("-", ""))
    titulo_pin_es = "Quedar para %s: encuentra gente en tu ciudad" % nom_es
    titulo_pin_en = "Meet people for %s in your city" % nom_en
    return {"es": es, "en": en, "pinterest": {"es": titulo_pin_es, "en": titulo_pin_en}, "enlace_es": url_es, "enlace_en": url_en}


def video(img, ruta):
    """Video vertical de 8 s (720x1280, ligero) para TikTok, Reels y Shorts a partir de la imagen del dia."""
    import subprocess
    filtro = ("[0:v]split[a][b];[a]scale=1536:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.12[bg];"
              "[b]scale=1080:1350,zoompan=z='1+0.04*on/240':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=240:s=1080x1350:fps=30[z];"
              "[bg]loop=loop=-1:size=1,fps=30[bgl];[bgl][z]overlay=0:285:shortest=1,"
              "fade=t=in:st=0:d=0.5,fade=t=out:st=7.5:d=0.5,scale=720:1280,format=yuv420p")
    try:
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", img, "-filter_complex", filtro, "-t", "8",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-movflags", "+faststart", ruta],
                           capture_output=True, text=True, timeout=180)
        return r.returncode == 0 and os.path.exists(ruta)
    except Exception as ex:
        print("Video no creado:", ex)
        return False


def generar(conteo):
    """Crea la publicacion de hoy y devuelve la lista de archivos para guardar en el repositorio."""
    dia = AHORA.timetuple().tm_yday
    pid = ROTA[dia % len(ROTA)]
    try:  # motor de viralidad: elige el plan segun lo que mejor funciona (si aun no hay datos, sigue la rotacion de siempre)
        import c16_viralidad as V
        pid = V.elegir_plan(ROTA, dia, pid)
    except Exception as ex:
        print("Viralidad (plan) no aplicada:", ex)
    plan = PLANES[pid]
    total = conteo.get(pid, {}).get("total", 0)
    carpeta = "publicaciones/%s" % HOY
    os.makedirs(carpeta, exist_ok=True)
    archivos = []
    for lang in ("es", "en"):
        ruta = "%s/%s.png" % (carpeta, lang)
        imagen(plan, total, lang, ruta)
        archivos.append(ruta)
        if video(ruta, "%s/%s.mp4" % (carpeta, lang)):
            archivos.append("%s/%s.mp4" % (carpeta, lang))
    datos = {"fecha": HOY, "plan": pid, "plan_nombre": plan["nom"], "apuntados": total,
             "imagen_es": carpeta + "/es.png", "imagen_en": carpeta + "/en.png"}
    if os.path.exists(carpeta + "/es.mp4"):
        datos.update({"video_es": carpeta + "/es.mp4", "video_en": carpeta + "/en.mp4"})
    datos.update(textos(plan, total, base_url()))
    try:  # gancho del dia segun el motor de viralidad + enlace con marca propia para medir clics
        archivos += V.aplicar(datos, pid, dia, os.path.exists(carpeta + "/es.mp4"))
        for l in ("es", "en"):
            u = datos.get("enlace_" + l)
            if u and datos.get(l):
                datos[l] = datos[l].replace(u, u + "?utm_content=" + datos["id_viral"])
    except Exception as ex:
        print("Viralidad (gancho) no aplicada:", ex)
    with open(carpeta + "/textos.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    with open("publicaciones/ultima.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    archivos += [carpeta + "/textos.json", "publicaciones/ultima.json"]
    # borrar publicaciones antiguas para no llenar el repositorio
    viejas = sorted(x for x in os.listdir("publicaciones") if len(x) == 10 and x[4] == "-")[:-GUARDAR_DIAS]
    for v in viejas:
        shutil.rmtree(os.path.join("publicaciones", v), ignore_errors=True)
        archivos.append(os.path.join("publicaciones", v))
    print("Publicación del día: %s (%s) · imágenes y vídeos ES y EN listos" % (plan["nom"], HOY))
    return archivos
