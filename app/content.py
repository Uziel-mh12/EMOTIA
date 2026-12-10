"""Contenido educativo de EMOTIA.

Todo el texto vive aquí para que la interfaz, las pruebas y el asistente
local compartan una única fuente de verdad. Nada de este contenido
diagnostica ni sustituye atención profesional.
"""

REGIONS = [
    {
        "id": "autoconocimiento",
        "name": "Valle del Autoconocimiento",
        "eyebrow": "Nombrar para orientarte",
        "description": "Un valle de espejos tranquilos para reconocer señales, emociones, pensamientos y necesidades sin juzgarte.",
        "guide": "Luma",
        "character": "Luma, cartógrafa de señales",
        "story": "Luma encontró un faro apagado y necesita nombrar sus señales para volver a encenderlo.",
        "color": "#71E5D0",
        "focus": "Conciencia emocional",
        "mission": "El mapa de las señales",
        "mission_id": "m1",
        "game_id": "identificacion",
        "reward": "Medalla Primer Faro",
        "collectible_id": "m1",
        "activity": "Escaneo amable de señales corporales",
        "challenge": "Distingue un hecho de una historia que tu mente contó.",
        "xp_required": 0,
        "icon": "◉",
        "map": {"x": 11, "y": 60},
        "chapters": [
            {"title": "El faro que parpadea", "text": "Luma camina por un valle de espejos y descubre que el faro de la entrada lleva días parpadeando. No está roto: está pidiendo que alguien lea sus señales en voz alta."},
            {"title": "Una palabra, no un juicio", "text": "Nombrar una emoción no la empeora ni la arregla. Es una hipótesis amable que te ayuda a saber qué necesitas. «Siento miedo» informa; «soy cobarde» etiqueta."},
            {"title": "El mapa se dibuja caminando", "text": "Cada vez que observas una señal corporal y la pones en palabras, el valle enciende una luz. Luma te recuerda que nadie tiene que sentir de una forma concreta para empezar."},
        ],
    },
    {
        "id": "calma",
        "name": "Bosque de la Calma",
        "eyebrow": "Bajar el ruido sin desaparecer",
        "description": "Senderos lentos donde practicar pausas, respiración y estrategias de regulación para recuperar elección.",
        "guide": "Nilo",
        "character": "Nilo, guardián de los senderos lentos",
        "story": "Nilo cuida un sendero que solo aparece cuando alguien se concede un minuto sin exigirse estar bien.",
        "color": "#A78BFA",
        "focus": "Regulación emocional",
        "mission": "La pausa entre dos hojas",
        "mission_id": "m2",
        "game_id": "regulacion",
        "reward": "Semilla de Calma",
        "collectible_id": "m2",
        "activity": "Respiración 4–6 y pausa consciente",
        "challenge": "Elige una herramienta que te acompañe durante 60 segundos.",
        "xp_required": 90,
        "icon": "≈",
        "map": {"x": 27, "y": 32},
        "chapters": [
            {"title": "El sendero que aparece", "text": "Nilo explica que la calma no es la ausencia de emoción. Es el espacio que aparece cuando dejas de responder en el primer segundo y recuperas la elección de qué hacer."},
            {"title": "Respirar sin forzar", "text": "Una exhalación un poco más larga que la inhalación puede bajar la activación del cuerpo. Si marea, se detiene: ningún ejercicio vale más que tu comodidad."},
            {"title": "Un minuto también cuenta", "text": "La regulación se practica en dosis pequeñas. Una pausa de sesenta segundos, repetida cuando la necesitas, entrena más que una promesa enorme que no puedes sostener."},
        ],
    },
    {
        "id": "vinculos",
        "name": "Ciudad de los Vínculos",
        "eyebrow": "Cuidar el encuentro",
        "description": "Una ciudad de puentes para practicar empatía, escucha, límites y conversaciones asertivas.",
        "guide": "Vera",
        "character": "Vera, arquitecta de conversaciones",
        "story": "Vera está reparando un puente y busca palabras que permitan cruzarlo sin dejar a nadie atrás.",
        "color": "#F6B86A",
        "focus": "Habilidades sociales",
        "mission": "Puentes que sí sostienen",
        "mission_id": "m3",
        "game_id": "asertividad",
        "reward": "Insignia Escucha Clara",
        "collectible_id": "m3",
        "activity": "Guion de comunicación asertiva",
        "challenge": "Reescribe una acusación como una petición concreta.",
        "xp_required": 190,
        "icon": "◇",
        "map": {"x": 44, "y": 62},
        "chapters": [
            {"title": "El puente a medio hacer", "text": "Vera dibuja puentes con tres piezas: un hecho que ambas personas pueden ver, el impacto que tuvo en ti y una petición concreta. Sin las tres, el puente se tambalea."},
            {"title": "Escuchar no es ceder", "text": "Escuchar significa reunir información antes de decidir. Puedes comprender la perspectiva de alguien y aun así sostener un límite claro sobre lo que necesitas."},
            {"title": "Reparar también es parte", "text": "Cuando algo sale mal, una disculpa específica —«cambié el plan sin avisarte y te dejé esperando»— abre más puertas que un «perdón» genérico sin siguiente paso."},
        ],
    },
    {
        "id": "valor",
        "name": "Montañas del Valor",
        "eyebrow": "Actuar con miedo a bordo",
        "description": "Cumbres para explorar decisiones difíciles, pedir apoyo y avanzar sin exigir perfección.",
        "guide": "Ari",
        "character": "Ari, exploradora de pasos posibles",
        "story": "Ari no busca la cima más alta: marca rutas seguras para quienes deciden avanzar acompañados.",
        "color": "#FB7185",
        "focus": "Toma de decisiones",
        "mission": "Un paso posible",
        "mission_id": "m4",
        "game_id": "limites",
        "reward": "Cristal de Coraje",
        "collectible_id": "m4",
        "activity": "Escalera de acciones pequeñas",
        "challenge": "Selecciona el siguiente paso seguro, no el más espectacular.",
        "xp_required": 300,
        "icon": "▲",
        "map": {"x": 61, "y": 30},
        "chapters": [
            {"title": "La cumbre que no hace falta", "text": "Ari traza rutas que suben poco a poco y con refugio. El valor no es lanzarse sin red: es moverse con miedo a bordo y con apoyos que hagan el camino más seguro."},
            {"title": "Pedir ayuda es una técnica", "text": "Decir «necesito compañía para esto» es una estrategia, no una confesión de debilidad. La autonomía incluye saber cuándo no tienes que cargar algo sola."},
            {"title": "Límites que te cuidan", "text": "Un límite describe lo que tú harás, no lo que la otra persona debe hacer. «No voy a compartir eso; si insisten, me retiro» deja claro el cuidado sin intentar controlar a nadie."},
        ],
    },
    {
        "id": "reflexion",
        "name": "Archipiélago de la Reflexión",
        "eyebrow": "Aprender de lo vivido",
        "description": "Islas conectadas por preguntas que ayudan a encontrar patrones, aprendizajes y nuevas perspectivas.",
        "guide": "Mara",
        "character": "Mara, navegante de preguntas",
        "story": "Mara colecciona cartas entre islas para recordar que una historia puede revisarse sin borrar lo que ocurrió.",
        "color": "#60A5FA",
        "focus": "Reflexión y perspectiva",
        "mission": "Cartas entre islas",
        "mission_id": "m5",
        "game_id": "hechos",
        "reward": "Mapa de Perspectivas",
        "collectible_id": "m5",
        "activity": "Tres preguntas para reencuadrar",
        "challenge": "Encuentra una interpretación alternativa que también sea posible.",
        "xp_required": 420,
        "icon": "✦",
        "map": {"x": 77, "y": 52},
        "chapters": [
            {"title": "La carta que llegó tarde", "text": "Mara recibe una carta escrita hace años y descubre que la historia que contaba ya no coincide con lo que recuerda. Revisar no es borrar: es añadir perspectiva."},
            {"title": "Hecho, emoción, historia", "text": "«No respondió en tres horas» es un hecho. «Ya no le importo» es una historia que tu mente contó con información incompleta. Separarlos no elimina el dolor: te devuelve opciones."},
            {"title": "Preguntar antes de concluir", "text": "Una pregunta honesta —«¿todo bien? Te escribí antes»— suele abrir más caminos que una conclusión silenciosa construida en la espera."},
        ],
    },
    {
        "id": "equilibrio",
        "name": "Santuario del Equilibrio",
        "eyebrow": "Integrar, no apagar",
        "description": "Un santuario para combinar habilidades y construir un plan de cuidado emocional realista.",
        "guide": "Bruma",
        "character": "Bruma, guía de constelaciones",
        "story": "Bruma reúne los aprendizajes del viaje para convertirlos en una constelación que puedas consultar cuando vuelvas.",
        "color": "#C084FC",
        "focus": "Integración",
        "mission": "El ritual de regreso",
        "mission_id": "m6",
        "game_id": "empatia",
        "reward": "Constelación Equilibrio",
        "collectible_id": "m6",
        "activity": "Plan personal de regulación",
        "challenge": "Diseña una secuencia de tres apoyos para un momento difícil.",
        "xp_required": 560,
        "icon": "✧",
        "map": {"x": 91, "y": 26},
        "chapters": [
            {"title": "La constelación que ya existía", "text": "Bruma no enseña una técnica nueva: une lo que ya aprendiste. Una señal, una herramienta y una persona de apoyo forman un plan pequeño que puedes consultar cuando el momento se vuelve intenso."},
            {"title": "Realista, no perfecto", "text": "Un ritual de cuidado que cabe en una semana difícil vale más que un plan ideal que nunca ocurre. Tres pasos repetibles bastan para empezar."},
            {"title": "Volver no es empezar de cero", "text": "Si dejas de practicar un tiempo, el mapa sigue aquí. EMOTIA no castiga la pausa: te recibe con lo que ya construiste."},
        ],
    },
]

