# 🎮 EMOTIA — Mundo Interior

EMOTIA es un juego web educativo para practicar inteligencia emocional. Está desarrollado en Python con NiceGUI y guarda el progreso en Firebase (Firestore y Authentication) o en SQLite. Incluye seis regiones narrativas, misiones con preguntas y práctica escrita, ocho minijuegos con mecánicas distintas, seis herramientas guiadas, una biblioteca de emociones, un diario privado, logros y la mascota Bruma.

![Pantalla de inicio de EMOTIA](docs/capturas/07-inicio.png)

🇲🇽 Español

## 📋 Requisitos

Antes de ejecutar el proyecto, asegúrate de tener instalado:

- Python 3.12 o una versión compatible
- Git
- Visual Studio Code (recomendado)

Las dependencias de Python están en `requirements.txt`. Si quieres usar el backend de Firebase en local, también necesitas Node.js y Firebase CLI (`npm install -g firebase-tools`). Si prefieres no instalar nada de Firebase, la app funciona igual con SQLite.

## 📥 Instalación

### Opción 1 — Clonar el repositorio desde VS Code

1. Instala Git y Python en tu computadora.
2. Abre Visual Studio Code.
3. Abre la terminal integrada con `Terminal → New Terminal`.
4. Clona el repositorio:

```bash
git clone https://github.com/Uziel-mh12/EMOTIA.git
```

5. Entra al directorio del proyecto:

```bash
cd EMOTIA
```

6. Crea un entorno virtual e instala las dependencias:

```bash
python -m venv .venv
source .venv/bin/activate      # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

7. Copia la plantilla de configuración:

```bash
cp .env.example .env           # En Windows: copy .env.example .env
```

8. Ejecuta la aplicación:

```bash
python main.py
```

Abre `http://localhost:3000` en el navegador.

### Opción 2 — Descargar el proyecto

1. Abre el repositorio en GitHub.
2. Selecciona **Code**.
3. Selecciona **Download ZIP**.
4. Extrae el archivo ZIP.
5. Abre la carpeta del proyecto en Visual Studio Code.
6. Abre una terminal dentro de la carpeta.
7. Repite los pasos 6 a 8 de la opción anterior.

### Opción 3 — Con el emulador de Firebase

El archivo `.env.example` incluye el bloque del emulador local (`demo-emotia`); descomenta esas cinco líneas en `.env`. En dos terminales:

```bash
firebase emulators:start --only auth,firestore --project demo-emotia
python main.py
```

La app detecta el emulador solo y lo confirma en `http://localhost:3000/healthz`. La consola del emulador queda en `http://localhost:4000`.

Para usar un proyecto real de Firebase, cambia `FIREBASE_PROJECT_ID`, `FIREBASE_WEB_API_KEY` y `FIREBASE_SERVICE_ACCOUNT` en `.env`. El paso a paso está en [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md).

## 🖥️ Compatibilidad

EMOTIA está desarrollado en Python y funciona en cualquier sistema que soporte sus dependencias:

- Windows
- Linux
- macOS

El funcionamiento puede variar según la versión de Python y el sistema operativo. La interfaz es responsive y está pensada para escritorio, tablet y móvil.

## 🎮 Cómo se usa

Al entrar, crea una cuenta o inicia sesión. La barra lateral agrupa la app en tres bloques: **Explorar** (Inicio, Mapa, Misiones, Minijuegos), **Aprender** (Biblioteca, Diario, Asistente, Herramientas) y **Tu viaje** (Logros, Perfil, Mascota). La configuración y la privacidad están al pie.

- **Mapa**: las regiones se desbloquean con XP real (90, 190, 300, 420 y 560). Cada 100 XP sube el nivel.
- **Misiones**: primero un cuestionario con respuestas explicadas y después una actividad escrita; el XP solo se registra al completar ambas.
- **Minijuegos**: ocho mecánicas diferentes. La primera vez que completas uno ganas XP; las repeticiones cuentan como repaso.
- **Herramientas**: pausa consciente, respiración 4–6, hecho/emoción/historia, comunicación asertiva, límites y preparación de conversaciones. Todas funcionan sin IA.
- **Arcade "El vuelo de Bruma"**: mueve a Bruma con las flechas o WASD (o los botones táctiles), recoge las cuatro luces y llega al portal.
- **Diario**: privado por usuario, con emociones, intensidad, situación, reflexión y estrategia. Se puede exportar en JSON y borrar.
- **Asistente**: usa Groq si hay clave y, si no, una guía local. Detecta mensajes de riesgo y deriva a ayuda humana.

