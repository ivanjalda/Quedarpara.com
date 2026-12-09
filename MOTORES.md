# Motores de RealTribu (inventario real, sin duplicados)

Cada motor es un trabajo automático de GitHub Actions con su forma de medirse (documento en Firestore `panel/*` o resultado del turno).

## En marcha (main) — 17
| # | Motor | Cada cuánto | Cómo se mide |
|---|---|---|---|
| 1 | Director (informa a YARVIS) | diario | estado en YARVIS |
| 2 | Gestión (operaciones y altas) | diario | panel/gestion |
| 3 | Mantenimiento (web y enlaces) | diario | panel/mantenimiento |
| 4 | Mejora (páginas de planes, mapa del sitio) | diario | páginas nuevas en el mapa |
| 5 | Premium automático (cobros Stripe → Premium) | cada 10 min | panel/premium |
| 6 | Telegram (bot @RealTribuBot) | continuo | panel/telegram |
| 7 | Soporte (atención al cliente) | horario | panel/soporte |
| 8 | Relaciones (quién quiere quedar contigo) | diario | panel/relaciones |
| 9 | Diseño (pruebas A/B) | diario | sistema/ab |
| 10 | Psicología de venta (orden de frases) | diario | panel/psicologia |
| 11 | Viralidad C16 | diario | panel/viralidad |
| 12 | Predicción C16 | diario | panel/prediccion |

## Programados y probados en seco (esperan el sí del dueño) — 12
| # | Motor | PR | Cómo se mide |
|---|---|---|---|
| 13 | Páginas de ciudad (54 ES/EN) | #2 | páginas generadas |
| 14 | Revisión de calidad antes de publicar | #7 | fallos = 0 |
| 15 | Competencia (Meetup, Timeleft, Bumble BFF) | #7 | panel/competencia |
| 16 | Redes con botón «🚫 No publicar» | #8 | panel/redes |
| 17 | Moderación de perfiles | #9 | panel/moderacion |
| 18 | Activación de perfiles incompletos | #9 | panel/activacion (completados tras aviso) |
| 19 | SEO técnico | #9 | panel/seo (nota 0-100) |
| 20 | Recuperación de pagos sin terminar | #10 | panel/recuperacion (pagaron tras el recordatorio) |
| 21 | Bajas y sus motivos | #10 | panel/bajas (bajas, días, motivos) |
| 22 | Velocidad de todas las páginas | #11 | panel/velocidad (nota 0-100) |
| 23 | Accesibilidad | #11 | panel/accesibilidad (nota 0-100) |
| 24 | Consumo del plan gratis de Firebase | #13 | panel/cuota (% de espacio y escrituras) |
| 25 | Temas que más preguntan al asistente | #14 | panel/asistente (% respondidas, dudas prioritarias) |
| 26 | Escaparate de quedadas reales en la portada | #16 | panel/escaparate (quedadas publicadas por país) |
| 27 | Referidos (invita a un amigo) | #17 | panel/referidos (altas por invitación, Premium) |
| 28 | Valoraciones de quedadas | #18 | panel/valoraciones (nota media, por plan y ciudad) |
| 29 | Idiomas ES/EN | #19 | panel/idiomas (claves sin traducir, nota 0-100) |

## Siguientes hasta 70, por impacto en ventas (sin repetir lo que ya hacen otros)
Ya cubierto y NO se duplica: embudo (psicología), gente nueva y recordatorios de quedadas y reactivación semanal (relaciones), denuncias y limpieza (soporte), web caída (mantenimiento), Bing/IndexNow (mejora), enlaces rotos (revisión de calidad), contraste (diseño).

27 artículos por ciudad y plan · 29 verificación de foto · 30 copia de seguridad privada de Firestore · 32 horario de publicación que más funciona · 34-70 se definen con los datos de los motores 20-33.