COLLECTIBLES = [
    {"id": "m1", "name": "Faro del nombre", "region": "autoconocimiento", "description": "Una luz para distinguir señal y juicio."},
    {"id": "m2", "name": "Semilla de pausa", "region": "calma", "description": "Crece con una respiración que te devuelve elección."},
    {"id": "m3", "name": "Puente de escucha", "region": "vinculos", "description": "Recuerda que una petición puede cuidar el encuentro."},
    {"id": "m4", "name": "Cristal del paso seguro", "region": "valor", "description": "Brilla cuando eliges avanzar con apoyo."},
    {"id": "m5", "name": "Carta de perspectiva", "region": "reflexion", "description": "Abre una segunda lectura sin negar el hecho."},
    {"id": "m6", "name": "Constelación de regreso", "region": "equilibrio", "description": "Une tres herramientas en un plan posible."},
]

EMOTIONS = [
    {"name": "Alegría", "kind": "básica", "color": "#F6B86A", "definition": "Sensación de bienestar, vitalidad o satisfacción ante algo valioso.", "signals": "Más energía, sonrisa espontánea, apertura corporal.", "needs": "Compartir, celebrar, descansar y saborear el momento.", "triggers": "Encuentro, logro, juego, conexión o alivio.", "similar": "Se diferencia de la euforia porque puede ser serena y sostenible.", "exercise": "Describe qué ocurrió, qué valor tiene y cómo puedes disfrutarlo sin apresurarlo.", "tool": "Pausa consciente"},
    {"name": "Tristeza", "kind": "básica", "color": "#60A5FA", "definition": "Respuesta ante una pérdida, decepción o necesidad de cuidado no atendida.", "signals": "Menor energía, nudo en la garganta, ganas de aislarse.", "needs": "Consuelo, descanso, compañía elegida y tiempo para procesar.", "triggers": "Pérdida, separación, frustración o cansancio acumulado.", "similar": "No es lo mismo que depresión; una emoción no determina un diagnóstico.", "exercise": "Nombra la pérdida o necesidad y elige una persona o acción de apoyo.", "tool": "Preparar una conversación"},
    {"name": "Enojo", "kind": "básica", "color": "#FB7185", "definition": "Energía que señala una posible injusticia, límite cruzado o frustración.", "signals": "Calor, tensión mandibular, impulso de actuar rápido.", "needs": "Seguridad, límites, reparación y tiempo para responder.", "triggers": "Falta de respeto, bloqueo, trato injusto o sobrecarga.", "similar": "Puede coexistir con tristeza o miedo; no justifica dañar a alguien.", "exercise": "Pausa, separa hecho e interpretación y formula una petición concreta.", "tool": "Respiración 4–6"},
    {"name": "Miedo", "kind": "básica", "color": "#A78BFA", "definition": "Respuesta de protección ante una amenaza real o imaginada.", "signals": "Alerta, corazón acelerado, tensión, deseo de escapar.", "needs": "Seguridad, información, apoyo y una acción gradual.", "triggers": "Riesgo, incertidumbre, exposición o experiencias previas.", "similar": "La prudencia escucha el miedo; la evitación automática no siempre protege.", "exercise": "Identifica el riesgo actual, qué controlas y cuál es el paso más pequeño.", "tool": "Respiración 4–6"},
    {"name": "Asombro", "kind": "básica", "color": "#71E5D0", "definition": "Apertura intensa ante algo nuevo, amplio o inesperado.", "signals": "Atención amplia, quietud momentánea, curiosidad.", "needs": "Tiempo para explorar, comprender e integrar.", "triggers": "Descubrimiento, belleza, cambio o sorpresa.", "similar": "Puede sentirse agradable o incómodo según la situación.", "exercise": "Escribe tres preguntas que la experiencia te despierta.", "tool": "Pausa consciente"},
    {"name": "Culpa", "kind": "compleja", "color": "#C084FC", "definition": "Malestar relacionado con una acción propia que afectó a alguien o a un valor.", "signals": "Peso en el pecho, rumiación, impulso de reparar.", "needs": "Responsabilidad proporcionada, reparación y autocompasión.", "triggers": "Error, daño involuntario o incumplir un valor.", "similar": "La vergüenza juzga el yo completo; la culpa puede orientar una reparación.", "exercise": "Describe el hecho, tu responsabilidad real y una reparación posible.", "tool": "Hecho, emoción, historia"},
    {"name": "Vergüenza", "kind": "compleja", "color": "#F6B86A", "definition": "Sensación de quedar expuesto o juzgado, a veces con deseo de esconderse.", "signals": "Rubor, mirada baja, bloqueo o ganas de desaparecer.", "needs": "Dignidad, privacidad, aceptación y una mirada más amplia.", "triggers": "Exposición, burla, comparación o crítica.", "similar": "No prueba que haya algo malo en ti; necesita contexto y cuidado.", "exercise": "Habla contigo como hablarías con alguien que aprecias en la misma situación.", "tool": "Hecho, emoción, historia"},
    {"name": "Gratitud", "kind": "compleja", "color": "#71E5D0", "definition": "Reconocimiento de algo valioso recibido, creado o compartido.", "signals": "Calidez, calma, deseo de agradecer o corresponder.", "needs": "Notar, expresar y mantener reciprocidad sin obligación.", "triggers": "Ayuda, cuidado, oportunidad o gesto significativo.", "similar": "No exige negar problemas ni estar agradecido por el daño.", "exercise": "Nombra el gesto, su impacto y una forma libre de responder.", "tool": "Preparar una conversación"},
    {"name": "Soledad", "kind": "compleja", "color": "#60A5FA", "definition": "Señal de distancia entre la conexión deseada y la conexión disponible.", "signals": "Vacío, cansancio social o deseo de compañía específica.", "needs": "Conexión segura, pertenencia y apoyo de calidad.", "triggers": "Cambios, aislamiento, conflicto o falta de comprensión.", "similar": "Puede aparecer incluso estando con otras personas.", "exercise": "Define qué tipo de conexión necesitas y una invitación concreta.", "tool": "Preparar una conversación"},
    {"name": "Esperanza", "kind": "compleja", "color": "#A78BFA", "definition": "Orientación hacia una posibilidad valiosa junto con la idea de que puedes actuar de algún modo.", "signals": "Energía estable, imaginación de futuros y disposición a intentar.", "needs": "Metas pequeñas, apoyo y flexibilidad.", "triggers": "Oportunidad, acompañamiento, aprendizaje o recuperación.", "similar": "No es optimismo ciego; acepta la incertidumbre y planifica.", "exercise": "Escribe una posibilidad, un obstáculo y un paso de hoy.", "tool": "Preparar una conversación"},
]

