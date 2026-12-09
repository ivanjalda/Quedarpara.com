# Motores de RealTribu — equipo Fogata

Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.

**Resumen:** 80 motores reales = 15 que ya existian + 65 nuevos (de ellos 45 impulsan ventas o captacion de clientes, 69%).

Todos los motores nuevos corren en una sola vuelta diaria (`motores/ejecutar.py`, flujo `motores80.yml`), en paralelo y con tope de tiempo. Los que usan IA gratuita (Gemini, Groq, OpenRouter, Cloudflare) se reparten por dias de la semana y, sin claves, usan plantillas propias con datos reales de la web. Los cambios en la web solo son aditivos y pasan una puerta de calidad que revierte lo que falle; precios, pagos, correos a clientes y publicaciones en redes solo son propuestas.

## Equipo

| Rol | Responsable | Que hace |
|---|---|---|
| seo | **Mapa** (Jefa de SEO local) | SEO y visibilidad |
| contenido | **Plan** (Editor de planes y ciudades) | Contenido y producto |
| conversion | **Brasa** (Jefe de conversion) | Conversion y ventas |
| captacion | **Chispa** (Captacion y alianzas) | Captacion y alianzas |
| social | **Humo** (Redes sociales) | Redes sociales |
| email | **Ascua** (Email y retencion) | Correo y retencion |
| calidad | **Leña** (Calidad tecnica) | Calidad tecnica |
| datos | **Llama** (Datos y fiabilidad) | Datos y fiabilidad |
| cumplimiento | **Guardia** (Seguridad y legal) | Cumplimiento y legal |
| comunidad | **Corro** (Atencion y comunidad) | Atencion y comunidad |
| aprendizaje | **Cenizas** (Aprendizaje y evolucion) | Aprendizaje y evolucion |
| negocio | **Tribu** (Especialista en quedadas) | Especialidad del negocio |

## Motores nuevos (65)

