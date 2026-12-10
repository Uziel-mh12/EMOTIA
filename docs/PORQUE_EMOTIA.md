# Por qué EMOTIA

![Pantalla de inicio de EMOTIA](capturas/07-inicio.png)

## Qué es

EMOTIA es una aplicación web para practicar inteligencia emocional jugando. Tiene seis regiones narrativas, misiones con preguntas y una actividad escrita, ocho minijuegos con reglas distintas, seis herramientas de regulación, una biblioteca de emociones, un diario privado, logros y una mascota llamada Bruma. Está hecha con Python y NiceGUI, y guarda los datos en Firebase (Firestore y Authentication) o en SQLite.

## Por qué existe esta aplicación

Casi todo el material de educación emocional se queda en la teoría: artículos, videos y listas de consejos que se leen una vez y no se practican. Las apps de bienestar suelen resolver el problema con frases bonitas y recordatorios, sin pedir nada a cambio al usuario. EMOTIA nace de la idea opuesta: una habilidad socioemocional se aprende haciendo, equivocándose y repitiendo en un entorno seguro.

La app está pensada para adolescentes y adultos jóvenes que quieren entender lo que sienten sin sentirse evaluados. Por eso el tono no es clínico ni motivacional. Las pantallas hablan de "tu siguiente paso posible", no de "tu mejor versión". No hay rachas que castiguen la inactividad ni emociones negativas que resten puntos. El objetivo es que la persona practique un minuto y vuelva cuando quiera.

EMOTIA tampoco pretende sustituir a un terapeuta. Es una herramienta educativa: enseña vocabulario emocional, separa hechos de interpretaciones, entrena frases asertivas y ofrece pausas guiadas. Cuando detecta riesgo, el asistente deriva a ayuda humana.

## Por qué está diseñada así

**Mapa antes que menú.** El progreso se representa como un mundo con regiones que se abren con práctica. Un menú de funciones dice "elige una opción"; un mapa dice "hay un camino y puedes avanzar". Las regiones tienen guías con nombre (Luma, Nilo, Vera) y una historia breve, para que el aprendizaje tenga contexto narrativo y no se sienta como un curso.

**Ocho minijuegos, ocho mecánicas.** Repetir el mismo arcade con otro título no enseña nada. Cada juego entrena una habilidad concreta y tiene reglas propias: identificar emociones en escenas con pistas, unir señales con necesidades, ordenar los pasos de un conflicto, armar una frase asertiva por piezas, elegir respuestas que acompañan o construir un límite claro. La variedad obliga a pensar de formas distintas y evita el piloto automático.

**Las misiones piden práctica, no un clic.** Cada misión abre un cuestionario con respuestas explicadas y después una actividad en la que la persona escribe su propia frase. El botón de guardar solo se activa con texto suficiente y con un compromiso marcado. Así el XP representa algo hecho, no algo visto.

**Las herramientas guían de verdad.** Una tarjeta que dice "respiración 4–6" tiene que respirar contigo: seis ciclos con temporizador, una inhalación de cuatro segundos y una exhalación de seis. Las demás herramientas funcionan igual, con pasos cronometrados o campos que se completan antes de registrar la práctica. Ninguna depende de la IA para funcionar.

**El asistente tiene límites claros.** Si hay una clave de Groq, responde con un modelo; si no, usa una guía local basada en la biblioteca. En ambos casos avisa que no es terapia, aplica un límite diario y no lee el diario automáticamente. La privacidad no es una promesa de marketing: el diario vive en la cuenta y solo lo ve su dueño.

**Diseño visual con intención.** El azul noche, el morado y el turquesa buscan un ambiente tranquilo y nocturno, lejos del blanco clínico de las apps de salud. Las tarjetas profundas separan la información sin ruido, el texto tiene tamaños legibles en móvil y el movimiento se reduce cuando el sistema lo pide. La barra lateral mantiene siempre visible el contexto (nivel, XP y ruta), y cada tarjeta de minijuego muestra su modo antes de abrirse, para que nadie entre a ciegas.

## Por qué usarla

Sirve para practicar diez minutos al día sin instalar nada: se abre en el navegador, se elige una misión o una herramienta y se cierra. Funciona sin conexión a servicios de IA, guarda el progreso en la nube y permite exportar el diario en JSON. Para docentes y equipos de orientación, el contenido está separado del código en `app/content.py`, así que se pueden adaptar las escenas, las preguntas y las herramientas sin tocar la lógica.

## Por qué es mejor que las alternativas típicas

Frente a una app de meditación, EMOTIA no se limita a relajar: enseña a nombrar, interpretar y comunicar. Frente a un curso en video, obliga a producir algo propio en cada misión. Frente a un chatbot genérico, tiene un currículo, progreso y reglas de seguridad. Frente a una hoja de ejercicios, es interactiva, guarda el historial y funciona en el móvil.

| Criterio | App de bienestar típica | Curso en video | EMOTIA |
| --- | --- | --- | --- |
| Práctica activa | Baja | Baja | Alta: quiz, escritura y juegos |
| Progreso medible | Rachas | Poco | XP por actividad real y logros |
| Variedad de mecánicas | Una | Ninguna | Ocho minijuegos distintos |
| Privacidad del diario | Variable | No aplica | Por usuario, exportable y borrable |
| Funciona sin IA | No siempre | Sí | Sí: guía local y herramientas |
| Código abierto y adaptable | Rara vez | No | Sí: contenido separado y pruebas |

## Cómo encaja Firebase

La aplicación elige el backend al arrancar. Con el emulador local (`demo-emotia`) no hace falta cuenta de Google y todo se guarda en Firestore y Auth en la propia máquina. Con un proyecto real, las mismas funciones usan la cuenta de servicio y `FIREBASE_WEB_API_KEY`. Si no hay Firebase, el modo SQLite permite correr todo en un solo archivo. `/healthz` informa en todo momento qué backend está activo y si responde.

La guía para crear el proyecto real y publicar la app está en [DESPLIEGUE.md](DESPLIEGUE.md).
