# Seguridad y privacidad

EMOTIA trata el diario emocional y las conversaciones como datos privados de cada cuenta. Todas las consultas, actualizaciones y borrados filtran por `user_id`, tanto en Firestore como en SQLite.

## Cuentas

En el modo Firebase, las contraseñas las gestiona Firebase Authentication: la app nunca las almacena. En el modo SQLite se guardan con PBKDF2-HMAC-SHA256, sal aleatoria y 180.000 iteraciones. La sesión usa el almacenamiento firmado de NiceGUI con `SECRET_KEY`, que debe cambiarse fuera de desarrollo (`main.py` se niega a arrancar con la clave por defecto en producción).

## Acceso a datos

`firestore.rules` deniega la lectura y la escritura directa desde el navegador. El cliente web nunca habla con Firestore: todo pasa por el servidor, que usa el Admin SDK con la cuenta de servicio. La cuenta de servicio y las claves se leen de variables de entorno y `.env` está excluido en `.gitignore`, junto con `firebase-service-account.json`.

## Asistente

La clave de Groq permanece en el servidor. El servicio aplica timeout, limita el contexto a los últimos ocho mensajes, impone una cuota diaria (`GROQ_DAILY_LIMIT`) y maneja errores sin exponer detalles internos. Si no hay clave, responde la guía local. Antes de llamar al modelo revisa términos de riesgo (autolesión, violencia, abuso) y responde con una derivación a ayuda humana. No lee el diario automáticamente: solo conoce lo que la persona escribe en el chat.

## Datos que guarda la app

- Cuenta: correo, nombre visible y fecha de creación.
- Progreso: XP, nivel, actividades completadas, colecciones y logros.
- Diario: emociones, intensidad, situación, reflexión y estrategia elegida.
- Actividades: tipo, puntuación, XP y fecha.
- Conversaciones: mensajes del chat con el asistente.

La pantalla de configuración permite exportar los datos y eliminar la cuenta, que borra también el usuario de Firebase Authentication y sus subcolecciones.

## Alcance

EMOTIA no diagnostica, no sustituye terapia y no castiga la inactividad. La detección de términos sensibles es una barrera adicional, no un sistema de moderación profesional. Antes de un uso con menores o institucional hace falta revisión legal, canal de reporte y un protocolo de escalamiento humano, tal como se anota en el [TODO](../TODO.md).