MISSIONS = [
    {
        "id": "m1",
        "title": "Ponle nombre al clima",
        "region": "autoconocimiento",
        "description": "Identifica una emoción y una señal corporal sin juzgarla.",
        "objective": "Reconocer una emoción y una señal corporal en una escena cotidiana.",
        "skill": "Autoconciencia",
        "situation": "Antes de una exposición notas calor en las manos y ganas de salir del aula.",
        "interaction": "Elige una palabra emocional y una señal que puedas observar.",
        "feedback": "Nombrar no elimina la emoción; crea información para decidir el siguiente paso.",
        "reflection": "¿Qué cambia cuando describes lo que pasa sin llamarte débil?",
        "practice": "Anota una emoción y una señal corporal en tu día.",
        "xp": 40,
        "tag": "Observar",
        "quiz": [
            {
                "question": "Antes de exponer notas calor en las manos. ¿Qué distingue una observación de una interpretación?",
                "options": ["«Las manos calientes» es observación; «voy a fracasar» es interpretación", "Ambas son hechos comprobados", "Ambas son emociones distintas"],
                "answer": 0,
                "feedback": "La señal corporal es observable. La conclusión sobre el futuro es una historia que tu mente agregó y que puedes revisar.",
            },
            {
                "question": "¿Cuál de estas frases nombra una emoción sin juzgarte?",
                "options": ["«Siento miedo y mi corazón va rápido»", "«Soy un desastre»", "«No debería sentir nada»"],
                "answer": 0,
                "feedback": "Describir la emoción y su señal deja espacio para elegir. La etiqueta sobre toda tu persona no informa, solo aprieta.",
            },
        ],
    },
    {
        "id": "m2",
        "title": "La pausa entre dos hojas",
        "region": "calma",
        "description": "Practica seis ciclos de respiración lenta y registra qué cambia.",
        "objective": "Probar una pausa breve para recuperar elección antes de responder.",
        "skill": "Autogestión",
        "situation": "Lees un mensaje que te activa y sientes el impulso de contestar de inmediato.",
        "interaction": "Haz seis ciclos con una exhalación cómoda y elige qué notas.",
        "feedback": "La pausa no niega el enojo; abre un intervalo para actuar con más opciones.",
        "reflection": "¿Qué opción aparece cuando no tienes que responder en el primer segundo?",
        "practice": "Practica la respiración 4–6 durante un minuto si es cómoda para ti.",
        "xp": 50,
        "tag": "Regular",
        "quiz": [
            {
                "question": "¿Qué hace una exhalación más larga que la inhalación?",
                "options": ["Ayuda a bajar la activación del cuerpo", "Elimina el enojo para siempre", "Evita que sientas algo"],
                "answer": 0,
                "feedback": "Respirar lento activa el sistema de calma. No borra la emoción: te da unos segundos más para elegir.",
            },
            {
                "question": "Si la respiración te marea o incomoda, ¿qué es más cuidadoso?",
                "options": ["Volver a tu ritmo natural o detenerte", "Aguantar para terminar el ejercicio", "Respirar cada vez más rápido"],
                "answer": 0,
                "feedback": "Ningún ejercicio vale más que tu comodidad. Puedes cambiar de herramienta sin fallar una misión.",
            },
        ],
    },
    {
        "id": "m3",
        "title": "Una petición que abre puertas",
        "region": "vinculos",
        "description": "Transforma una acusación en una frase asertiva con hecho, emoción y petición.",
        "objective": "Formular una petición clara sin atacar ni desaparecer.",
        "skill": "Habilidades relacionales",
        "situation": "Una persona cambia un acuerdo varias veces sin avisarte.",
        "interaction": "Ordena una frase con hecho observable, impacto y petición concreta.",
        "feedback": "Una petición verificable permite responder al problema sin convertirlo en un juicio sobre la persona.",
        "reflection": "¿Qué necesitas pedir para cuidar el vínculo y tu límite?",
        "practice": "Escribe una petición en primera persona para una conversación realista.",
        "xp": 60,
        "tag": "Conectar",
        "quiz": [
            {
                "question": "¿Cuál de estas frases es una petición asertiva?",
                "options": ["«Cuando cambia el plan sin avisar me confundo; ¿puedes avisarme antes?»", "«Siempre haces todo mal»", "«Olvídalo, no me importa»"],
                "answer": 0,
                "feedback": "Hecho, impacto y petición: tres piezas que permiten responder sin defenderse.",
            },
            {
                "question": "Escuchar la perspectiva de otra persona significa…",
                "options": ["Reunir información antes de decidir, sin ceder tus límites", "Aceptar todo lo que pide", "Renunciar a lo que necesitas"],
                "answer": 0,
                "feedback": "Puedes comprender a alguien y aun así sostener un límite claro. Escuchar no es ceder.",
            },
        ],
    },
    {
        "id": "m4",
        "title": "El siguiente paso seguro",
        "region": "valor",
        "description": "Divide una decisión difícil en una acción pequeña y realista.",
        "objective": "Elegir un paso seguro y alcanzable ante una decisión difícil.",
        "skill": "Toma de decisiones responsable",
        "situation": "Quieres pedir ayuda, pero imaginas muchas consecuencias posibles.",
        "interaction": "Separa lo que controlas, lo que necesitas saber y el paso más pequeño.",
        "feedback": "Avanzar no exige certeza total; exige una opción proporcionada y apoyo suficiente.",
        "reflection": "¿Qué persona, información o límite haría más seguro el siguiente paso?",
        "practice": "Define una acción de menos de diez minutos y cuándo la harás.",
        "xp": 55,
        "tag": "Avanzar",
        "quiz": [
            {
                "question": "¿Qué caracteriza a un paso seguro?",
                "options": ["Es pequeño, concreto y está dentro de lo que controlas", "Es la decisión más grande posible", "Solo cuenta si no sientes miedo"],
                "answer": 0,
                "feedback": "Un paso seguro reduce el riesgo y te permite evaluar antes de seguir. El miedo puede ir contigo.",
            },
            {
                "question": "Pedir ayuda en una decisión difícil…",
                "options": ["Es una estrategia de valentía y autonomía", "Demuestra debilidad", "Solo sirve si no puedes hacer nada solo"],
                "answer": 0,
                "feedback": "La autonomía incluye elegir con quién caminar. Pedir apoyo amplía opciones en lugar de quitarlas.",
            },
        ],
    },
    {
        "id": "m5",
        "title": "Dos lecturas de la misma isla",
        "region": "reflexion",
        "description": "Escribe una interpretación alternativa de una situación reciente.",
        "objective": "Distinguir un hecho de una interpretación y construir otra lectura posible.",
        "skill": "Perspectiva y conciencia social",
        "situation": "Un amigo no responde y tu mente concluye que ya no le importas.",
        "interaction": "Escribe el hecho y dos explicaciones compatibles con la información disponible.",
        "feedback": "Una alternativa no tiene que ser positiva; solo debe reconocer que aún falta información.",
        "reflection": "¿Qué dato nuevo cambiaría tu interpretación?",
        "practice": "Antes de actuar, formula una pregunta que aclare el contexto.",
        "xp": 45,
        "tag": "Reencuadrar",
        "quiz": [
            {
                "question": "«No respondió en tres horas». ¿Qué es esto?",
                "options": ["Un hecho observable", "Una emoción", "Una interpretación sobre lo que siente"],
                "answer": 0,
                "feedback": "El hecho es el dato. Lo que significa para ti es una interpretación que puede tener más de una versión.",
            },
            {
                "question": "Una interpretación alternativa debería…",
                "options": ["Reconocer que todavía falta información", "Ser siempre positiva", "Borrar el hecho que ocurrió"],
                "answer": 0,
                "feedback": "No se trata de forzar optimismo: se trata de no cerrar la historia antes de tener datos.",
            },
        ],
    },
    {
        "id": "m6",
        "title": "Tu ritual de regreso",
        "region": "equilibrio",
        "description": "Combina tres herramientas para tu plan personal de cuidado.",
        "objective": "Crear una secuencia de apoyo para volver a elegir en un momento intenso.",
        "skill": "Integración de habilidades",
        "situation": "Tu semana acumula cansancio, conflicto y poco tiempo para recuperarte.",
        "interaction": "Elige una señal, una herramienta de regulación y una forma de pedir apoyo.",
        "feedback": "Un plan pequeño y repetible suele ser más útil que una promesa perfecta.",
        "reflection": "¿Qué parte de tu ritual depende de ti y qué parte necesita compañía?",
        "practice": "Guarda una secuencia de tres pasos en un lugar fácil de consultar.",
        "xp": 80,
        "tag": "Integrar",
        "quiz": [
            {
                "question": "Un plan de cuidado que de verdad funciona suele ser…",
                "options": ["Pequeño, repetible y con apoyos", "Perfecto y muy largo", "Dependiente solo de fuerza de voluntad"],
                "answer": 0,
                "feedback": "La constancia nace de pasos que caben en una semana difícil, no de promesas enormes.",
            },
            {
                "question": "¿Qué parte de un ritual de regreso no depende solo de ti?",
                "options": ["El apoyo de otra persona", "Tu respiración", "Elegir una pausa"],
                "answer": 0,
                "feedback": "Reconocer qué necesita compañía evita exigirte resolver todo en solitario.",
            },
        ],
    },
]

