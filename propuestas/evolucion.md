# Evolucion: sustituciones y motores nuevos

> Motor `evolucion` · RealTribu · 2026-12-09
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Confianza de los datos: **baja** (aun hay pocas ejecuciones: no tomar decisiones definitivas)

## Candidatos a sustituir (10%% con menos utilidad)

- **com_asistente_cobertura** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `com_respuestas_resenas` — Redacta respuestas a resenas recibidas para aprobar.
- **cro_precios_coherencia** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `cro_prueba_ab_real` — Reparte variantes de titular y mide cual consigue mas altas con la analitica propia.
- **datos_idiomas** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `datos_embudo_real` — Calcula el embudo visita-alta-premium cuando la analitica propia tenga datos.
- **datos_kpi** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `datos_competencia_precios` — Compara la estructura de planes con los competidores publicos.
- **datos_presupuesto_minutos** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `seo_titulos_arreglo` — Reescribe y aplica titulos demasiado largos o cortos pasando la puerta de calidad.
- **datos_secretos** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `cumplimiento_cambios_normativa` — Vigila cambios en las normas oficiales que afectan al negocio.
- **leg_frases_prohibidas** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `seo_migas_schema` — Anade datos estructurados de migas de pan (BreadcrumbList) a las secciones con carpetas.

## Motores nuevos para huecos

- el rol «contenido» tiene solo 1 motores → `idiomas_nuevos` (contenido): Propone el siguiente idioma a anadir segun demanda de busquedas.
- idea con impacto en ventas aun sin cubrir → `seo_paginas_pais_ciudad` (seo): Crea paginas de aterrizaje nuevas para huecos de busqueda con datos propios de la web.
- idea con impacto en ventas aun sin cubrir → `cro_popup_salida` (conversion): Propone un aviso de salida que ofrece el iman de captacion mas relevante a cada pagina.
- idea con impacto en ventas aun sin cubrir → `soc_mejor_hora` (social): Aprende el mejor dia y hora de publicacion con los datos de viralidad y ajusta el calendario.
- idea con impacto en ventas aun sin cubrir → `soc_reciclaje_contenido` (social): Reutiliza las piezas que mejor funcionaron cada 60 dias con un gancho nuevo.

— Cenizas, Aprendizaje y evolucion de RealTribu