| # | Motor | Rol | Que hace | Datos | Frecuencia | Ventas | Cambia la web | Estado |
|---|---|---|---|---|---|---|---|---|
| 1 | `seo_enlaces_rotos` | Mapa | Detecta enlaces internos e imagenes que apuntan a archivos que no existen. | sitio | diario |  | no (propuesta/estado) | operativo |
| 2 | `seo_canibalizacion` | Mapa | Detecta paginas que compiten por las mismas palabras clave en el titulo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 3 | `seo_robots` | Mapa | Mantiene robots.txt: mapa del sitio declarado y carpetas internas fuera de buscadores. | sitio | diario |  | si (aditivo) | operativo |
| 4 | `seo_sitemap_huerfanas` | Mapa | Publica sitemap-motores.xml con las paginas indexables que faltan en los mapas del sitio. | sitio | diario | si | si (aditivo) | operativo |
| 5 | `seo_indexnow` | Mapa | Avisa a Bing/Yandex (IndexNow) de las paginas nuevas o cambiadas por los motores. | IndexNow | diario | si | no (propuesta/estado) | operativo |
| 6 | `seo_og` | Mapa | Completa las etiquetas Open Graph (titulo, descripcion, imagen) para que los enlaces compartidos luzcan bien. | sitio | diario | si | si (aditivo) | operativo |
| 7 | `seo_enlaces_internos` | Mapa | Anade un bloque «Te puede interesar» con enlaces internos utiles a las paginas con pocos enlaces. | sitio | diario | si | si (aditivo) | operativo |
| 8 | `web_ancho_completo` | Leña | Regla del dueno: toda pagina ocupa todo el ancho; detecta contenedores con max-width fijo. | sitio | diario |  | no (propuesta/estado) | operativo |
| 9 | `web_logo_marca` | Leña | Regla del dueno: comprueba que el logo y el nombre de la marca estan en cada pagina. | sitio | diario |  | no (propuesta/estado) | operativo |
| 10 | `web_correo_marca` | Guardia | Decision del dueno: el contacto visible es el correo de la marca, nunca el personal. | sitio | diario |  | si (aditivo) | operativo |
| 11 | `kw_huecos` | Mapa | Cruza las palabras clave semilla del negocio con la web y lista las paginas nuevas que faltan (huecos de busqueda). | sitio | diario | si | no (propuesta/estado) | operativo |
| 12 | `kw_briefs` | Plan | Redacta briefs completos (esquema, preguntas, enlaces internos) para las 5 paginas nuevas mas prometedoras. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 13 | `kw_preguntas` | Mapa | Genera preguntas largas de busqueda (tipo «como», «cuanto», «que pasa si») por cada tema fuerte de la web. | sitio | diario | si | no (propuesta/estado) | operativo |
| 14 | `cro_cta_paginas` | Brasa | Lista las paginas mas visibles que no llevan a la suscripcion o al alta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 15 | `cro_embudo_pasos` | Brasa | Mide cuantos clics hay desde la portada hasta el alta/suscripcion (grafo real de enlaces). | sitio | diario | si | no (propuesta/estado) | operativo |
| 16 | `cro_autoridad_enlaces` | Brasa | Calcula que paginas tienen mas autoridad interna (PageRank) y cuales no empujan al alta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 17 | `cro_precios_coherencia` | Brasa | Solo lectura: compara los precios que aparecen en la web con los de yarvis/negocio.json y avisa de incoherencias. No cambia precios. | sitio | diario | si | no (propuesta/estado) | operativo |
| 18 | `cro_prueba_social` | Brasa | Reune cifras reales de la propia web (paginas, secciones, idiomas) para usar como prueba de confianza sin inventar nada. | sitio | diario | si | no (propuesta/estado) | operativo |
| 19 | `cro_titulares` | Brasa | Propone 3 variantes de titular y de boton para las 8 paginas mas importantes (pruebas A/B). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 20 | `cro_faq_objeciones` | Brasa | Redacta las objeciones tipicas de compra o registro y sus respuestas honestas, para la FAQ. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 21 | `cro_imanes` | Brasa | Propone 5 imanes de captacion gratuitos (guias, listas, plantillas) a partir de los temas reales de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 22 | `cro_estacional` | Brasa | Calendario de los proximos 90 dias con fechas y temporadas que mueven la demanda del negocio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 23 | `cro_paquetes` | Brasa | Propone estructura de planes y paquetes (gratis, premium, anual) como propuesta. No toca precios ni pagos. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 24 | `soc_calendario` | Humo | Calendario de publicaciones de 30 dias (canal, idioma, gancho, formato, enlace con UTM) con las paginas reales mas fuertes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 25 | `soc_calidad_filtro` | Leña | Filtro de calidad de redes (redes_calidad.json): rechaza piezas con renders planos, recortes feos o sin logo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 26 | `soc_pinterest` | Humo | Pines listos para revisar: titulo, descripcion con palabras clave, tablero y enlace con UTM por cada tema fuerte. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 27 | `soc_tiktok` | Humo | Guiones de TikTok de 15-30 segundos con gancho, 3 beats y cierre, sobre los temas reales de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 28 | `soc_instagram` | Humo | Carruseles e ideas de reel para Instagram y Facebook con portada, laminas y texto de apoyo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 29 | `soc_shorts` | Humo | Ideas de YouTube Shorts con titulo SEO y descripcion para cada tema fuerte. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 30 | `soc_ganchos` | Humo | Banco de 40 ganchos de apertura probados (preguntas, cifras, errores, promesas honestas) con los temas reales. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 31 | `soc_hashtags` | Humo | Hashtags y palabras clave por tema, sacados de los textos reales de la web (sin hashtags prohibidos de la marca). | sitio | diario | si | no (propuesta/estado) | operativo |
| 32 | `soc_utm` | Llama | Hoja de enlaces con UTM para cada canal y tema, para medir de donde llegan las visitas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 33 | `soc_telegram_posts` | Humo | Mensajes para el canal de Telegram del negocio: novedades reales de la semana con enlace. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 34 | `soc_foros` | Humo | Borradores de respuestas utiles (con aviso de que eres de la marca) para foros, Reddit y Quora; sin spam. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 35 | `soc_backlinks` | Chispa | Lista de objetivos de enlaces (directorios, blogs, universidades, medios) y borrador de mensaje de contacto. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 36 | `soc_afiliados` | Chispa | Propone programas de afiliacion y alianzas gratuitas adecuados al negocio, con el mensaje de propuesta. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 37 | `soc_prensa` | Chispa | Angulos de prensa con datos reales de la web y borrador de nota para medios y bloggers. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 38 | `soc_mercados` | Chispa | Borradores de fichas para plataformas de venta de productos digitales (Gumroad, Hotmart, KDP, Udemy, Etsy) cuando encajan. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 39 | `mail_bienvenida` | Ascua | Secuencia de bienvenida de 5 correos (borradores para Brevo) con la ayuda mas util de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 40 | `mail_reactivacion` | Ascua | Correos para recuperar a suscriptores inactivos (win-back), 3 pasos, borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 41 | `mail_alta_abandonada` | Ascua | Correos para quien empezo el alta o miro Premium y no termino (recuperacion), borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 42 | `mail_asuntos` | Ascua | Banco de asuntos de correo (30) por tema real, con longitud adecuada y sin trucos engañosos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 43 | `mail_boletin_semanal` | Ascua | Borrador del boletin semanal con las paginas nuevas o mas fuertes de la semana. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 44 | `com_resenas` | Corro | Mensajes para pedir resenas reales a usuarios satisfechos (borrador; nunca se compran ni se inventan). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 45 | `com_nps` | Corro | Encuesta NPS de 3 preguntas para medir satisfaccion y detectar a quienes recomendarian la marca. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 46 | `com_asistente_cobertura` | Corro | Compara los temas fuertes de la web con la base de conocimiento del asistente virtual y lista lo que le falta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 47 | `com_macros` | Corro | Respuestas tipo para soporte (precio, cancelacion, datos, errores) con el tono de la marca, para revisar. | sitio + IA gratuita | semanal |  | no (propuesta/estado) | operativo |
| 48 | `datos_kpi` | Llama | Recoge las cifras clave del negocio (altas, suscriptores, paginas, visitas) y su evolucion diaria. | sitio | diario | si | no (propuesta/estado) | operativo |
| 49 | `datos_ejecuciones` | Llama | Lee de GitHub las ultimas 30 ejecuciones de cada flujo y calcula fiabilidad y duracion. | API de GitHub | diario |  | no (propuesta/estado) | operativo |
| 50 | `datos_presupuesto_minutos` | Llama | Suma el tiempo diario de todos los flujos del repositorio y avisa si pasa del tope de 20 minutos al dia. | sitio | diario |  | no (propuesta/estado) | operativo |
| 51 | `datos_workflows_audit` | Llama | Audita los flujos de GitHub Actions: tiempo limite, concurrencia y permisos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 52 | `datos_secretos` | Guardia | Busca claves o datos personales que no deben estar en un repositorio publico. Nunca imprime el valor. | sitio | diario |  | no (propuesta/estado) | operativo |
| 53 | `datos_cambios_dia` | Llama | Compara la web con la de ayer: paginas nuevas, borradas y cambiadas (crecimiento real). | sitio | diario | si | no (propuesta/estado) | operativo |
| 54 | `datos_idiomas` | Llama | Compara los idiomas: paginas que no tienen su version en el otro idioma. | sitio | diario |  | no (propuesta/estado) | operativo |
| 55 | `leg_frases_prohibidas` | Guardia | Busca en toda la web y en las colas de redes promesas o frases que la marca nunca debe decir. | sitio | diario |  | no (propuesta/estado) | operativo |
| 56 | `leg_paginas_legales` | Guardia | Comprueba que existen privacidad, terminos y cookies y que se enlazan desde las paginas. | sitio | diario |  | no (propuesta/estado) | operativo |
| 57 | `leg_avisos_pie` | Guardia | Anade el aviso obligatorio de la marca (no es asesoria, juego responsable, seguridad...) a las paginas que lo necesitan. | sitio | diario |  | si (aditivo) | operativo |
| 58 | `leg_fuentes` | Guardia | Comprueba que las paginas que dan informacion delicada citan fuentes oficiales o de referencia. | sitio | diario |  | no (propuesta/estado) | operativo |
| 59 | `leg_enlaces_legales` | Guardia | Anade enlaces a privacidad y terminos al pie de las paginas que no los tienen (cumplimiento y confianza). | sitio | diario |  | si (aditivo) | operativo |
| 60 | `tribu_ciudades_huecos` | Tribu | Compara las ciudades con pagina propia con la lista de las mayores ciudades y propone las que faltan (SEO local). | sitio | diario | si | no (propuesta/estado) | operativo |
| 61 | `tribu_ciudad_actividad` | Tribu | Matriz ciudad x actividad: propone las 40 paginas de SEO local con mas potencial («quedar para correr en Madrid»). | sitio | diario | si | no (propuesta/estado) | operativo |
| 62 | `tribu_seguridad_categorias` | Tribu | Comprueba que las categorias para adultos llevan aviso de +18 y que nunca entran en el calendario de redes ni en los borradores. | sitio | diario |  | no (propuesta/estado) | operativo |
| 63 | `aprendizaje` | Cenizas | Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking. | sitio | diario |  | no (propuesta/estado) | operativo |
| 64 | `evolucion` | Cenizas | Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada. | sitio | diario |  | no (propuesta/estado) | operativo |
| 65 | `informe_director` | Cenizas | Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno. | sitio | diario |  | no (propuesta/estado) | operativo |

