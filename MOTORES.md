# Motores de RealTribu (inventario real, sin duplicados)

Cada motor es un trabajo automático de GitHub Actions con su forma de medirse (documento en Firestore `panel/*` o resultado del turno).

## En marcha (main) — 12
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

## Programados y probados en seco (esperan el sí del dueño) — 9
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

## Siguientes hasta 70, por impacto en ventas
El embudo (visita→alta→Premium) ya lo mide el motor 10 de psicología: no se duplica. · 23 avisos de quedadas cercanas · 24 coincidencias diarias por Telegram · 25 reseñas tras quedar · 26 referidos · 27 Bing/IndexNow · 28 enlaces rotos · 29 velocidad de página · 30 accesibilidad · 31 contenido de blog por ciudad · 32 eventos de temporada · 33 traducción revisada ES/EN · 34 seguridad (denuncias) · 35 verificación de foto · 36 perfiles inactivos · 37 reactivación a 30 días · 38 prueba de pago en seco · 39 copia de seguridad de Firestore · 40 límites gratis de Firebase · 41-70 se detallan según los datos de los motores 20-40.
