/* Tribu - asistente virtual de RealTribu (ES5, autocontenido, sin dependencias) */
(function () {
'use strict';
if (window.TribuAsistente && window.TribuAsistente._ok) { return; }
var MAIL = 'hola@realtribu.com';
var MAILA = '<a href="mailto:' + MAIL + '">' + MAIL + '</a>';
/* ---------- Textos ---------- */
var D = {
es: {
title: 'Tribu', sub: 'Tu guía',
ph: 'Escribe tu pregunta…', send: 'Enviar', close: 'Cerrar', openLbl: 'Abrir el asistente Tribu',
aria: 'Asistente virtual Tribu', greet: '¿Te ayudo a encontrar tu plan? 👋', 
hello: '¡Hola! Soy <b>Tribu</b> 👋 Te acompaño en RealTribu. ¿Qué quieres hacer?',
menu: '¿Te ayudo con algo más? 😊',
c_plan: '🎯 Ayúdame a elegir un plan', c_start: '🚀 ¿Cómo empiezo?', c_price: '💎 Gratis o Premium',
c_safe: '🛡️ Seguridad', c_tg: '🔔 Avisos en Telegram', c_human: '🙋 Hablar con una persona',
c_menu: '↩️ Menú', c_signup: '✨ Crear mi perfil gratis', c_pro: '💎 Ver Premium',
plan_q1: '¡Genial! 🎯 ¿Qué te apetece hacer?',
plan_q2: '¿Con quién irías?',
cats: [
{ id: 'deportes', t: '🏃 Deporte', n: 'Deportes' },
{ id: 'ocio', t: '🎉 Salir / fiesta', n: 'Ocio' },
{ id: 'gastro', t: '🍽️ Comer y beber', n: 'Gastronomía' },
{ id: 'cultura', t: '🎭 Cultura', n: 'Cultura' },
{ id: 'citas', t: '💘 Conocer gente / citas +18', n: 'Citas' },
{ id: 'internacional', t: '🌍 Internacional / idiomas', n: 'Internacional' },
{ id: 'apoyo', t: '🤝 Grupos de apoyo', n: 'Grupos de apoyo' }
],
withs: [
{ id: 'solo', t: '🙂 Solo/a', tip: 'Ir solo/a es ideal para conocer gente.' },
{ id: 'amigo', t: '👫 Con un amigo/a', tip: 'Con un amigo/a empiezas con más confianza.' },
{ id: 'pareja', t: '💑 En pareja', tip: 'Un plan en pareja siempre suma 💕' }
],
plan_res: '{tip} Te sugiero la sección <b>{n}</b> ✨',
plan_free: ' Incluida en el plan gratis. 🎉',
plan_pro: ' Con Premium (5 €/mes) tienes las 14 secciones.',
plan_18: ' Recuerda: esta sección es solo para mayores de 18 años. 🔞',
plan_go: ' Te llevo allí…',
plan_nogo: ' Búscala en el menú de la web.',
start: '¡Fácil! 🚀<br>1️⃣ Crea tu perfil gratis.<br>2️⃣ Elige los planes que te gusten.<br>3️⃣ Escribe por el chat privado a quien quieras conocer.',
price: '<b>Gratis</b> 🆓: perfil, Deportes, Grupos de apoyo, chat privado, avisos en Telegram y 2 planes.<br><br><b>Premium 5 €/mes</b> 💎: las 14 secciones, 154 planes, sección Internacional (51 países), tarjeta destacada, modo incógnito, ver quién quiere quedar contigo y ver álbumes privados con permiso. Sin permanencia.',
safe: '<b>Tu seguridad primero</b> 🛡️<br>• Solo para mayores de 18 años.<br>• Chat privado entre dos personas.<br>• Puedes bloquear y denunciar.<br>• Ubicación aproximada.<br><br>🇺🇸 EE. UU.: emergencias <b>911</b> · ayuda emocional <b>988</b>.<br>🇪🇸 España: emergencias <b>112</b> · ayuda emocional <b>024</b>.',
tg: '🔔 Para recibir avisos en Telegram: entra en <b>Mi cuenta → Conectar Telegram</b> y abre el bot <b>@RealTribuBot</b>.',
human: 'Claro, una persona te ayudará 🙋 Escríbenos a ' + MAILA + '.',
kb: {
cancel: 'Premium es <b>sin permanencia</b>, así que no te ata. 😊 Para cancelar, escríbenos a ' + MAILA + '.',
del: 'No quiero inventarte pasos para borrar tu cuenta 🙏. Escríbenos a ' + MAILA + ' y lo gestionamos contigo.',
privacy: 'Tu privacidad importa 🔒: <b>ubicación aproximada</b>, chat <b>privado entre dos</b> y, con Premium, <b>modo incógnito</b>.',
countries: 'RealTribu está en <b>51 países</b> 🌍 (EE. UU. primero, y España). La sección Internacional es de Premium.',
distance: 'Se usa una ubicación aproximada 📍. De ajustes de distancia concretos no tengo datos seguros; escríbenos a ' + MAILA + ' y te lo confirman.',
photos: 'Con Premium puedes <b>ver álbumes privados con permiso</b> de su dueño 📸. De subir o editar fotos no tengo datos seguros: escríbenos a ' + MAILA + '.',
chat: 'El chat es <b>privado entre dos personas</b> 💬 y está incluido en el plan gratis.',
meet: 'Elige planes que te gusten y escribe por el chat privado. 🎉 El plan gratis incluye 2 planes. ¿Te ayudo a elegir?',
incognito: 'El <b>modo incógnito</b> es parte de Premium (5 €/mes, sin permanencia). 🕶️',
hello: '¡Hola! 👋 ¿Qué te apetece hacer hoy?',
thanks: '¡A ti! 😊 Aquí estaré si necesitas algo más.'
},
crisis: '<b>Si estás en peligro o en crisis, llama ya</b> 💛<br>',
unknown: 'Uy, de eso no estoy segura y prefiero no inventarme nada 🙏. Escríbenos a ' + MAILA + ' y una persona te contesta.',
saved: ' Guardé tu pregunta para que el equipo la vea.'
},
en: {
title: 'Tribu', sub: 'Your guide at RealTribu',
ph: 'Type your question…', send: 'Send', close: 'Close', openLbl: 'Open the Tribu assistant',
aria: 'Tribu virtual assistant', greet: 'Want help finding your plan? 👋', 
hello: 'Hi! I\'m <b>Tribu</b> 👋 I\'ll guide you at RealTribu. What do you want to do?',
menu: 'Anything else I can help with? 😊',
c_plan: '🎯 Help me pick a plan', c_start: '🚀 How do I start?', c_price: '💎 Free or Premium',
c_safe: '🛡️ Safety', c_tg: '🔔 Telegram alerts', c_human: '🙋 Talk to a person',
c_menu: '↩️ Menu', c_signup: '✨ Create my free profile', c_pro: '💎 See Premium',
plan_q1: 'Great! 🎯 What are you in the mood for?',
plan_q2: 'Who would you go with?',
cats: [
{ id: 'deportes', t: '🏃 Sports', n: 'Sports' },
{ id: 'ocio', t: '🎉 Going out / party', n: 'Nightlife' },
{ id: 'gastro', t: '🍽️ Food & drinks', n: 'Food & drinks' },
{ id: 'cultura', t: '🎭 Culture', n: 'Culture' },
{ id: 'citas', t: '💘 Meet people / dating 18+', n: 'Dating' },
{ id: 'internacional', t: '🌍 International / languages', n: 'International' },
{ id: 'apoyo', t: '🤝 Support groups', n: 'Support groups' }
],
withs: [
{ id: 'solo', t: '🙂 Solo', tip: 'Going solo is great for meeting people.' },
{ id: 'amigo', t: '👫 With a friend', tip: 'With a friend you start with more confidence.' },
{ id: 'pareja', t: '💑 As a couple', tip: 'A couple plan always adds up 💕' }
],
plan_res: '{tip} I suggest the <b>{n}</b> section ✨',
plan_free: ' Included in the free plan. 🎉',
plan_pro: ' With Premium (€5/month) you get all 14 sections.',
plan_18: ' Remember: this section is for people over 18 only. 🔞',
plan_go: ' Taking you there…',
plan_nogo: ' Find it in the website menu.',
start: 'Easy! 🚀<br>1️⃣ Create your free profile.<br>2️⃣ Pick the plans you like.<br>3️⃣ Message the people you want to meet in the private chat.',
price: '<b>Free</b> 🆓: profile, Sports, Support groups, private chat, Telegram alerts and 2 plans.<br><br><b>Premium €5/month</b> 💎: all 14 sections, 154 plans, International section (51 countries), highlighted card, incognito mode, see who wants to meet you and view private albums with permission. No lock-in.',
safe: '<b>Your safety comes first</b> 🛡️<br>• 18+ only.<br>• Private chat between two people.<br>• You can block and report.<br>• Approximate location.<br><br>🇺🇸 US: emergencies <b>911</b> · emotional support <b>988</b>.<br>🇪🇸 Spain: emergencies <b>112</b> · emotional support <b>024</b>.',
tg: '🔔 To get Telegram alerts: go to <b>My account → Connect Telegram</b> and open the bot <b>@RealTribuBot</b>.',
human: 'Of course, a person will help you 🙋 Write to us at ' + MAILA + '.',
kb: {
cancel: 'Premium has <b>no lock-in</b>, so you\'re not tied down. 😊 To cancel, write to ' + MAILA + '.',
del: 'I don\'t want to make up steps for deleting your account 🙏. Write to ' + MAILA + ' and we\'ll handle it with you.',
privacy: 'Your privacy matters 🔒: <b>approximate location</b>, <b>private chat between two</b> and, with Premium, <b>incognito mode</b>.',
countries: 'RealTribu is in <b>51 countries</b> 🌍 (US first, and Spain). The International section is Premium.',
distance: 'An approximate location is used 📍. I have no reliable info on specific distance settings; write to ' + MAILA + ' and they\'ll confirm.',
photos: 'With Premium you can <b>view private albums with permission</b> from their owner 📸. I have no reliable info on uploading photos: write to ' + MAILA + '.',
chat: 'Chat is <b>private between two people</b> 💬 and is included in the free plan.',
meet: 'Pick plans you like and message people in the private chat. 🎉 The free plan includes 2 plans. Want help choosing?',
incognito: '<b>Incognito mode</b> is part of Premium (€5/month, no lock-in). 🕶️',
hello: 'Hi! 👋 What would you like to do today?',
thanks: 'You\'re welcome! 😊 I\'ll be here if you need anything else.'
},
crisis: '<b>If you\'re in danger or in crisis, call now</b> 💛<br>',
unknown: 'Oops, I\'m not sure about that and I\'d rather not make anything up 🙏. Write to us at ' + MAILA + ' and a person will answer.',
saved: ' I saved your question for the team.'
}
};
/* Palabras clave (ES + EN, sin tildes). "=" al final = palabra exacta; con espacio = frase. */
var KW = [
['safety', ['seguridad', 'seguro', 'safe', 'safety', 'bloquear', 'block', 'denunc', 'report', 'acoso', 'harass', 'emergenc', '911', '112', '988', '024', 'suicid', 'quiero morir', 'peligro', 'danger']],
['cancel', ['cancel', 'baja', 'permanencia', 'unsubscribe', 'lock']],
['del', ['borrar', 'eliminar', 'delete', 'remove', 'suprimir']],
['incognito', ['incognito', 'anonim', 'invisible', 'hidden', 'oculto']],
['telegram', ['telegram', 'aviso', 'notific', 'alert', 'bot=']],
['privacy', ['privacidad', 'privacy', 'datos', 'data', 'ubicacion', 'location', 'direccion', 'address']],
['countries', ['pais', 'country', 'countries', 'internacional', 'international', 'espana', 'spain', 'usa', 'eeuu', 'estados unidos']],
['distance', ['distancia', 'cerca', 'lejos', 'km', 'millas', 'miles', 'nearby', 'near', 'close', 'distance']],
['photos', ['foto', 'album', 'photo', 'picture', 'imagen', 'image']],
['chat', ['chat', 'mensaje', 'message']],
['price', ['precio', 'price', 'cuanto', 'how much', 'cuesta', 'cost', 'pagar', 'pago', 'pay', 'tarifa', 'fee', 'suscrip', 'subscri', 'premium', 'gratis', 'free', 'euro']],
['meet', ['quedada', 'quedar', 'plan', 'meet', 'date', 'evento', 'event']],
['hello', ['hola=', 'buenas=', 'hello=', 'hi=', 'hey=']],
['thanks', ['gracias', 'thanks', 'thank', 'genial=', 'perfecto=', 'great=']]
];
var HUMAN_KW = ['persona', 'humano', 'human', 'agente', 'agent', 'soporte', 'support', 'contacto', 'contact', 'correo', 'email', 'mail'];
/* ---------- Utilidades ---------- */
function esc(s) {
return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}
function norm(s) {
s = String(s).toLowerCase();
try { s = s.normalize('NFD').replace(/[\u0300-\u036f]/g, ''); } catch (e) {}
return s.replace(/ñ/g, 'n').replace(/[^a-z0-9€\s-]/g, ' ').replace(/\s+/g, ' ').replace(/^ | $/g, '');
}
function hit(text, toks, kw) {
var i;
if (kw.charAt(kw.length - 1) === '=') {
kw = kw.slice(0, -1);
for (i = 0; i < toks.length; i++) { if (toks[i] === kw) { return true; } }
return false;
}
if (kw.indexOf(' ') > -1) { return (' ' + text + ' ').indexOf(' ' + kw) > -1; }
for (i = 0; i < toks.length; i++) { if (toks[i].indexOf(kw) === 0) { return true; } }
return false;
}
function match(q) {
var text = norm(q), toks = text.split(' '), best = null, bestN = 0, i, j, n;
if (!text) { return null; }
for (i = 0; i < KW.length; i++) {
n = 0;
for (j = 0; j < KW[i][1].length; j++) { if (hit(text, toks, KW[i][1][j])) { n++; } }
if (n > bestN) { bestN = n; best = KW[i][0]; }
}
if (!best) {
for (j = 0; j < HUMAN_KW.length; j++) { if (hit(text, toks, HUMAN_KW[j])) { return 'human'; } }
}
return best;
}
function el(tag, cls, html) {
var e = document.createElement(tag);
if (cls) { e.className = cls; }
if (html != null) { e.innerHTML = html; }
return e;
}
function ss(k, v) {
try { if (v === undefined) { return window.sessionStorage.getItem(k); } window.sessionStorage.setItem(k, v); } catch (e) { return null; }
}
/* ---------- Estado ---------- */
var forced = null, isOpen = false, built = false, greeted = false, pendingGo = null, busy = false;
var root, launcher, panel, logEl, chipsEl, input, form, greetEl, titleEl, subEl, closeBtn, sendBtn, lastFocus;
function lang() {
if (forced) { return forced; }
if (window.LANG === 'es' || window.LANG === 'en') { return window.LANG; }
var n = String(navigator.language || navigator.userLanguage || 'es').toLowerCase();
return n.indexOf('es') === 0 ? 'es' : 'en';
}
function T() { return D[lang()]; }
/* ---------- CSS ---------- */
function css() {
var c = '#tb-root,#tb-root *{box-sizing:border-box;font-family:system-ui,"Segoe UI",Arial,sans-serif}#tb-root{position:fixed;right:16px;bottom:16px;z-index:2147483000;color:#f4f4f8;font-size:15px;line-height:1.4}#tb-fab{width:58px;height:58px;border-radius:50%;border:0;cursor:pointer;font-size:28px;color:#fff;background:$G;box-shadow:0 6px 22px rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;padding:0;}#tb-fab:focus-visible,#tb-root button:focus-visible,#tb-root input:focus-visible{outline:2px solid $B;outline-offset:2px}#tb-greet{position:absolute;right:0;bottom:70px;width:max-content;max-width:260px;background:$K;color:#f4f4f8;border:1px solid $L;border-radius:16px 16px 4px 16px;padding:10px 34px 10px 14px;box-shadow:0 6px 24px rgba(0,0,0,.45);display:none}#tb-greet.on{display:block;}#tb-greet button.g{background:none;border:0;color:inherit;font:inherit;cursor:pointer;text-align:left;padding:0}#tb-greet button.x{position:absolute;top:4px;right:6px;background:none;border:0;color:#aaa;font-size:18px;cursor:pointer;line-height:1;padding:4px}#tb-panel{position:absolute;right:0;bottom:70px;width:360px;max-width:calc(100vw - 32px);height:min(560px,calc(100vh - 100px));background:$K;border:1px solid $L;border-radius:18px;display:none;flex-direction:column;overflow:hidden}#tb-panel.on{display:flex;animation:tbin .2s ease}@keyframes tbin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}.tb-h{display:flex;align-items:center;gap:10px;padding:12px 14px;background:$G;color:#fff}.tb-av{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.22);display:flex;align-items:center;justify-content:center;font-size:20px}.tb-ht{flex:1;min-width:0}.tb-ht b{display:block;font-size:16px}.tb-ht span{font-size:12px;opacity:.9}.tb-x{background:rgba(0,0,0,.2);border:0;color:#fff;width:32px;height:32px;border-radius:50%;font-size:18px;cursor:pointer;line-height:1}.tb-log{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:8px;}.tb-m{max-width:86%;padding:9px 12px;border-radius:14px;overflow-wrap:anywhere}.tb-m a{color:$B}.tb-b{align-self:flex-start;background:#1c1c2b;border:1px solid $L;border-bottom-left-radius:4px}.tb-u{align-self:flex-end;background:$G;color:#fff;border-bottom-right-radius:4px}.tb-c{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 10px;max-height:150px;overflow-y:auto}.tb-c button{background:transparent;color:#f4f4f8;border:1px solid $A;border-radius:999px;padding:7px 12px;font-size:13.5px;cursor:pointer}.tb-f{display:flex;gap:8px;padding:10px 12px;border-top:1px solid $L}.tb-f input{flex:1;min-width:0;background:#0c0c14;color:#f4f4f8;border:1px solid $L;border-radius:999px;padding:10px 14px;font-size:16px}.tb-f button{background:$G;color:#fff;border:0;border-radius:999px;padding:0 16px;font-weight:600;cursor:pointer}@media (max-width:480px){#tb-panel{position:fixed;left:8px;right:8px;top:8px;bottom:8px;width:auto;max-width:none;height:auto;border-radius:16px}#tb-greet{max-width:220px}}';
c = c.split('$G').join('linear-gradient(135deg,var(--a1,#ff3d7f),var(--a2,#ff9a3d))').split('$L').join('var(--line,#2a2a3a)').split('$A').join('var(--a1,#ff3d7f)').split('$B').join('var(--a2,#ff9a3d)').split('$K').join('var(--bg2,#12121c)');
var s = document.createElement('style');
s.setAttribute('data-tribu', '1');
s.appendChild(document.createTextNode(c));
document.head.appendChild(s);
}
/* ---------- Construcción ---------- */
function build() {
if (built) { return; }
built = true;
css();
root = el('div'); root.id = 'tb-root';
launcher = el('button', '', '💬'); launcher.id = 'tb-fab'; launcher.type = 'button';
launcher.onclick = function () { if (isOpen) { cerrar(); } else { abrir(); } };
greetEl = el('div'); greetEl.id = 'tb-greet';
var g = el('button', 'g'); g.type = 'button';
g.onclick = function () { abrir(); };
var gx = el('button', 'x', '×'); gx.type = 'button';
gx.onclick = function (e) { e.stopPropagation(); greetEl.className = ''; };
greetEl.appendChild(g); greetEl.appendChild(gx);
panel = el('div'); panel.id = 'tb-panel';
panel.setAttribute('role', 'dialog');
var h = el('div', 'tb-h');
h.appendChild(el('div', 'tb-av', '🤗'));
var ht = el('div', 'tb-ht');
titleEl = el('b'); subEl = el('span');
ht.appendChild(titleEl); ht.appendChild(subEl);
closeBtn = el('button', 'tb-x', '×'); closeBtn.type = 'button';
closeBtn.onclick = function () { cerrar(); };
h.appendChild(ht); h.appendChild(closeBtn);
logEl = el('div', 'tb-log'); logEl.setAttribute('role', 'log'); logEl.setAttribute('aria-live', 'polite');
chipsEl = el('div', 'tb-c');
form = el('form', 'tb-f');
input = el('input'); input.type = 'text'; input.maxLength = 300; input.autocomplete = 'off';
sendBtn = el('button', '', ''); sendBtn.type = 'submit';
form.appendChild(input); form.appendChild(sendBtn);
form.onsubmit = function (e) { e.preventDefault(); var v = input.value.replace(/^\s+|\s+$/g, ''); if (v) { input.value = ''; onText(v); } };
panel.appendChild(h); panel.appendChild(logEl); panel.appendChild(chipsEl); panel.appendChild(form);
root.appendChild(greetEl); root.appendChild(panel); root.appendChild(launcher);
document.body.appendChild(root);
labels();
restart();
}
function labels() {
var t = T();
panel.setAttribute('aria-label', t.aria);
titleEl.textContent = t.title; subEl.textContent = t.sub;
closeBtn.setAttribute('aria-label', t.close);
launcher.setAttribute('aria-label', t.openLbl);
input.placeholder = t.ph; input.setAttribute('aria-label', t.ph);
sendBtn.textContent = t.send;
greetEl.firstChild.textContent = t.greet;
greetEl.lastChild.setAttribute('aria-label', t.close);
}
/* ---------- Mensajes ---------- */
function say(html) { var m = el('div', 'tb-m tb-b', html); logEl.appendChild(m); logEl.scrollTop = logEl.scrollHeight; return m; }
function user(text) { var m = el('div', 'tb-m tb-u', esc(text)); logEl.appendChild(m); logEl.scrollTop = logEl.scrollHeight; }
function chips(list) {
chipsEl.innerHTML = '';
for (var i = 0; i < list.length; i++) {
(function (c) {
var b = el('button', '', esc(c.t)); b.type = 'button';
b.onclick = function () { cancelGo(); user(c.t.replace(/^[^\wÀ-ÿ¿¡]+\s*/, '') || c.t); c.f(); };
chipsEl.appendChild(b);
})(list[i]);
}
}
function cancelGo() { if (pendingGo) { clearTimeout(pendingGo); pendingGo = null; } }
function mainChips(skip) {
var t = T(), all = [
{ k: 'plan', t: t.c_plan, f: flowPlan }, { k: 'start', t: t.c_start, f: flowStart },
{ k: 'price', t: t.c_price, f: flowPrice }, { k: 'safe', t: t.c_safe, f: flowSafe },
{ k: 'tg', t: t.c_tg, f: flowTg }, { k: 'human', t: t.c_human, f: flowHuman }
], out = [], i;
for (i = 0; i < all.length; i++) { if (all[i].k !== skip) { out.push(all[i]); } }
return out;
}
function menu(skip) { chips(mainChips(skip)); }
function restart() {
cancelGo(); logEl.innerHTML = '';
say(T().hello); menu();
}
function afterAnswer(skip, extra) {
var l = (extra || []).concat(mainChips(skip));
chips(l);
}
function doCall(name, arg) {
cerrar();
try { if (typeof window[name] === 'function') { window[name](arg); } } catch (e) {}
}
/* ---------- Flujos ---------- */
function flowPlan() {
var t = T(), l = [], i;
say(t.plan_q1);
for (i = 0; i < t.cats.length; i++) {
(function (c) { l.push({ t: c.t, f: function () { planWith(c); } }); })(t.cats[i]);
}
l.push({ t: t.c_menu, f: function () { say(t.menu); menu(); } });
chips(l);
}
function planWith(cat) {
var t = T(), l = [], i;
say(t.plan_q2);
for (i = 0; i < t.withs.length; i++) {
(function (w) { l.push({ t: w.t, f: function () { planEnd(cat, w); } }); })(t.withs[i]);
}
chips(l);
}
function planEnd(cat, w) {
var t = T(), hasGo = typeof window.irA === 'function';
var msg = t.plan_res.replace('{tip}', w.tip).replace('{n}', cat.n);
if (cat.id === 'deportes' || cat.id === 'apoyo') { msg += t.plan_free; } else { msg += t.plan_pro; }
if (cat.id === 'citas') { msg += t.plan_18; }
msg += hasGo ? t.plan_go : t.plan_nogo;
say(msg);
if (hasGo) {
chips([]);
pendingGo = setTimeout(function () {
pendingGo = null; cerrar();
try { window.irA(cat.id); } catch (e) {}
restart();
}, 2200);
} else { menu(); }
}
function flowStart() {
var t = T();
say(t.start);
afterAnswer('start', [{ t: t.c_signup, f: function () {
cerrar();
try { if (window.modoRegistro) { window.modoRegistro(true); } } catch (e) {}
try { if (window.abrir) { window.abrir('mAuth'); } } catch (e2) {}
} }]);
}
function flowPrice() {
var t = T();
say(t.price);
afterAnswer('price', [{ t: t.c_pro, f: function () { doCall('abrir', 'mPro'); } }]);
}
function flowSafe() { say(T().safe); afterAnswer('safe'); }
function flowTg() { say(T().tg); afterAnswer('tg'); }
function flowHuman() { say(T().human); afterAnswer('human'); }
/* ---------- Texto libre ---------- */
function onText(q) {
cancelGo(); user(q);
if (busy) { return; }
var k = match(q), t = T(), extra = [];
if (k === 'human') { flowHuman(); return; }
if (k === 'telegram') { flowTg(); return; }
if (k === 'price') { flowPrice(); return; }
if (k === 'safety') { say((/suicid|morir|peligro|danger|emergenc|acoso|harass/.test(norm(q)) ? t.crisis : '') + t.safe); afterAnswer('safe'); return; }
if (k) {
say(t.kb[k]);
if (k === 'meet') { extra = [{ t: t.c_plan, f: flowPlan }]; }
if (k === 'incognito') { extra = [{ t: t.c_pro, f: function () { doCall('abrir', 'mPro'); } }]; }
afterAnswer(k === 'meet' ? 'plan' : null, extra);
return;
}
var fq = faqSitio(q);
if (fq) { say(fq); afterAnswer(null); return; }
unknown(q);
}
/* Respuestas de la propia web (incluidas las que el dueño enseña desde Telegram con /r) */
function faqSitio(q) {
var F = window.FAQ, n = norm(q), mejor = null, pts = 0, i, j, p, k;
if (!F || !F.length) { return null; }
for (i = 0; i < F.length; i++) { p = 0; k = F[i].k || [];
for (j = 0; j < k.length; j++) { if (n.indexOf(norm(String(k[j]))) >= 0) { p++; } }
if (p > pts) { pts = p; mejor = F[i]; } }
return mejor ? (mejor[lang() === 'en' ? 'en' : 'es'] || mejor.es) : null;
}
function unknown(q) {
var t = T(), L = lang();
function honest() {
var saved = saveQ(q, L), msg = t.unknown;
if (saved) { msg += t.saved; }
say(msg); menu();
}
if (!window.TRIBU_IA_URL) { honest(); return; }
busy = true;
var th = say('…'), done = false, x;
function end(ans) {
if (done) { return; }
done = true; busy = false;
if (th.parentNode) { th.parentNode.removeChild(th); }
if (ans) { say(esc(ans)); menu(); } else { honest(); }
}
try {
x = new XMLHttpRequest();
x.open('POST', window.TRIBU_IA_URL, true);
x.timeout = 8000;
x.setRequestHeader('Content-Type', 'application/json');
x.onload = function () {
var a = null;
try { if (x.status >= 200 && x.status < 300) { a = JSON.parse(x.responseText).respuesta; } } catch (e) { a = null; }
end(typeof a === 'string' && a.replace(/\s/g, '') ? a.slice(0, 1200) : null);
};
x.onerror = x.ontimeout = x.onabort = function () { end(null); };
x.send(JSON.stringify({ pregunta: String(q).slice(0, 300), idioma: L }));
setTimeout(function () { end(null); }, 8500);
} catch (e) { end(null); }
}
function saveQ(q, L) {
try {
if (window.firebase && window.firebase.firestore) {
var p = window.firebase.firestore().collection('preguntas').add({ texto: String(q).slice(0, 300), fecha: Date.now(), idioma: L });
if (p && p.catch) { p.catch(function () {}); }
return true;
}
} catch (e) {}
return false;
}
/* ---------- Abrir / cerrar ---------- */
function abrir() {
build();
cancelGo();
greetEl.className = '';
lastFocus = document.activeElement;
panel.className = 'on'; isOpen = true;
launcher.setAttribute('aria-expanded', 'true');
try { input.focus(); } catch (e) {}
}
function cerrar() {
if (!built || !isOpen) { return; }
panel.className = ''; isOpen = false;
launcher.setAttribute('aria-expanded', 'false');
try { (lastFocus && lastFocus.focus && lastFocus !== document.body ? lastFocus : launcher).focus(); } catch (e) {}
}
function idioma(l) {
l = String(l || '').toLowerCase().slice(0, 2);
if (l !== 'es' && l !== 'en') { return; }
forced = l;
if (built) { labels(); restart(); }
}
/* ---------- Saludo proactivo ---------- */
function greet() {
if (greeted || isOpen || ss('tribuSaludo')) { return; }
greeted = true; ss('tribuSaludo', '1');
build();
greetEl.className = 'on';
}
function onScroll() {
var d = document.documentElement, h = Math.max(d.scrollHeight, document.body.scrollHeight), vh = window.innerHeight || d.clientHeight;
if (h > vh && ((window.pageYOffset || d.scrollTop) + vh) / h >= 0.5) { greet(); }
}
function init() {
build();
if (ss('tribuSaludo')) { return; }
setTimeout(greet, 25000);
window.addEventListener('scroll', onScroll, false);
}
document.addEventListener('keydown', function (e) {
if (isOpen && (e.key === 'Escape')) { cerrar(); }
}, false);
window.TribuAsistente = { abrir: abrir, cerrar: cerrar, idioma: idioma, _ok: true };
if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', init, false); } else { init(); }
})();
