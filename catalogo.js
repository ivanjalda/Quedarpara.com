/* QuedarPara · CATÁLOGO DE PLANES (única fuente: lo usan la web y los motores automáticos).
   Cada sección: id, icono, nombre ES, nombre EN, gratis (true = sin Premium), adultos (true = +18), planes.
   Cada plan: [id, icono, nombre ES, nombre EN]. Para añadir un plan basta con añadir una línea. */
var CATALOGO = [
 {id:"deportes", ic:"🏃", es:"Deportes", en:"Sports", gratis:true, planes:[
  ["correr","🏃","Correr","Running"], ["gimnasio","🏋️","Gimnasio","Gym"], ["bici","🚴","Rutas en bici","Bike rides"],
  ["padel","🎾","Pádel","Padel"], ["tenis","🎾","Tenis","Tennis"], ["futbol","⚽","Partido de fútbol","Football match"],
  ["baloncesto","🏀","Baloncesto","Basketball"], ["voley","🏐","Vóley playa","Beach volleyball"], ["nadar","🏊","Nadar","Swimming"],
  ["yoga","🧘","Yoga al aire libre","Outdoor yoga"], ["pilates","🤸","Pilates","Pilates"], ["escalada","🧗","Escalada","Climbing"],
  ["crossfit","💪","CrossFit","CrossFit"], ["boxeo","🥊","Boxeo","Boxing"], ["artesmarciales","🥋","Artes marciales","Martial arts"],
  ["surf","🏄","Surf","Surfing"], ["esqui","⛷️","Esquí y snow","Skiing and snowboarding"], ["patinaje","⛸️","Patinaje","Skating"],
  ["golf","⛳","Golf","Golf"], ["caminar","🚶","Caminar a buen ritmo","Brisk walking"]]},
 {id:"naturaleza", ic:"🏕️", es:"Naturaleza y aventura", en:"Nature and adventure", gratis:false, planes:[
  ["senderismo","🥾","Senderismo","Hiking"], ["montana","⛰️","Subir montañas","Mountain climbing"], ["acampada","⛺","Acampada","Camping"],
  ["kayak","🛶","Kayak","Kayaking"], ["estrellas","🔭","Ver las estrellas","Stargazing"], ["playa","🏖️","Día de playa","Beach day"],
  ["pesca","🎣","Pesca","Fishing"], ["buceo","🤿","Buceo y snorkel","Diving and snorkelling"], ["parapente","🪂","Parapente","Paragliding"],
  ["rafting","🚣","Rafting","Rafting"], ["barranquismo","🧗","Barranquismo","Canyoning"], ["moto","🏍️","Rutas en moto","Motorbike rides"],
  ["setas","🍄","Coger setas","Mushroom picking"], ["paintball","🔫","Paintball","Paintball"]]},
 {id:"ocio", ic:"🎉", es:"Ocio y fiesta", en:"Going out", gratis:false, planes:[
  ["fiesta","🪩","Salir de fiesta","Partying"], ["copas","🍸","Salir de copas","Drinks"], ["discoteca","🎧","Discoteca","Clubbing"],
  ["terraceo","☀️","Terraceo","Terrace drinks"], ["afterwork","🍻","Afterwork","After-work drinks"], ["karaoke","🎙️","Karaoke","Karaoke"],
  ["conciertos","🎤","Conciertos","Concerts"], ["festivales","🎪","Festivales","Festivals"], ["bailar","💃","Bailar salsa y bachata","Salsa and bachata dancing"],
  ["cine","🎬","Cine","Cinema"], ["teatro","🎭","Teatro","Theatre"], ["monologos","🎙️","Monólogos","Stand-up comedy"],
  ["escaperoom","🔐","Escape room","Escape room"], ["bolera","🎳","Bolera","Bowling"], ["billar","🎱","Billar y dardos","Pool and darts"],
  ["juegosmesa","🎲","Juegos de mesa","Board games"], ["quiz","❓","Noche de trivial","Quiz night"]]},
 {id:"gastro", ic:"🍽️", es:"Comer y beber", en:"Food and drink", gratis:false, planes:[
  ["cenar","🍽️","Cenar","Dinner"], ["comer","🥘","Comer fuera","Lunch out"], ["cafe","☕","Tomar un café","Coffee"],
  ["brunch","🥞","Brunch","Brunch"], ["tapas","🍤","Ruta de tapas","Tapas crawl"], ["vinos","🍷","Cata de vinos","Wine tasting"],
  ["cerveza","🍺","Cerveza artesana","Craft beer"], ["cocinar","👩‍🍳","Cocinar juntos","Cooking together"], ["sushi","🍣","Noche de sushi","Sushi night"],
  ["restaurantes","⭐","Probar restaurantes nuevos","Trying new restaurants"], ["vegano","🥗","Comida vegana","Vegan food"],
  ["barbacoa","🍖","Barbacoa","Barbecue"]]},
 {id:"cultura", ic:"🎨", es:"Cultura y aprender", en:"Culture and learning", gratis:false, planes:[
  ["museos","🏛️","Museos","Museums"], ["exposiciones","🖼️","Exposiciones","Exhibitions"], ["libros","📚","Club de lectura","Book club"],
  ["idiomas","🗣️","Intercambio de idiomas","Language exchange"], ["fotografia","📷","Fotografía","Photography"], ["pintura","🎨","Pintar","Painting"],
  ["musica","🎸","Tocar música","Playing music"], ["networking","🤝","Networking","Networking"], ["emprender","🚀","Emprendedores","Entrepreneurs"],
  ["charlas","🎓","Charlas y cursos","Talks and courses"], ["historia","🏰","Rutas históricas","History walks"]]},
 {id:"viajes", ic:"✈️", es:"Viajes", en:"Travel", gratis:false, planes:[
  ["findesemana","🧳","Escapada de fin de semana","Weekend getaway"], ["rural","🏡","Casa rural","Countryside house"],
  ["compartircoche","🚗","Compartir coche","Car sharing"], ["extranjero","🌍","Viaje al extranjero","Trip abroad"],
  ["mochilero","🎒","Viajar de mochilero","Backpacking"], ["roadtrip","🛣️","Road trip","Road trip"], ["crucero","🚢","Crucero","Cruise"],
  ["nieve","❄️","Viaje a la nieve","Snow trip"]]},
 {id:"gaming", ic:"🎮", es:"Gaming y frikis", en:"Gaming and geeks", gratis:false, planes:[
  ["gaming","🎮","Jugar online","Online gaming"], ["consolas","🕹️","Tarde de consola","Console afternoon"], ["lan","💻","LAN party","LAN party"],
  ["rol","🐉","Rol y D&D","Role-playing and D&D"], ["cartas","🃏","Cartas Magic y Pokémon","Magic and Pokémon cards"],
  ["ajedrez","♟️","Ajedrez","Chess"], ["anime","🍥","Anime y manga","Anime and manga"], ["programar","👨‍💻","Programar juntos","Coding together"]]},
 {id:"locos", ic:"🤪", es:"Planes locos", en:"Crazy plans", gratis:false, planes:[
  ["desconocidos","🎲","Cena con desconocidos","Dinner with strangers"], ["sorpresa","🎁","Viaje sorpresa","Surprise trip"],
  ["amanecer","🌅","Ver amanecer en la playa","Sunrise at the beach"], ["picnic","🌙","Picnic nocturno","Night picnic"],
  ["futbolin","🏆","Torneo de futbolín","Table football tournament"], ["cocina","🔥","Duelo de cocina","Cooking battle"],
  ["series","📺","Maratón de series","TV series marathon"], ["disfraces","🥸","Ruta de bares disfrazados","Bar crawl in costume"],
  ["tesoro","🗺️","Búsqueda del tesoro","Treasure hunt"], ["terror","👻","Noche de terror","Horror night"],
  ["globos","🎈","Guerra de globos de agua","Water balloon fight"], ["cineairelibre","📽️","Cine al aire libre","Open-air cinema"],
  ["banonocturno","🌊","Baño nocturno","Night swim"], ["atracciones","🎢","Parque de atracciones","Theme park"],
  ["karaokecalle","🎶","Karaoke en la calle","Street karaoke"], ["madrugada","🌃","Churros de madrugada","Late-night churros"],
  ["despedida","🎊","Despedida improvisada","Last-minute party"], ["avion","✈️","Coger el primer vuelo barato","Grab the first cheap flight"]]},
 {id:"bienestar", ic:"🌿", es:"Bienestar", en:"Wellbeing", gratis:false, planes:[
  ["meditacion","🧘","Meditación","Meditation"], ["spa","💆","Spa y masajes","Spa and massage"], ["mindfulness","🌿","Paseo consciente","Mindful walk"],
  ["comersano","🥦","Comer sano juntos","Healthy eating together"], ["dejarfumar","🚭","Dejar de fumar juntos","Quitting smoking together"]]},
 {id:"mascotas", ic:"🐶", es:"Mascotas", en:"Pets", gratis:false, planes:[
  ["perros","🐕","Pasear perros","Dog walking"], ["playaperros","🏝️","Playa para perros","Dog beach"],
  ["cuidarmascotas","🐾","Cuidarnos las mascotas","Pet-sitting swaps"], ["gatos","🐈","Amantes de los gatos","Cat lovers"]]},
 {id:"familia", ic:"👨‍👩‍👧", es:"Familia", en:"Family", gratis:false, planes:[
  ["ninos","🧒","Planes con niños","Plans with kids"], ["parque","🛝","Parque infantil","Playground"],
  ["primerizos","🍼","Padres primerizos","New parents"], ["cumples","🎂","Cumpleaños infantiles","Kids' birthdays"]]},
 {id:"internacional", ic:"🌍", es:"Internacional", en:"International", gratis:false, planes:[
  ["amigosmundo","🌍","Amigos de otros países","Friends from other countries"], ["tandem","🗣️","Tándem de idiomas online","Online language tandem"],
  ["viajarjuntos","🧳","Viajar con gente de fuera","Travel with people from abroad"], ["guialocal","🗺️","Enseñar mi ciudad a viajeros","Show my city to travelers"],
  ["erasmus","🎓","Erasmus y estudiantes","Exchange students"], ["expats","🏠","Expats y recién llegados","Expats and newcomers"],
  ["videollamada","📹","Charlar por videollamada","Video chats"], ["nomadas","💻","Nómadas digitales","Digital nomads"],
  ["culturas","🎎","Intercambio cultural","Cultural exchange"], ["cocinamundo","🍲","Cocina del mundo","World cooking"]]},
 {id:"apoyo", ic:"🤝", es:"Grupos de apoyo", en:"Support groups", gratis:true, planes:[
  ["separacion","💔","Separaciones","Breakups"], ["depresion","🌧️","Días grises","Grey days"], ["perdida","🕊️","Pérdida de un ser querido","Losing a loved one"],
  ["soledad","🫂","Soledad","Loneliness"], ["enfermedad","🩺","Enfermedad","Illness"], ["ansiedad","🌀","Ansiedad y estrés","Anxiety and stress"],
  ["padres","👨‍👧","Madres y padres solos","Single parents"], ["nuevociudad","🧭","Nuevo en la ciudad","New in town"],
  ["jubilados","👵","Jubilados activos","Active retirees"], ["cuidadores","🤲","Cuidadores de familiares","Family carers"]]},
 {id:"citas", ic:"🔥", es:"Citas +18", en:"Dating 18+", gratis:false, adultos:true, planes:[
  ["conocer","👋","Conocer gente","Meet people"], ["cita","🌹","Cita","Date"], ["casual","🔥","Sexo casual","Casual sex"],
  ["amistad","🤞","Amistad y lo que surja","Friendship and more"], ["citasgrupo","🥂","Citas en grupo","Group dates"],
  ["speeddating","⏱️","Speed dating","Speed dating"], ["lgtbi","🏳️‍🌈","Quedadas LGTBI+","LGBTQ+ meetups"],
  ["mas40","💫","Mayores de 40","Over 40s"], ["mas50","🌟","Mayores de 50","Over 50s"],
  ["trios","💋","Tríos","Threesomes"], ["swinger","💞","Intercambio de parejas","Swinging"],
  ["sexogrupo","🔥","Sexo en grupo","Group sex"], ["liberal","🥂","Fiestas liberales","Swinger parties"]]}
];
if (typeof module !== "undefined") { module.exports = CATALOGO; }
