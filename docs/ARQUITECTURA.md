# Arquitectura de EMOTIA

EMOTIA separa la interfaz, el dominio educativo, la persistencia y las integraciones externas. NiceGUI construye las páginas y los componentes sobre FastAPI. `main.py` decide el backend, inicializa SQLite si hace falta, sirve los archivos estáticos y registra las rutas.

## Capas

`app/config.py` lee `.env` con pydantic-settings y expone dos propiedades clave: `uses_firebase` y `uses_emulators`. Si hay `FIREBASE_PROJECT_ID`, la app usa Firebase; si además existen las variables del emulador, se conecta a `demo-emotia` en local. Sin proyecto, usa SQLite.

`app/firebase_client.py` inicializa el Admin SDK con la cuenta de servicio o con credenciales anónimas del emulador. Crea usuarios con la API REST de Auth (`FIREBASE_WEB_API_KEY`) y expone `health()` para `/healthz`.

`app/storage/__init__.py` es la fachada: `store()` devuelve el módulo activo y `set_backend()` permite forzar `sql` o `firebase` en pruebas. Ambos módulos exponen las mismas funciones: usuarios, estadísticas, actividades, diario, preferencias, chat, historial, exportación y borrado.

`app/models.py` y `app/database.py` definen las tablas SQLAlchemy y el engine que usa `sql_store.py`. `alembic/` versiona ese esquema.

`app/content.py` guarda todo el contenido educativo en diccionarios: seis regiones con umbrales de XP (0, 90, 190, 300, 420 y 560), seis misiones con preguntas y actividad práctica, ocho minijuegos con modos (`radar`, `match`, `steps`, `build`, `breathe`), seis herramientas (`steps`, `breathe`, `fields`), ocho logros y el arcade.

`app/services.py` aplica las reglas del juego sobre el backend activo: nivel cada 100 XP, desbloqueo de regiones, XP idempotente (una actividad solo suma la primera vez), logros por métricas reales, diario, historial y el asistente (`GroqService` con `LocalGuide` como respaldo).

`app/schemas.py` valida registro, acceso, diario y mensajes con Pydantic.

`app/ui/` contiene la interfaz: `theme.py` (shell, barra lateral, CSS versionado por mtime), `pages.py` (todas las pantallas y diálogos), `games.py` (minijuegos y arcade), `tools.py` (herramientas guiadas) y `static/styles.css`.

## Rutas

La app registra 18 rutas públicas más el detalle de región (`/region/{id}`): `/`, `/introduccion`, `/acceso`, `/registro`, `/inicio`, `/mapa`, `/regiones`, `/misiones`, `/minijuegos`, `/biblioteca`, `/diario`, `/historial`, `/asistente`, `/herramientas`, `/logros`, `/perfil`, `/mascota`, `/configuracion`, `/privacidad` y `/ayuda`.

## Flujo de una práctica

1. La interfaz llama a `services.complete_activity(user_id, activity_id, tipo, xp, score)`.
2. El backend activo comprueba si la actividad ya está en `completed_ids`. Si no lo está, suma XP, actualiza el nivel y la guarda.
3. `services.stats()` recalcula nivel, XP del nivel, regiones desbloqueadas y el siguiente umbral.
4. `_sync_achievements()` evalúa los logros y guarda los nuevos.
5. La interfaz muestra la recompensa y refresca el HUD.

## Pruebas y despliegue

`tests/test_services.py` usa un usuario temporal por prueba y comprueba contenido, XP idempotente, logros, diario e historial. El `Dockerfile` construye una imagen lista para Cloud Run, Render, Railway o Fly.io; `firebase.json` y `firestore.rules` configuran el emulador y las reglas del proyecto real. El paso a paso está en [DESPLIEGUE.md](DESPLIEGUE.md).