MINIGAMES = [
    {
        "id": "identificacion",
        "title": "El radar de señales",
        "region": "autoconocimiento",
        "mode": "radar",
        "icon": "◉",
        "xp": 30,
        "description": "Explora escenas, mira sus pistas y toca la emoción que podría estar presente.",
        "prompt": "Lee la escena, observa la señal y elige una emoción posible.",
        "rounds": [
            {"scene": "Te cancelan un plan importante a última hora.", "signal": "Tu energía baja y aparece un nudo en la garganta.", "options": ["Decepción / tristeza", "Alegría", "Calma absoluta"], "answer": 0, "explain": "Una expectativa que se rompe puede traer decepción o tristeza; también pueden coexistir otras emociones."},
            {"scene": "Recibes un mensaje inesperadamente amable.", "signal": "Sientes calor en el pecho y ganas de compartirlo.", "options": ["Gratitud / alegría", "Enojo", "Vergüenza"], "answer": 0, "explain": "La gratitud y la alegría pueden aparecer cuando reconoces un gesto valioso."},
            {"scene": "Vas a hablar frente al grupo y notas las manos tensas.", "signal": "Tu corazón acelera y buscas una salida.", "options": ["Miedo / nervios", "Aburrimiento", "Gratitud"], "answer": 0, "explain": "La alerta corporal puede señalar miedo o nervios; nombrarla ayuda a elegir un paso seguro."},
        ],
        "explain": "Identificar una emoción es una hipótesis amable, no un diagnóstico.",
    },
    {
        "id": "asociacion",
        "title": "Puentes de significado",
        "region": "autoconocimiento",
        "mode": "match",
        "icon": "⌘",
        "xp": 35,
        "description": "Une señales con necesidades y construye una lectura más completa de lo que ocurre.",
        "prompt": "Toca una señal y después la necesidad que podría acompañarla.",
        "pairs": [
            {"signal": "Alguien interrumpe varias veces lo que dices.", "need": "Ser escuchado y respetado"},
            {"signal": "Llevas horas resolviendo cosas sin descanso.", "need": "Pausa y recuperación"},
            {"signal": "Te sientes fuera de un grupo.", "need": "Conexión segura"},
        ],
        "explain": "Reconocer una necesidad permite formular un límite, una petición o una acción de cuidado.",
    },
    {
        "id": "hechos",
        "title": "Laboratorio de perspectiva",
        "region": "reflexion",
        "mode": "radar",
        "icon": "◇",
        "xp": 30,
        "description": "Mueve tu atención entre hecho, emoción e interpretación para abrir más de una lectura.",
        "prompt": "Mira la frase y toca la lectura que separa el dato de la historia.",
        "rounds": [
            {"scene": "«No respondió durante tres horas, así que ya no le importo».", "signal": "Hay una parte observable y otra que tu mente está concluyendo.", "options": ["La frase «ya no le importo» es interpretación", "Las tres horas son una emoción", "Todo es un hecho"], "answer": 0, "explain": "El tiempo sin respuesta es observable; la conclusión sobre lo que alguien siente es una interpretación revisable."},
            {"scene": "«Mi compañero miró al suelo durante la conversación».", "signal": "No sabes todavía qué significa su gesto.", "options": ["Podría tener varias explicaciones", "Seguro está enojado conmigo", "No ocurrió nada"], "answer": 0, "explain": "Una perspectiva abierta conserva el dato y deja espacio para preguntar antes de adivinar."},
            {"scene": "«Me equivoqué en una respuesta y pensé que soy un fracaso».", "signal": "Un hecho se mezcló con un juicio sobre toda tu identidad.", "options": ["Equivocarse no define a toda la persona", "El pensamiento siempre es un hecho", "No hay nada que observar"], "answer": 0, "explain": "Puedes reconocer el error sin convertirlo en una etiqueta total sobre ti."},
        ],
        "explain": "Distinguir hecho, emoción e historia abre opciones sin borrar lo que ocurrió.",
    },
    {
        "id": "conflictos",
        "title": "La sala de acuerdos",
        "region": "vinculos",
        "mode": "steps",
        "icon": "△",
        "xp": 35,
        "description": "Elige el siguiente paso seguro para que un conflicto no se convierta en una avalancha de mensajes.",
        "prompt": "Toca la acción que conviene primero en esta escena.",
        "steps": [
            {"scene": "Un acuerdo cambió sin avisarte y sientes mucho enojo.", "options": ["PAUSA", "ACLARA", "ATAQUE"], "answer": 0, "explain": "Pausar reduce la velocidad y te devuelve opciones antes de responder."},
            {"scene": "Ya puedes hablar sin gritar ni desaparecer.", "options": ["ADIVINA", "ACLARA", "CASTIGA"], "answer": 1, "explain": "Aclarar qué ocurrió y qué necesitas evita convertir una suposición en una acusación."},
            {"scene": "La otra persona explica su perspectiva.", "options": ["ESCUCHA", "INTERRUMPE", "HUYE"], "answer": 0, "explain": "Escuchar no significa aceptar todo; significa reunir información para construir un acuerdo."},
        ],
        "explain": "Un conflicto se puede recorrer por pasos: bajar intensidad, aclarar, escuchar y pedir.",
    },
    {
        "id": "asertividad",
        "title": "Frases que construyen",
        "region": "vinculos",
        "mode": "build",
        "icon": "✦",
        "xp": 40,
        "description": "Arma una frase asertiva con hecho, impacto y petición. Toca las piezas en orden.",
        "prompt": "Construye una frase que cuide el vínculo y también tu límite.",
        "sentence": ["Cuando cambias el plan sin avisar", "me siento confundido", "¿puedes avisarme antes?"],
        "distractors": ["siempre haces todo mal", "da igual, olvídalo"],
        "explain": "La frase describe un hecho, expresa un impacto y termina con una petición verificable.",
    },
    {
        "id": "empatia",
        "title": "La ventana de otra persona",
        "region": "vinculos",
        "mode": "radar",
        "icon": "◌",
        "xp": 35,
        "description": "Elige respuestas que acompañan sin adivinar ni minimizar la experiencia de alguien.",
        "prompt": "Mira la escena y toca la respuesta que abre una conversación segura.",
        "rounds": [
            {"scene": "Una persona dice: «Hoy todo me rebasó».", "signal": "No sabes todavía si quiere soluciones o compañía.", "options": ["«Suena difícil; ¿quieres que te escuche o pensemos opciones?»", "«Yo sé exactamente cómo te sientes»", "«Eso no es para tanto»"], "answer": 0, "explain": "La empatía valida y pregunta qué apoyo necesita la otra persona."},
            {"scene": "Tu amiga guarda silencio después de recibir una crítica.", "signal": "Su silencio no te permite adivinar lo que necesita.", "options": ["«¿Quieres espacio o compañía?»", "«Seguro estás exagerando»", "«Te obligaré a hablar»"], "answer": 0, "explain": "Ofrecer opciones respeta el ritmo y deja que la otra persona elija apoyo."},
            {"scene": "Alguien cuenta un problema que no puedes resolver.", "signal": "Acompañar también puede ser escuchar.", "options": ["«Puedo escucharte aunque no tenga una solución inmediata»", "«No sirve hablar si no hay solución»", "«Cambia de tema»"], "answer": 0, "explain": "La presencia y la escucha pueden ser apoyo aunque no resuelvan el problema."},
        ],
        "explain": "La empatía se practica con curiosidad, validación y respeto por la autonomía.",
    },
    {
        "id": "limites",
        "title": "El guardián del umbral",
        "region": "valor",
        "mode": "build",
        "icon": "⬡",
        "xp": 40,
        "description": "Arma un límite claro y descubre qué acción depende de ti.",
        "prompt": "Construye un límite sin controlar las decisiones de otra persona.",
        "sentence": ["No quiero compartir eso", "prefiero hablar de otra cosa", "y me retiraré si siguen insistiendo"],
        "distractors": ["si me quisieras lo harías", "nunca confiaré en nadie"],
        "explain": "Un límite describe lo que quieres o no quieres y qué harás para cuidarte.",
    },
    {
        "id": "regulacion",
        "title": "Kit para volver",
        "region": "calma",
        "mode": "breathe",
        "icon": "≈",
        "xp": 25,
        "description": "Completa tres ciclos de respiración cómoda y elige un ancla sensorial para volver a tener opciones.",
        "prompt": "Sigue el ritmo con el círculo. No fuerces la respiración: puedes detenerte cuando quieras.",
        "cycles": 3,
        "inhale": 4,
        "exhale": 6,
        "anchor_options": ["Nombra cinco cosas que ves", "Aprieta y suelta las manos suavemente", "Pide compañía a alguien de confianza"],
        "explain": "Una exhalación más larga y un anclaje sensorial pueden crear espacio antes de actuar.",
    },
]

