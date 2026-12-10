# Segmentos de Brevo

> Motor `mail_segmentos` · RealTribu · 2026-12-10
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Atributos a guardar en el alta (solo con consentimiento): LANG (texto), INTEREST (texto), SOURCE (texto: canal UTM), PLAN (texto), SIGNUP_DATE (fecha)

| Segmento | Filtro |
|---|---|
| Idioma ES | LANG = es |
| Idioma EN | LANG = en |
| Nuevos 7 dias | SIGNUP_DATE >= hoy-7 |
| Inactivos 30 dias | ultima apertura o clic hace mas de 30 dias |
| Plan de pago | PLAN = pro/premium |
| Gratis con alta actividad | PLAN = free Y 3+ clics en 14 dias |
| Interes: planes | INTEREST contiene planes |
| Interes: ciudades | INTEREST contiene ciudades |
| Interes: guias | INTEREST contiene guias |

Nota: es un borrador para crear en Brevo; no se importa ni se envia nada desde este motor.

— Ascua, Email y retencion de RealTribu
