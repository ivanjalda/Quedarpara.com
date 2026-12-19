# -*- coding: utf-8 -*-
"""RealTribu - MOTOR DE PSICOLOGIA (cada dia).

Aplica lo que se sabe de como decide la gente para que mas visitantes se unan:
- Prueba frases de portada basadas en principios de psicologia (pertenencia, prueba social, facilidad,
  urgencia, curiosidad, autonomia) frente a la ganadora actual, y se queda con la que mas registros consigue.
- Analiza el embudo (visita -> abre registro -> se registra -> mira Premium -> paga) y dice donde se pierde la gente.
Deja el informe en Firebase (panel/psicologia). La web lee la prueba en sistema/ab.
"""
from datetime import datetime, timedelta, timezone

from comun import firebase
from pruebas import avanzar

AHORA = datetime.now(timezone.utc)

FRASES = [
    {"k": "control", "nombre": "Pregunta directa", "principio": "curiosidad",
     "es": {"h1": "¿Para qué quieres<br><span>quedar hoy?</span>",
            "sub": "Correr, salir de fiesta, cenar, hablar o conocer a alguien. Elige tu plan y encuentra gente de tu ciudad que quiere exactamente lo mismo."},
     "en": {"h1": "What do you want<br><span>to do today?</span>",
            "sub": "Go running, party, have dinner, talk or meet someone. Pick your plan and find people in your city who want exactly the same."}},
    {"k": "tribu", "nombre": "Encuentra tu tribu", "principio": "pertenencia",
     "es": {"h1": "Encuentra tu tribu<br><span>cerca de ti.</span>",
            "sub": "Gente real de tu ciudad con tus mismos planes: deporte, fiesta, cenas, apoyo o citas. Crear tu perfil es gratis."},
     "en": {"h1": "Find your tribe<br><span>near you.</span>",
            "sub": "Real people in your city with the same plans as you: sports, parties, dinners, support or dates. Your profile is free."}},
    {"k": "facil", "nombre": "Elige y queda", "principio": "facilidad",
     "es": {"h1": "Elige un plan.<br><span>Queda hoy.</span>",
            "sub": "Tres pasos: eliges lo que te apetece, ves quién quiere lo mismo cerca de ti y quedáis. Así de fácil y gratis."},
     "en": {"h1": "Pick a plan.<br><span>Meet today.</span>",
            "sub": "Three steps: choose what you feel like, see who wants the same nearby and meet up. That easy, and free."}},
    {"k": "social", "nombre": "Gente ya quedando", "principio": "prueba social",
     "es": {"h1": "Gente real ya está<br><span>quedando cerca de ti.</span>",
            "sub": "Cada día se apunta gente nueva a correr, cenar, salir o hablar. Únete gratis y encuentra a los tuyos."},
     "en": {"h1": "Real people are already<br><span>meeting near you.</span>",
            "sub": "New people join every day to run, eat out, party or talk. Join for free and find your people."}},
    {"k": "hoy", "nombre": "Esta noche hay planes", "principio": "urgencia",
     "es": {"h1": "Esta noche hay planes.<br><span>¿Te apuntas?</span>",
            "sub": "No te quedes en casa. Mira qué planes hay hoy en tu ciudad y quién se apunta contigo."},
     "en": {"h1": "There are plans tonight.<br><span>Are you in?</span>",
            "sub": "Don't stay home. See what's on today in your city and who's joining you."}},
    {"k": "tuyo", "nombre": "Tú decides", "principio": "autonomía",
     "es": {"h1": "Tú eliges el plan,<br><span>nosotros la gente.</span>",
            "sub": "Solo, con un amigo o en pareja. En grupo o uno a uno. Tú decides cómo y con quién quedar."},
     "en": {"h1": "You pick the plan,<br><span>we bring the people.</span>",
            "sub": "Alone, with a friend or as a couple. In a group or one to one. You decide how and who to meet."}},
]


def embudo(db):
    desde = (AHORA - timedelta(days=14)).strftime("%Y-%m-%d")
    e = {"visita": 0, "abre_registro": 0, "registro": 0, "abre_premium": 0, "pago": 0}
    for x in db.collection("eventos").where("d", ">=", desde).stream():
        t = (x.to_dict() or {}).get("t")
        if t in e:
            e[t] += 1
    pasos = [("visita", "abre_registro", "Visitas que abren el registro", 0.08,
              "La portada no convence lo suficiente: el motor prueba frases nuevas."),
             ("abre_registro", "registro", "Quien abre el registro y termina el perfil", 0.35,
              "Se pierden al crear el perfil: conviene pedir menos datos al principio."),
             ("registro", "abre_premium", "Registrados que miran Premium", 0.15,
              "Pocos ven Premium: mostrar mejor qué se desbloquea (secciones con candado)."),
             ("abre_premium", "pago", "Quien mira Premium y paga", 0.05,
              "Miran Premium pero no pagan: probar una oferta de lanzamiento (antes se te pregunta).")]
    analisis, ideas = [], []
    for a, b, nombre, minimo, idea in pasos:
        if e[a] >= 20:
            t = e[b] / e[a]
            analisis.append("%s: %.0f %% (%d de %d)" % (nombre, t * 100, e[b], e[a]))
            if t < minimo:
                ideas.append(idea)
        else:
            analisis.append("%s: aún pocos datos (%d)" % (nombre, e[a]))
    return e, analisis, ideas


def main():
    db = firebase()
    if db is None:
        print("Falta FIREBASE_CUENTA")
        return
    # el motor de competencia ordena la cola: primero el principio que mas usan hoy los competidores
    biblioteca = FRASES
    try:
        d = db.collection("sistema").document("competencia").get()
        orden = ((d.to_dict() or {}).get("orden_principios") or []) if d.exists else []
        if orden:
            resto = sorted(FRASES[1:], key=lambda v: orden.index(v["k"]) if v["k"] in orden else 99)
            biblioteca = [FRASES[0]] + resto
    except Exception as ex:
        print("Aviso: sin orden de la competencia:", ex)
    nota, historia = avanzar(db, "t", biblioteca, "Frase de portada")
    e, analisis, ideas = embudo(db)
    lecciones = [h["leccion"] for h in historia[:5]]
    db.collection("panel").document("psicologia").set({
        "fecha": AHORA.isoformat(), "embudo_14d": e, "analisis": analisis, "ideas": ideas,
        "recomendaciones": ideas, "lecciones": lecciones, "prueba": nota,
        "resumen": (ideas[0] if ideas else "Embudo sano o aún con pocos datos") + " · " + nota})
    print("\n".join(analisis + ideas))


if __name__ == "__main__":
    main()