ARCADE = {
    "id": "arcade-bruma",
    "title": "El vuelo de Bruma",
    "description": "Un recorrido libre por el Mundo Interior: mueve a Bruma, recoge las cuatro luces y llega al portal. Sin preguntas, solo exploración.",
    "xp": 20,
}

TOOLS = [
    {
        "id": "pausa",
        "title": "Pausa consciente",
        "time": "60 segundos",
        "kind": "steps",
        "xp": 10,
        "summary": "Detener el piloto automático y mirar qué necesitas ahora.",
        "steps": [
            {"text": "Detén el movimiento si es seguro. Deja el teléfono o el teclado un momento.", "seconds": 15},
            {"text": "Nota tres cosas que ves y dos sonidos. Sin cambiar nada, solo notando.", "seconds": 20},
            {"text": "Pregúntate: ¿qué necesito ahora mismo? Una palabra basta.", "seconds": 25},
        ],
    },
    {
        "id": "respiracion",
        "title": "Respiración 4–6",
        "time": "2 minutos",
        "kind": "breathe",
        "xp": 15,
        "summary": "Una exhalación más larga para bajar el ritmo del cuerpo.",
        "cycles": 6,
        "inhale": 4,
        "exhale": 6,
        "steps": [
            {"text": "Inhala contando 4.", "seconds": 4},
            {"text": "Exhala contando 6, sin forzar.", "seconds": 6},
            {"text": "Repite seis ciclos y nota cualquier cambio.", "seconds": 0},
        ],
    },
    {
        "id": "hecho",
        "title": "Hecho, emoción, historia",
        "time": "3 minutos",
        "kind": "fields",
        "xp": 15,
        "summary": "Separar el dato de lo que tu mente agregó.",
        "steps": [
            {"text": "Escribe lo observable, sin adjetivos ni conclusiones.", "seconds": 0, "field": "hecho", "placeholder": "Ej.: no respondió el mensaje desde las 10:00"},
            {"text": "Nombra la emoción y su intensidad.", "seconds": 0, "field": "emocion", "placeholder": "Ej.: enojo 6/10, tristeza 4/10"},
            {"text": "Señala la historia que tu mente está agregando.", "seconds": 0, "field": "historia", "placeholder": "Ej.: «ya no le importo»"},
            {"text": "Ahora escribe otra lectura posible con la misma información.", "seconds": 0, "field": "alternativa", "placeholder": "Ej.: puede estar ocupada o sin batería"},
        ],
    },
    {
        "id": "asertiva",
        "title": "Comunicación asertiva",
        "time": "5 minutos",
        "kind": "fields",
        "xp": 20,
        "summary": "Preparar una petición que cuide el vínculo y tu límite.",
        "steps": [
            {"text": "Describe el hecho sin exagerar.", "seconds": 0, "field": "hecho", "placeholder": "Cuando…"},
            {"text": "Expresa tu emoción o impacto.", "seconds": 0, "field": "impacto", "placeholder": "Me siento… porque…"},
            {"text": "Formula una petición concreta y negociable.", "seconds": 0, "field": "peticion", "placeholder": "¿Puedes…?"},
        ],
    },
    {
        "id": "limite",
        "title": "Reconocer un límite",
        "time": "3 minutos",
        "kind": "fields",
        "xp": 15,
        "summary": "Aclarar qué no quieres y qué harás para cuidarte.",
        "steps": [
            {"text": "Aclara qué no quieres o no puedes.", "seconds": 0, "field": "no", "placeholder": "No quiero…"},
            {"text": "Dilo en primera persona.", "seconds": 0, "field": "frase", "placeholder": "No voy a… / Prefiero…"},
            {"text": "Decide qué harás para cuidarte si no se respeta.", "seconds": 0, "field": "cuidado", "placeholder": "Si insisten, me retiraré / pediré apoyo a…"},
        ],
    },
    {
        "id": "conversacion",
        "title": "Preparar una conversación",
        "time": "8 minutos",
        "kind": "fields",
        "xp": 20,
        "summary": "Llegar a una conversación difícil con un plan mínimo.",
        "steps": [
            {"text": "Define tu objetivo mínimo: qué necesitas que pase.", "seconds": 0, "field": "objetivo", "placeholder": "Quiero acordar…"},
            {"text": "Elige un momento y lugar seguros.", "seconds": 0, "field": "contexto", "placeholder": "Cuándo y dónde…"},
            {"text": "Prepara una frase de salida si sube la tensión.", "seconds": 0, "field": "salida", "placeholder": "«Necesito una pausa; seguimos en 20 minutos»"},
        ],
    },
]

