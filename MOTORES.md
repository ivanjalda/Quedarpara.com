# Motores de RealTribu — equipo Fogata

Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.

**Resumen:** 150 motores reales = 15 que ya existian + 135 nuevos (de ellos 98 impulsan ventas o captacion de clientes, 73%).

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

## Motores nuevos (135)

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
| 63 | `seo_contenido_fino` | Mapa | Lista las paginas indexables con poco texto (menos de 200 palabras) por carpeta para ampliarlas, fusionarlas o dejarlas fuera de buscadores. | sitio | diario |  | no (propuesta/estado) | operativo |
| 64 | `seo_titulos_arreglo` | Mapa | Acorta los titulos de mas de 65 caracteres que repiten la misma idea («A | B · Marca» pasa a «A · Marca»); el resto lo deja propuesto. | sitio | diario | si | si (aditivo) | operativo |
| 65 | `seo_migas_schema` | Mapa | Anade datos estructurados BreadcrumbList a las paginas que cuelgan de carpetas con indice, con los nombres reales de cada nivel. | sitio | diario | si | si (aditivo) | operativo |
| 66 | `seo_descripciones_ajuste` | Mapa | Recorta por frase completa las meta descripciones de mas de 165 caracteres para que el resultado de busqueda no salga cortado. | sitio | diario |  | si (aditivo) | operativo |
| 67 | `seo_paginas_pais_ciudad` | Mapa | Cruza las busquedas semilla con cada mercado (pais) y propone una pagina propia solo donde la web no responde ya a esa busqueda local. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 68 | `seo_hreflang_pares` | Mapa | Comprueba que cada pagina con hreflang se cita a si misma, que su pareja existe, que la pareja le responde y que hay x-default. | sitio | diario | si | no (propuesta/estado) | operativo |
| 69 | `seo_sitemap_calidad` | Mapa | Revisa los sitemap.xml: URLs que no existen, con noindex o alias, duplicadas, fechas viejas y si robots.txt los declara. | sitio | diario |  | no (propuesta/estado) | operativo |
| 70 | `seo_profundidad_clics` | Mapa | Calcula a cuantos clics de la portada esta cada pagina; las que estan a mas de 3 clics o fuera del recorrido pierden visitas y ventas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 71 | `seo_meta_duplicadas` | Mapa | Detecta titulos y meta descripciones exactamente iguales en paginas distintas del mismo idioma (el buscador no sabe cual mostrar). | sitio | diario |  | no (propuesta/estado) | operativo |
| 72 | `seo_intencion_busqueda` | Mapa | Clasifica cada pagina por intencion (comprar, comparar, aprender, local) y señala la intencion que mas dinero mueve y menos paginas tiene. | sitio | diario | si | no (propuesta/estado) | operativo |
| 73 | `seo_keywords_compradoras` | Mapa | Combina las busquedas semilla con palabras de compra (precio, mejor, alternativa, gratis, app) y lista las que ninguna pagina responde, ordenadas por valor. | sitio | diario | si | no (propuesta/estado) | operativo |
| 74 | `seo_comparativas` | Mapa | Prepara briefs de paginas «alternativa a X» y «X vs nosotros» con criterios verificables y sin afirmar nada que no se pueda comprobar. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 75 | `contenido_actualizacion` | Plan | Ordena las paginas escritas a mano por antiguedad real (git) y valor, y deja un brief de actualizacion de las mas viejas con datos de este mes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 76 | `idiomas_nuevos` | Plan | Propone el siguiente idioma a anadir segun el tamano del mercado, la paridad ya lograda entre los dos idiomas actuales y el coste de traducir. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 77 | `calidad_json_ld_validez` | Leña | Lee todos los bloques JSON-LD: marca los que no son JSON valido, los que no declaran @type y los que repiten el mismo tipo en la misma pagina. | sitio | diario |  | no (propuesta/estado) | operativo |
| 78 | `calidad_contraste` | Leña | Calcula el contraste (WCAG) entre las variables de color de texto y fondo de la web y avisa de las parejas por debajo de 4,5:1. | sitio | diario |  | no (propuesta/estado) | operativo |
| 79 | `calidad_a11y_basica` | Leña | Comprueba accesibilidad basica: idioma de la pagina, botones y enlaces sin nombre, campos sin etiqueta, orden de encabezados y enlace de salto. | sitio | diario |  | no (propuesta/estado) | operativo |
| 80 | `calidad_enlaces_externos` | Leña | Audita enlaces a otros sitios: http sin cifrar, target=_blank sin rel=noopener, dominios que mas se enlazan y enlaces con parametros de seguimiento ajenos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 81 | `cro_prueba_ab_real` | Brasa | Prepara pruebas A/B reales de titular y boton en las paginas mas vistas, con regla de reparto, eventos de la analitica propia y criterio de decision. | sitio | diario | si | no (propuesta/estado) | operativo |
| 82 | `cro_popup_salida` | Brasa | Deja listo (sin aplicar) un aviso de salida accesible que ofrece el iman de captacion de cada seccion, una vez por visitante y semana. | sitio | diario | si | no (propuesta/estado) | operativo |
| 83 | `cro_cta_arriba` | Brasa | Mide en que punto de cada pagina aparece la primera llamada a la accion; las que la dejan por debajo del 35 % del contenido pierden clics. | sitio | diario | si | no (propuesta/estado) | operativo |
| 84 | `cro_friccion_checkout` | Brasa | Revisa el camino hacia el pago: clics desde la portada, precio visible, cancelacion explicita, pago seguro y contacto. Solo lectura; no toca pagos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 85 | `cro_garantias_confianza` | Brasa | Inventaria que frases de confianza ya dice la web (cancelacion, pago seguro, privacidad, contacto) y en que paginas con llamada a la accion faltan. | sitio | diario | si | no (propuesta/estado) | operativo |
| 86 | `cro_landings_canal` | Brasa | Para cada red social elige la pagina de destino que mas habla de esa red (titulo, encabezados, texto) y propone el titular exacto que ve quien llega desde ahi. | sitio | diario | si | no (propuesta/estado) | operativo |
| 87 | `cro_upsell_momentos` | Brasa | Mapa de momentos en los que ofrecer el plan de pago dentro de la propia web (sin presionar) y cuantas paginas de cada momento ya lo ofrecen. | sitio | diario | si | no (propuesta/estado) | operativo |
| 88 | `cro_boton_microcopy` | Brasa | Lee el texto de todos los botones: marca los genericos («Enviar», «Click aqui»), los muy largos y los que no dicen que se obtiene, con alternativas de la propia marca. | sitio | diario | si | no (propuesta/estado) | operativo |
| 89 | `cro_formularios_friccion` | Brasa | Cuenta formularios y campos: pide telefono sin necesitarlo, muchos campos, sin autocompletado o sin texto de privacidad cerca. | sitio | diario | si | no (propuesta/estado) | operativo |
| 90 | `soc_mejor_hora` | Humo | Elige dia y hora de publicacion por red: con datos medidos si los hay y, si no, con horas de partida por audiencia y huso horario, probando una distinta cada semana. | sitio | diario | si | no (propuesta/estado) | operativo |
| 91 | `soc_reciclaje_contenido` | Humo | Guarda cada pieza social detectada y propone volver a publicar las de mas de 60 dias con un gancho nuevo; dice cuando sera elegible la primera. | sitio | diario | si | no (propuesta/estado) | operativo |
| 92 | `soc_videos_cortos_guion_largo` | Humo | Convierte las guias con mas contenido en guiones de video de 3 a 5 minutos con capitulos, descripcion y enlace a la guia. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 93 | `soc_series_contenido` | Humo | Define series recurrentes (un dia fijo, un formato fijo) a partir de las secciones reales de la web para que la audiencia sepa cuando volver. | sitio | diario | si | no (propuesta/estado) | operativo |
| 94 | `soc_ugc_ideas` | Humo | Ideas de contenido de usuarios (retos, historias) con texto de permiso, reglas de moderacion y etiqueta propia, sin pedir nada a cambio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 95 | `soc_bio_enlaces` | Humo | Prepara los 4-5 enlaces de la biografia de cada red (con UTM propio) y comprueba que cada destino existe y se puede indexar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 96 | `soc_pinterest_tableros` | Humo | Disena los tableros de Pinterest a partir de las secciones reales (nombre con palabra clave, descripcion) y comprueba que las paginas tienen datos para pines enriquecidos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 97 | `soc_youtube_seo` | Humo | Plantillas de titulo, descripcion con capitulos, listas de reproduccion y pantalla final para YouTube, con las palabras clave reales del negocio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 98 | `mail_segmentos` | Ascua | Define los segmentos de Brevo (idioma, interes, actividad, plan) y los atributos que hay que guardar al alta, como borrador importable. | sitio | diario | si | no (propuesta/estado) | operativo |
| 99 | `mail_pruebas_asunto` | Ascua | Para los correos clave (bienvenida, reactivacion, boletin) propone 4 asuntos por idioma con su preheader y descarta los que parecen spam o pasan de 45 caracteres. | sitio | diario | si | no (propuesta/estado) | operativo |
| 100 | `mail_onboarding_7dias` | Ascua | Secuencia de bienvenida de 5 correos en 7 dias (valor primero, una sola accion por correo) con pie legal, en cada idioma. Borrador; no se envia. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 101 | `mail_estacional_campanas` | Ascua | Redacta el correo de cada fecha clave de los proximos 120 dias (de la agenda estacional del negocio) con asunto, preheader, cuerpo corto y enlace. | sitio | diario | si | no (propuesta/estado) | operativo |
| 102 | `mail_borradores_calidad` | Ascua | Revisa todos los borradores de correo de las propuestas: palabras de spam, mayusculas, signos de exclamacion, promesas prohibidas, pie legal y baja. | sitio | diario | si | no (propuesta/estado) | operativo |
| 103 | `captacion_directorios` | Chispa | Seguimiento de directorios gratuitos donde dar de alta la marca (estado persistente) con el texto de la ficha ya preparado en ambos idiomas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 104 | `captacion_colaboradores` | Chispa | Define tipos de colaboradores reales del sector, como encontrarlos con busquedas publicas y un mensaje corto de colaboracion con beneficio para ambos. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 105 | `captacion_podcasts` | Chispa | Preparacion para aparecer como invitado en podcasts del sector: temas con datos propios, 3 angulos de propuesta y ficha de presentacion. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 106 | `captacion_embed_insignias` | Chispa | Prepara una insignia o bloque para que otros sitios enlacen a la marca (con texto honesto) y comprueba que el logo y el destino existen. | sitio | diario | si | no (propuesta/estado) | operativo |
| 107 | `com_respuestas_resenas` | Corro | Plantillas de respuesta a resenas de 1 a 5 estrellas y a casos delicados de la marca, en el tono del negocio y sin discutir nunca en publico. | sitio | diario | si | no (propuesta/estado) | operativo |
| 108 | `datos_embudo_real` | Llama | Calcula el embudo visita, clic al plan de pago, registro y pago con la analitica propia cuando hay datos; si esta en seco, dice exactamente que falta activar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 109 | `datos_competencia_precios` | Llama | Lee las paginas publicas de precios de los competidores (si su robots.txt lo permite), anota los precios que muestran y los compara con los propios. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 110 | `datos_vivo_status` | Llama | Visita las paginas clave publicadas (portadas, pago y las mas enlazadas) y anota codigo, tiempo y tamano; avisa de las que fallan o tardan mas de 3 segundos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 111 | `datos_dns_correo` | Guardia | Comprueba en DNS publico que el dominio tiene SPF, DMARC, MX y la firma de Brevo (DKIM), para que los correos de la marca lleguen a la bandeja. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 112 | `datos_dependencias_externas` | Guardia | Inventario de los servidores de terceros que cargan las paginas (fuentes, scripts, iframes, imagenes) y que implica cada uno para la privacidad y la velocidad. | sitio | diario |  | no (propuesta/estado) | operativo |
| 113 | `datos_tendencia_kpi` | Llama | Compara los indicadores propios de hoy con los de hace 7 y 30 dias y marca lo que sube, lo que baja y lo que lleva dias sin moverse. | sitio | diario | si | no (propuesta/estado) | operativo |
| 114 | `datos_alertas_caida` | Llama | Detecta caidas bruscas en paginas publicadas, tamaño del mapa del sitio y motores que fallan varios dias seguidos, y las pone arriba del informe. | sitio | diario |  | no (propuesta/estado) | operativo |
| 115 | `calidad_velocidad_real` | Leña | Mide con PageSpeed Insights (API gratuita de Google) la velocidad en movil de las paginas clave y guarda nota, LCP y CLS, rotando 3 paginas por vuelta. | sitio | semanal |  | no (propuesta/estado) | operativo |
| 116 | `cumplimiento_cambios_normativa` | Guardia | Vigila las paginas oficiales de las normas que afectan al negocio y avisa cuando su texto cambia, para revisar los avisos legales de la web. | sitio | semanal |  | no (propuesta/estado) | operativo |
| 117 | `leg_cookies_consentimiento` | Guardia | Comprueba que la medicion y los scripts de terceros solo arrancan tras aceptar cookies, y que el aviso ofrece Aceptar y Rechazar con el mismo peso. | sitio | diario |  | no (propuesta/estado) | operativo |
| 118 | `tribu_hubs_adultas_propuesta` | Guardia | Regla del dueno: localiza los enlaces y textos que promocionan categorias para adultos en portadas y centros (ciudades, indice de planes) y deja un parche listo, sin aplicarlo. | sitio | diario |  | no (propuesta/estado) | operativo |
| 119 | `tribu_guardia_adultas_total` | Guardia | Escanea propuestas, estado, datos y bloques automaticos: ninguna pieza de redes, correo, captacion o enlace interno automatico puede nombrar o enlazar categorias para adultos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 120 | `tribu_titulos_ciudad_sin_citas` | Mapa | Reescribe (como propuesta) los titulos y descripciones de las paginas de ciudad que usan «citas» o similares, para que el escaparate hable de amigos, deporte y planes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 121 | `tribu_cross_sell_ciudad_plan` | Tribu | Anade enlaces cruzados dentro de RealTribu: en cada plan «este plan en tu ciudad» y en cada ciudad «planes populares aqui», siempre con planes que no son para adultos. | sitio | diario | si | si (aditivo) | operativo |
| 122 | `tribu_plan_semilla` | Tribu | Plan de arranque por ciudad: 3 quedadas semilla a la semana (deporte y cafe, siempre en sitio publico y de acceso gratuito) para que el primer usuario encuentre ya gente. | sitio | diario | si | no (propuesta/estado) | operativo |
| 123 | `tribu_embajadores_ciudad` | Chispa | Programa de embajadores por ciudad: perfil, tareas mensuales, formacion en seguridad y mensajes de invitacion; sin pagos (los beneficios los decide el dueno). | sitio | diario | si | no (propuesta/estado) | operativo |
| 124 | `tribu_nichos_alianzas` | Chispa | Segmentos de publico (recien llegados, ir solo, +30, Erasmus, expatriados, idiomas) con su pagina real de destino comprobada, socios posibles y mensaje de acercamiento. | sitio | diario | si | no (propuesta/estado) | operativo |
| 125 | `tribu_actividades_estacion` | Tribu | Que planes empujar cada mes segun la estacion en el hemisferio norte y sur, con las paginas reales de cada plan y las ciudades donde encajan mejor. | sitio | diario | si | no (propuesta/estado) | operativo |
| 126 | `tribu_reglas_comunidad_cobertura` | Guardia | Comprueba que las reglas de seguridad (sitio publico, avisar a alguien, denunciar, solo +18) estan escritas en la guia, los terminos y las secciones; lista donde faltan. | sitio | diario |  | no (propuesta/estado) | operativo |
| 127 | `tribu_confianza_seguridad_pagina` | Brasa | La seguridad es la duda n.1 antes de quedar con desconocidos: cuenta que planes y ciudades enlazan la guia de seguridad y propone el bloque exacto para los que no. | sitio | diario | si | no (propuesta/estado) | operativo |
| 128 | `tribu_ciudades_duplicado` | Mapa | Mide cuanto se parecen entre si las paginas de ciudad una vez cambiado el nombre: si son casi iguales, Google las trata como duplicadas; propone que dato local anadir a cada una. | sitio | diario | si | no (propuesta/estado) | operativo |
| 129 | `tribu_premium_claridad` | Brasa | Para cada seccion de planes dice si es gratis o Premium y comprueba que cada pagina de plan Premium lo explica y ofrece una alternativa gratuita; propone el texto exacto. | sitio | diario | si | no (propuesta/estado) | operativo |
| 130 | `tribu_telegram_ciudades` | Corro | Plan de grupos de Telegram por ciudad con el bot oficial: nombre, mensaje fijado con las normas de seguridad, bienvenida y moderacion; solo ciudades con quedadas semilla. | sitio | diario | si | no (propuesta/estado) | operativo |
| 131 | `tribu_rompehielos` | Corro | Primeros mensajes y preguntas para romper el hielo por seccion de planes (ES/EN), educados y seguros; sin secciones para adultos. Mejora la asistencia a la primera quedada. | sitio | diario | si | no (propuesta/estado) | operativo |
| 132 | `tribu_invitar_amigos` | Chispa | Mecanismo de invitar amigos sin dinero de por medio: textos de compartir ES/EN con UTM, enlaces de WhatsApp/Telegram y recompensa de visibilidad (insignia), no de efectivo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 133 | `aprendizaje` | Cenizas | Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking. | sitio | diario |  | no (propuesta/estado) | operativo |
| 134 | `evolucion` | Cenizas | Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada. | sitio | diario |  | no (propuesta/estado) | operativo |
| 135 | `informe_director` | Cenizas | Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno. | sitio | diario |  | no (propuesta/estado) | operativo |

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
