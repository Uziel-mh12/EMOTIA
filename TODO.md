# TODO — EMOTIA

## Entregado en esta versión

### Juego y funcionalidades
- [x] Ocho minijuegos con mecánicas realmente distintas: radar de señales (3 escenas con pistas y emoción), puentes de significado (parejas señal–necesidad), laboratorio de perspectiva (hecho/emoción/interpretación), sala de acuerdos (orden de pasos), frases que construyen (piezas en orden), ventana de otra persona (respuestas que acompañan), guardián del umbral (límite claro) y kit para volver (respiración + ancla). Cada uno guarda su mejor marca y su XP.
- [x] Las misiones ya no se completan con un clic: incluyen un quiz con retroalimentación y una actividad práctica que exige escribir (≥10 caracteres) y marcar el compromiso antes de guardar.
- [x] Las herramientas guían de verdad: pasos con temporizador, respiración 4–6 con ciclos reales y campos de escritura con resumen final; todas registran XP y pasan a "Practicada".
- [x] El arcade "El vuelo de Bruma" es una exploración libre independiente (canvas, movimiento con teclado o botones táctiles, colisiones y portal), separada de los minijuegos de práctica.
- [x] Regiones con desbloqueo por XP (0/90/190/300/420/560), ocho logros automáticos, nivel y anillo de progreso.
- [x] Diario privado con emociones, intensidad, situación, reflexión, estrategia, exportación JSON y borrado.
- [x] Asistente con Groq (si hay clave) o guía local sin IA, aviso de seguridad, cuota diaria y borrado de conversación.

### Diseño
- [x] Tema completo en `app/static/styles.css` (azul noche, morado y turquesa), servido como enlace versionado por mtime para que los cambios se vean al recargar.
- [x] Correcciones: anillo de nivel visible, tarjetas con contenido estirado y botones alineados, barra lateral con scroll, diálogos opacos, tarjetas de minijuego con vista previa del modo, botones de emoción y campos alineados, misión con textarea y checkbox en fila.

### Firebase
- [x] Emulador de Firebase (Firestore, Auth y UI) configurado en `firebase.json`, `.firebaserc` y `firestore.rules`.
- [x] La app se conecta al emulador con `FIREBASE_*` en `.env`; `firebase_store.py` implementa usuarios, progreso, diario, actividades y chat.
- [x] Backend SQLite alternativo y migración Alembic `20261210_0003`.
- [x] Guía de paso a paso en `docs/DESPLIEGUE.md` para pasar a un proyecto Firebase real y publicar en Cloud Run, Render, Railway, Fly.io o Firebase Hosting.

### Pruebas
- [x] `tests/test_services.py` reescrito: 17 pruebas de contenido, XP idempotente, logros, diario e historial (`pytest -q` en verde).
- [x] Prueba manual en navegador: registro, radar completo, parejas, piezas, misión con quiz y práctica, diario, asistente con guía local, herramientas (respiración completa y campos) y arcade.

## Pendientes antes de uso con menores o despliegue público

- [ ] Crear el proyecto Firebase real y completar `FIREBASE_PROJECT_ID`, `FIREBASE_CREDENTIALS` y las claves del cliente (ver `docs/DESPLIEGUE.md`).
- [ ] Sustituir el login por un proveedor verificado (correo con verificación o Google) y limitar intentos de acceso.
- [ ] Configurar una clave de Groq propia con límite de gasto; sin clave funciona la guía local.
- [ ] Pruebas E2E de WebSocket y visuales en móvil, tablet y escritorio.
- [ ] Revisión legal y de protección infantil, canal de reporte, escalamiento humano y política de incidentes antes de un uso institucional.