ACHIEVEMENTS = [
    {"id": "first_step", "title": "Primer Faro", "description": "Completa tu primera actividad.", "metric": "activities", "goal": 1, "icon": "◉"},
    {"id": "curious", "title": "Mirada Curiosa", "description": "Registra tres reflexiones en tu diario.", "metric": "journal", "goal": 3, "icon": "✎"},
    {"id": "bridge", "title": "Puente de Escucha", "description": "Completa una actividad de vínculos.", "metric": "links", "goal": 1, "icon": "◇"},
    {"id": "steady", "title": "Volver a Elegir", "description": "Gana 200 XP practicando sin prisa.", "metric": "xp", "goal": 200, "icon": "✦"},
    {"id": "navigator", "title": "Navegante", "description": "Completa una misión en tres regiones distintas.", "metric": "regions", "goal": 3, "icon": "▲"},
    {"id": "collector", "title": "Coleccionista de luces", "description": "Reúne cuatro piezas de la colección.", "metric": "collection", "goal": 4, "icon": "✧"},
    {"id": "ritual", "title": "Ritual de regreso", "description": "Practica en cinco días distintos.", "metric": "days", "goal": 5, "icon": "≈"},
    {"id": "constellation", "title": "Constelación completa", "description": "Gana 600 XP y une todo el mapa.", "metric": "xp", "goal": 600, "icon": "★"},
]

