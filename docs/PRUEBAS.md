# Pruebas ejecutadas

Última actualización: 10 de diciembre de 2026, con la aplicación conectada al emulador de Firebase (`demo-emotia`).

## Pruebas automáticas

`pytest -q` ejecuta 17 pruebas y termina en verde. Cubren la estructura del contenido (seis regiones, seis misiones con quiz, ocho minijuegos con modos distintos, seis herramientas y ocho logros), la idempotencia del XP (una actividad solo suma XP la primera vez), el cálculo de nivel y desbloqueos, los logros automáticos, el diario (validación, aislamiento por usuario, borrado), el historial y el filtro de mensajes sensibles del asistente, además de la guía local sin clave de IA.

```bash
cd /home/ubuntu/emotia
.venv/bin/python -m pytest -q
# ................. [100%]
```

## Prueba de salud y backend

`GET /healthz` responde `200` con `{"status": "ok", "backend": "firebase", "firebase": {"connected": true, "project": "demo-emotia", "mode": "emulador local"}}`. El emulador atiende Firestore en `127.0.0.1:8080`, Auth en `127.0.0.1:9099` y la UI en `127.0.0.1:4000`.

## Prueba manual en navegador

Con la cuenta `uziel@emotia.dev` se comprobó en la instancia de desarrollo (puerto 3000):

| Flujo | Resultado |
|---|---|
| Registro e inicio de sesión | Crea usuario en Firebase Auth y documento en Firestore; entra a `/inicio`. |
| Radar de señales | Tres escenas con pistas, marcador de aciertos, resultado y guardado (30 XP, tarjeta "Completado · mejor 3"). |
| Puentes de significado | Parejas señal–necesidad con comprobación inmediata. |
| Frases que construyen | Piezas en orden, contador "PIEZAS x/3". |
| Misión con quiz | Dos preguntas con retroalimentación y pantalla de práctica; el botón solo se activa con texto (≥10 caracteres) y compromiso marcado. |
| Herramienta de campos | Cuatro pasos, resumen final y "Registrar práctica" suma XP y marca "Practicada". |
| Respiración 4–6 | Seis ciclos con temporizador real, pantalla "PRÁCTICA COMPLETADA" y botón para registrar. |
| Diario | Emoción, intensidad, reflexión; el registro aparece en "Últimos registros" con opción de borrar. |
| Asistente | Responde con la guía local cuando no hay clave de IA y ofrece una práctica concreta. |
| Arcade "El vuelo de Bruma" | Canvas con Bruma, luces y portal; el teclado y los botones táctiles mueven al personaje, las nubes restan corazones y reinician la posición. |
| CSS | Los cambios de diseño se aplican al recargar gracias al enlace `/styles.css?v=<mtime>`. |

## Pendiente

Falta una matriz visual en móvil, tablet y escritorio, pruebas E2E de WebSocket y una respuesta real de Groq con una clave controlada. No se declara terminada una prueba que no se haya ejecutado.