Los controles y la explicación de cada pantalla están dentro de la aplicación, en el botón de ayuda y en [docs/MANUAL_DE_USUARIO.md](docs/MANUAL_DE_USUARIO.md).

## 📁 Estructura del proyecto

```
EMOTIA/
│
├── app/
│   ├── config.py            # Variables de entorno y selección de backend
│   ├── firebase_client.py   # Admin SDK, Auth REST y /healthz
│   ├── storage/             # sql_store.py, firebase_store.py y fachada
│   ├── services.py          # XP, niveles, logros, Groq y guía local
│   ├── content.py           # Regiones, misiones, juegos, herramientas, logros
│   ├── schemas.py           # Validación con Pydantic
│   ├── ui/                  # theme.py, pages.py, games.py, tools.py
│   └── static/styles.css    # Tema visual completo
│
├── alembic/                 # Migraciones para el modo SQLite
├── docs/                    # Documentación y capturas
├── tests/                   # Pruebas automáticas
├── .env.example
├── Dockerfile
├── firebase.json
├── firestore.rules
├── main.py
├── requirements.txt
└── README.md
```

## 🧩 Archivos principales

- `main.py` — arranque de NiceGUI, ruta `/healthz`, archivos estáticos y registro de páginas.
- `app/config.py` — lee `.env` y decide si se usa Firebase, el emulador o SQLite.
- `app/firebase_client.py` — inicializa el Admin SDK, crea usuarios con Auth REST y comprueba la conexión.
- `app/storage/` — dos implementaciones con la misma interfaz: `firebase_store.py` y `sql_store.py`.
- `app/services.py` — reglas del juego: XP idempotente, niveles, desbloqueos, logros, diario y asistente.
- `app/content.py` — todo el contenido educativo en diccionarios de Python, separado del código.
- `app/ui/` — páginas, minijuegos, herramientas y tema visual.
- `app/static/styles.css` — colores, tarjetas, animaciones y adaptación a móvil.
- `alembic/` — migraciones versionadas para el modo SQLite.
- `firebase.json` y `firestore.rules` — emulador y reglas que bloquean el acceso directo desde el navegador.
- `Dockerfile` — imagen lista para Cloud Run, Render, Railway o Fly.io.
- `docs/` — por qué del diseño, despliegue, arquitectura, seguridad, pruebas y capturas.

## 🛠️ Tecnologías

- Python 3.12
- NiceGUI 2.x
- SQLAlchemy y Alembic
- Pydantic y pydantic-settings
- Firebase (Firestore y Authentication) con el Admin SDK
- Groq (opcional) y guía local sin IA
- HTML, CSS y JavaScript para el arcade
- Git, GitHub y Visual Studio Code

## 📚 Documentación

- [Por qué EMOTIA](docs/PORQUE_EMOTIA.md) — el porqué del diseño, por qué existe la app, por qué usarla y en qué se diferencia.
- [Despliegue](docs/DESPLIEGUE.md) — Firebase real y publicación en Cloud Run, Render, Railway, Fly.io o Firebase Hosting.
- [Arquitectura](docs/ARQUITECTURA.md) — capas, flujos y decisiones técnicas.
- [Seguridad y privacidad](docs/SEGURIDAD_Y_PRIVACIDAD.md) — qué datos se guardan y cómo se protegen.
- [Manual de usuario](docs/MANUAL_DE_USUARIO.md) — recorrido pantalla por pantalla.
- [Pruebas](docs/PRUEBAS.md) — qué se probó y cómo repetirlo.
- [TODO](TODO.md) — lo entregado y lo que falta antes de un uso público.

## ✅ Pruebas

```bash
.venv/bin/python -m pytest -q
```

Las 17 pruebas cubren el contenido, la idempotencia del XP, los niveles, los logros, el diario y el filtro de seguridad del asistente.

## 🔐 Seguridad y alcance