## Motores que ya existian (15)

| # | Motor | Archivo | Estado |
|---|---|---|---|
| 1 | Viralidad | `scripts/c16_viralidad.py` | en seco hasta tener token |
| 2 | Analitica y prevision semanal | `scripts/c16_prediccion.py` | operativo |
| 3 | Diseno: pruebas A/B | `scripts/diseno.py` | operativo |
| 4 | Gestion (operaciones y altas) | `scripts/gestion.py` | operativo |
| 5 | Mantenimiento (web y enlaces) | `scripts/mantenimiento.py` | operativo |
| 6 | Mejora diaria (planes, ciudades, mapa) | `scripts/mejora.py` | operativo |
| 7 | Premium automatico (Stripe a Premium) | `scripts/premium.py` | operativo |
| 8 | Pruebas A/B de registro | `scripts/pruebas.py` | operativo |
| 9 | Psicologia de venta | `scripts/psicologia.py` | operativo |
| 10 | Publicacion diaria para redes | `scripts/redes.py` | operativo |
| 11 | Relaciones (quien quiere quedar contigo) | `scripts/relaciones.py` | operativo |
| 12 | Soporte y solucion de problemas | `scripts/soporte.py` | operativo |
| 13 | Bot de Telegram | `scripts/telegram.py` | operativo |
| 14 | Asistente virtual (conocimiento) | `asistente/motor.py` | operativo |
| 15 | Director: informa a YARVIS | `yarvis/director.py` | operativo |

## Autoaprendizaje

`aprendizaje` puntua cada motor con sus ultimas 30 ejecuciones y `evolucion` propone sustituir el 10% menos util y crear motores para los huecos. Resultados en `estado/aprendizaje.json`, `estado/evolucion.json` y `propuestas/`. Nunca borra nada solo.