DAILY_TIPS = [
    "Nombra una emoción sin intentar corregirla todavía.",
    "Si el día fue intenso, prueba una pausa de 60 segundos antes de responder.",
    "Distingue el hecho de la historia: ¿qué viste y qué concluyó tu mente?",
    "Una petición clara cuida más el vínculo que una acusación.",
    "Pedir ayuda es una estrategia, no una falla.",
    "¿Qué parte de lo que te preocupa depende de ti y qué parte necesita compañía?",
    "Guarda una herramienta para tu próximo momento difícil.",
]

THEMES = {
    "aurora": {"label": "Aurora nocturna", "accent": "#71E5D0", "secondary": "#A78BFA"},
    "quiet": {"label": "Calma profunda", "accent": "#8FD3FF", "secondary": "#6E8BFF"},
    "sunrise": {"label": "Primer sol", "accent": "#F6B86A", "secondary": "#FB7185"},
}


def region_by_id(region_id: str) -> dict | None:
    return next((region for region in REGIONS if region["id"] == region_id), None)


def mission_by_id(mission_id: str) -> dict | None:
    return next((mission for mission in MISSIONS if mission["id"] == mission_id), None)


def game_by_id(game_id: str) -> dict | None:
    return next((game for game in MINIGAMES if game["id"] == game_id), None)


def tool_by_id(tool_id: str) -> dict | None:
    return next((tool for tool in TOOLS if tool["id"] == tool_id), None)


def activity_title(activity_id: str) -> str:
    """Nombre legible de cualquier actividad, incluida la misión diaria."""
    if activity_id.startswith("daily-"):
        mission_id = activity_id.rsplit("-", 1)[-1]
        mission = mission_by_id(mission_id)
        return f"Misión diaria · {mission['title']}" if mission else "Misión diaria"
    if activity_id.startswith("tool-"):
        tool = tool_by_id(activity_id[5:])
        return tool["title"] if tool else "Herramienta"
    for collection in (MISSIONS, MINIGAMES):
        for item in collection:
            if item["id"] == activity_id:
                return item["title"]
    if activity_id == ARCADE["id"]:
        return ARCADE["title"]
    return activity_id


def unlocked_regions(xp: int) -> list[str]:
    return [region["name"] for region in REGIONS if xp >= region["xp_required"]]