EMOTIA no es terapia, no diagnostica y no castiga la inactividad. En el modo SQLite las contraseñas se guardan con PBKDF2-HMAC-SHA256; en Firebase Auth las gestiona Google. El diario y las conversaciones pertenecen a cada usuario y las operaciones verifican su `user_id`. El asistente aplica un límite diario y no lee el diario automáticamente. `firestore.rules` deniega el acceso directo del cliente: todo pasa por el servidor.

## 📌 Notas

Se recomienda usar una versión de Python compatible con las dependencias de `requirements.txt`. Si encuentras un problema al instalar o ejecutar, verifica primero que Python y las dependencias quedaron instalados en el entorno virtual activo. Para contribuir, abre un issue o envía un pull request siguiendo [CONTRIBUTING.md](CONTRIBUTING.md); el contenido educativo vive en `app/content.py` y no hace falta tocar la lógica para adaptarlo.

## 📄 Licencia

Distribuido bajo la licencia MIT. Consulta [LICENSE](LICENSE).

---

🇺🇸 English

# 🎮 EMOTIA — Inner World

EMOTIA is an educational web game for practicing emotional intelligence. It is built with Python and NiceGUI and stores progress in Firebase (Firestore and Authentication) or SQLite. It includes six narrative regions, missions with questions and a written activity, eight minigames with different mechanics, six guided tools, an emotion library, a private journal, achievements and the mascot Bruma.

## 📋 Requirements

Before running the project, make sure the following software is installed:

- Python 3.12 or a compatible version
- Git
- Visual Studio Code (recommended)

Python dependencies are listed in `requirements.txt`. The Firebase backend needs Node.js and Firebase CLI (`npm install -g firebase-tools`). SQLite works without any Firebase setup.

## 📥 Installation

### Option 1 — Clone the repository with VS Code

1. Install Git and Python.
2. Open Visual Studio Code.
3. Open the integrated terminal with `Terminal → New Terminal`.
4. Clone the repository:

```bash
git clone https://github.com/Uziel-mh12/EMOTIA.git
```

5. Enter the project directory:

```bash
cd EMOTIA
```

6. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

7. Copy the configuration template:

```bash
cp .env.example .env           # On Windows: copy .env.example .env
```

8. Run the app:

```bash
python main.py
```

Open `http://localhost:3000`.

### Option 2 — Download the project

1. Open the repository on GitHub.
2. Select **Code**.
3. Select **Download ZIP**.
4. Extract the ZIP file.
5. Open the project folder in Visual Studio Code.
6. Open a terminal inside the folder.
7. Repeat steps 6 to 8 from the previous option.

### Option 3 — With the Firebase emulator

`.env.example` includes the local emulator block (`demo-emotia`); uncomment those five lines in `.env`. In two terminals:

```bash
firebase emulators:start --only auth,firestore --project demo-emotia
python main.py
```

The app detects the emulator automatically and confirms it at `http://localhost:3000/healthz`. The emulator UI runs at `http://localhost:4000`. For a real Firebase project, set `FIREBASE_PROJECT_ID`, `FIREBASE_WEB_API_KEY` and `FIREBASE_SERVICE_ACCOUNT` in `.env`; see [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md).

## 🖥️ Compatibility

EMOTIA targets any system that supports its dependencies:

- Windows
- Linux
- macOS

Compatibility may vary with the Python version and operating system. The interface is responsive and works on desktop, tablet and mobile.

## 🎮 How to use it

Create an account or sign in. The sidebar groups the app into **Explore** (Home, Map, Missions, Minigames), **Learn** (Library, Journal, Assistant, Tools) and **Your journey** (Achievements, Profile, Pet). Settings and privacy are at the bottom.

- **Map**: regions unlock with real XP (90, 190, 300, 420 and 560). Every 100 XP raises the level.
- **Missions**: a quiz with explained answers followed by a written activity; XP is only recorded after both.
- **Minigames**: eight different mechanics. The first completion grants XP; replays count as review.
- **Tools**: mindful pause, 4–6 breathing, fact/emotion/story, assertive communication, boundaries and conversation planning. All work without AI.
- **"Bruma's Flight" arcade**: move Bruma with the arrow keys or WASD (or the touch buttons), collect the four lights and reach the portal.
- **Journal**: private per user, with emotions, intensity, situation, reflection and strategy. It can be exported as JSON and deleted.
- **Assistant**: uses Groq when a key is configured, otherwise a local guide. It detects risk messages and points to human help.

Controls and screen explanations are available inside the app, in the help button and in [docs/MANUAL_DE_USUARIO.md](docs/MANUAL_DE_USUARIO.md).

## 📁 Project structure

```
EMOTIA/
│
├── app/
│   ├── config.py            # Environment variables and backend selection
│   ├── firebase_client.py   # Admin SDK, Auth REST and /healthz
│   ├── storage/             # sql_store.py, firebase_store.py and facade
│   ├── services.py          # XP, levels, achievements, Groq and local guide
│   ├── content.py           # Regions, missions, games, tools, achievements
│   ├── schemas.py           # Pydantic validation
│   ├── ui/                  # theme.py, pages.py, games.py, tools.py
│   └── static/styles.css    # Full visual theme
│
├── alembic/                 # SQLite migrations
├── docs/                    # Documentation and screenshots
├── tests/                   # Automated tests
├── .env.example
├── Dockerfile
├── firebase.json
├── firestore.rules
├── main.py
├── requirements.txt
└── README.md
```

## 🧩 Main files

- `main.py` — NiceGUI startup, `/healthz` route, static files and page registration.
- `app/config.py` — reads `.env` and decides between Firebase, the emulator or SQLite.
- `app/firebase_client.py` — initializes the Admin SDK, creates users through Auth REST and checks connectivity.
- `app/storage/` — two implementations behind one interface: `firebase_store.py` and `sql_store.py`.
- `app/services.py` — game rules: idempotent XP, levels, unlocks, achievements, journal and assistant.
- `app/content.py` — all educational content in plain Python dictionaries, separated from logic.
- `app/ui/` — pages, minigames, tools and visual theme.
- `app/static/styles.css` — colors, cards, animations and mobile layout.
- `alembic/` — versioned migrations for SQLite.
- `firebase.json` and `firestore.rules` — emulator setup and rules that block direct browser access.
- `Dockerfile` — image ready for Cloud Run, Render, Railway or Fly.io.
- `docs/` — design rationale, deployment, architecture, security, tests and screenshots.

## 🛠️ Technologies

- Python 3.12
- NiceGUI 2.x
- SQLAlchemy and Alembic
- Pydantic and pydantic-settings
- Firebase (Firestore and Authentication) with the Admin SDK
- Groq (optional) and a local guide without AI
- HTML, CSS and JavaScript for the arcade
- Git, GitHub and Visual Studio Code

## 📚 Documentation

- [Why EMOTIA](docs/PORQUE_EMOTIA.md) — design rationale, why the app exists, why to use it and how it differs.
- [Deployment](docs/DESPLIEGUE.md) — real Firebase and publishing on Cloud Run, Render, Railway, Fly.io or Firebase Hosting.
- [Architecture](docs/ARQUITECTURA.md) — layers, flows and technical decisions.
- [Security and privacy](docs/SEGURIDAD_Y_PRIVACIDAD.md) — what data is stored and how it is protected.
- [User manual](docs/MANUAL_DE_USUARIO.md) — screen-by-screen walkthrough.
- [Tests](docs/PRUEBAS.md) — what was tested and how to repeat it.
- [TODO](TODO.md) — what is delivered and what is pending before public use.

## ✅ Tests

```bash
.venv/bin/python -m pytest -q
```

The 17 tests cover content, idempotent XP, levels, achievements, the journal and the assistant safety filter.

## 🔐 Security and scope

EMOTIA is not therapy, it does not diagnose and it never punishes inactivity. In SQLite mode passwords are stored with PBKDF2-HMAC-SHA256; Firebase Auth manages them in Firebase mode. The journal and conversations belong to each user and every operation checks the `user_id`. The assistant has a daily limit and never reads the journal automatically. `firestore.rules` denies direct client access: everything goes through the server.

## 📌 Notes

Use a Python version compatible with `requirements.txt`. If an installation or runtime issue appears, first verify that Python and all dependencies were installed inside the active virtual environment. To contribute, open an issue or send a pull request following [CONTRIBUTING.md](CONTRIBUTING.md); the educational content lives in `app/content.py`, so it can be adapted without touching the logic.

## 📄 License

Distributed under the MIT License. See [LICENSE](LICENSE).
