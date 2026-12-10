# Publicar EMOTIA en internet

Esta guía tiene tres partes:

1. **El servidor Firebase que ya tienes** (emulador local, para desarrollar sin cuenta de Google).
2. **Crear el Firebase real** y conectar la app a él.
3. **Publicar la app en internet** (Cloud Run con Docker y alternativas).

EMOTIA es una app **Python + NiceGUI**: necesita un servidor que ejecute Python y mantenga conexiones WebSocket. Por eso no puede vivir en un hosting estático como GitHub Pages; sí en Cloud Run, Render, Railway o Fly.io, que ejecutan contenedores.

---

## 1. Lo que ya está funcionando

En el proyecto hay un **servidor Firebase local** (Firebase Emulator Suite) con Firestore y Authentication:

| Servicio | Dirección |
| --- | --- |
| Firestore | `127.0.0.1:8080` |
| Authentication | `127.0.0.1:9099` |
| Panel de la consola del emulador | `http://127.0.0.1:4000` |

Se arranca con:

```bash
firebase emulators:start --only auth,firestore --project demo-emotia
```

El archivo `.env` ya apunta a él (`FIRESTORE_EMULATOR_HOST` y `FIREBASE_AUTH_EMULATOR_HOST`). La app lo detecta y muestra en el perfil «Firebase · emulador local». Los datos se pierden al cerrar el emulador: es un entorno de pruebas, no producción.

Archivos de configuración de Firebase incluidos:

- `firebase.json`: emuladores y reglas.
- `firestore.rules`: **deniega todo acceso directo desde el navegador**; solo el servidor (con la cuenta de servicio) puede leer y escribir.
- `firestore.indexes.json`: índices (vacío por ahora).
- `.firebaserc`: proyecto por defecto (`demo-emotia`).

---

## 2. Crear el Firebase real y conectar la app

### 2.1 Crear el proyecto

1. Entra en <https://console.firebase.google.com> y pulsa **Crear proyecto**.
2. Ponle un nombre, por ejemplo `emotia-prod`, y termina el asistente. Anota el **ID del proyecto** (puede llevar sufijos, tipo `emotia-prod-1a2b3`).

### 2.2 Activar Firestore

1. Menú **Compilación → Firestore Database → Crear base de datos**.
2. Elige una ubicación cercana a tus usuarios (por ejemplo `us-central1` o `europe-west1`; no se puede cambiar después).
3. Empieza en **modo producción** (las reglas del proyecto ya bloquean el acceso directo; el servidor usa la cuenta de servicio y no depende de ellas).

### 2.3 Activar el inicio de sesión por correo

1. Menú **Compilación → Authentication → Comenzar**.
2. En **Método de acceso**, activa **Correo electrónico/Contraseña**.
3. (Opcional) En **Plantillas**, personaliza el correo de restablecimiento de contraseña.

### 2.4 Descargar la cuenta de servicio

1. **Configuración del proyecto** (rueda dentada) **→ Cuentas de servicio**.
2. Pulsa **Generar nueva clave privada** y guarda el JSON, por ejemplo como `firebase-service-account.json` en la raíz del proyecto.
3. **No lo subas a Git ni lo compartas**: da control total sobre la base de datos. El `.gitignore` ya lo excluye.

### 2.5 Apuntar la app al proyecto real

Edita `.env`:

```env
FIREBASE_PROJECT_ID=emotia-prod
FIREBASE_WEB_API_KEY=AIza...            # Configuración del proyecto → tus apps web → Web API Key
FIREBASE_SERVICE_ACCOUNT=./firebase-service-account.json
FIRESTORE_EMULATOR_HOST=
FIREBASE_AUTH_EMULATOR_HOST=
SECRET_KEY=una-cadena-larga-y-aleatoria
ENVIRONMENT=production
```

> `FIREBASE_WEB_API_KEY` no es un secreto: es la clave pública que usa Firebase Auth desde el cliente. La seguridad real la dan las reglas y la cuenta de servicio.

### 2.6 Subir las reglas (opcional pero recomendado)

```bash
firebase deploy --only firestore:rules --project emotia-prod
```

### 2.7 Comprobar

```bash
python main.py
```

Abre la app, crea una cuenta y revisa:

- `/healthz` debe devolver `"backend": "firebase"` y `"mode": "Cloud Firestore"`.
- En la consola de Firebase, Firestore muestra `users/{uid}` y `progress/{uid}`.

Si algo falla, revisa que el JSON de la cuenta de servicio corresponda a ese proyecto y que Firestore esté creado.

---

## 3. Publicar la app en internet

### Opción A — Google Cloud Run (recomendada para Firebase)

Cloud Run ejecuta el `Dockerfile` que ya incluye el proyecto y escala a cero cuando no hay visitas. Soporta WebSockets, que NiceGUI necesita.

**Requisitos:** una cuenta de Google Cloud con facturación activada (hay capa gratuita mensual) y el CLI `gcloud`.

```bash
# 1. Instalar e iniciar sesión
gcloud auth login
gcloud config set project emotia-prod

# 2. Habilitar los servicios necesarios (una sola vez)
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

# 3. Construir la imagen en la nube y desplegarla
gcloud run deploy emotia \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 1 \
  --session-affinity \
  --set-env-vars "ENVIRONMENT=production,FIREBASE_PROJECT_ID=emotia-prod,FIREBASE_WEB_API_KEY=AIza...,FIREBASE_SERVICE_ACCOUNT=/secrets/service-account.json,GROQ_MODEL=llama-3.3-70b-versatile"
```

Notas importantes:

- **`--max-instances 1`**: con varias instancias, cada WebSocket vive en una instancia y las sesiones pueden rebotar. `--session-affinity` ayuda, pero para empezar una sola instancia es lo más simple.
- **`--port 8080`**: Cloud Run inyecta la variable `PORT`; el `Dockerfile` ya la respeta. Usa 8080 porque 3000 no es el puerto por defecto del servicio.
- La cuenta de servicio JSON **no debe ir dentro de la imagen**. Súbela como secreto:

```bash
# Guarda el JSON en Secret Manager
gcloud secrets create firebase-sa --data-file=firebase-service-account.json

# Da permiso a la cuenta de servicio de Cloud Run para leerlo
PROJECT_NUMBER=$(gcloud projects describe emotia-prod --format='value(projectNumber)')
gcloud secrets add-iam-policy-binding firebase-sa \
  --member="serviceAccount:${PROJECT_NUMBER}-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

Y monta el secreto al desplegar:

```bash
gcloud run deploy emotia \
  --source . --region us-central1 --allow-unauthenticated --port 8080 \
  --max-instances 1 --session-affinity \
  --set-secrets "/secrets/service-account.json=firebase-sa:latest" \
  --set-env-vars "ENVIRONMENT=production,FIREBASE_PROJECT_ID=emotia-prod,FIREBASE_WEB_API_KEY=AIza...,FIREBASE_SERVICE_ACCOUNT=/secrets/service-account.json"
```

> `FIREBASE_SERVICE_ACCOUNT` acepta una **ruta** a un archivo o el **JSON completo** en la variable. En Cloud Run también puedes pasar el JSON como secreto de entorno, pero montarlo como archivo evita problemas de comillas.

- Si usas Groq, guarda la clave igual: `gcloud secrets create groq-key --data-file=-` y `--set-secrets "GROQ_API_KEY=groq-key:latest"`.

Al terminar, `gcloud run deploy` imprime una URL `https://emotia-xxxxx-uc.a.run.app`. Esa es tu app pública, con HTTPS.

**Dominio propio:** en Cloud Run → tu servicio → **Gestionar dominios personalizados → Asignar dominio**, y apunta el DNS que te indique.

**Firebase Hosting como puerta de entrada (opcional):** si quieres `tudominio.com` gestionado desde Firebase, añade al `firebase.json` una reescritura a Cloud Run:

```json
{
  "hosting": {
    "public": "public",
    "rewrites": [{ "source": "**", "run": { "serviceId": "emotia", "region": "us-central1" } }]
  }
}
```

Requiere el plan Blaze y una carpeta `public/` con un `index.html` cualquiera.

### Opción B — Render

1. Sube el proyecto a GitHub (sin `.env` ni el JSON de la cuenta de servicio).
2. En <https://render.com> crea un **Web Service** desde el repositorio.
3. Render detecta el `Dockerfile`. Asegúrate de que el **puerto** sea `PORT` (Render la define; el `Dockerfile` ya la usa).
4. En **Environment**, añade las mismas variables del `.env`. Para la cuenta de servicio, crea un **Secret File** en `/etc/secrets/service-account.json` y usa `FIREBASE_SERVICE_ACCOUNT=/etc/secrets/service-account.json`.
5. Plan gratuito: el servicio se duerme tras un rato sin visitas (el primer acceso tarda unos segundos).

### Opción C — Railway

1. En <https://railway.app> crea un proyecto desde el repositorio de GitHub; Railway usa el `Dockerfile`.
2. Añade las variables en **Variables** y sube el JSON como **Raw Editor** de la variable `FIREBASE_SERVICE_ACCOUNT` (el JSON completo entre comillas).
3. Genera un dominio en **Settings → Networking**.

### Opción D — Fly.io

```bash
fly launch            # detecta el Dockerfile
fly secrets set FIREBASE_SERVICE_ACCOUNT="$(cat firebase-service-account.json)" \
  FIREBASE_PROJECT_ID=emotia-prod FIREBASE_WEB_API_KEY=AIza... SECRET_KEY=... ENVIRONMENT=production
fly deploy
```

Configura `internal_port = 3000` en `fly.toml` (o el que uses) para que coincida con `PORT`.

---

## 4. Lista de comprobación antes de publicar

- [ ] `SECRET_KEY` larga y aleatoria (por ejemplo `python -c "import secrets; print(secrets.token_urlsafe(48))"`).
- [ ] `ENVIRONMENT=production`.
- [ ] `.env`, `firebase-service-account.json` y `emotia.db` fuera de Git.
- [ ] Reglas de Firestore desplegadas.
- [ ] Un solo proveedor de datos: o Firebase o SQLite, no ambos a medias.
- [ ] `GROQ_API_KEY` como secreto del proveedor, nunca en el repositorio.
- [ ] HTTPS activo (Cloud Run, Render y Fly lo dan automáticamente).
- [ ] Probar registro, cierre de sesión, una misión, un minijuego, el diario y el asistente en la URL pública.
- [ ] Revisar el aviso de privacidad y que el texto dice la verdad: el diario es privado, el asistente no es un terapeuta y las herramientas funcionan sin IA.
- [ ] Copias de seguridad: en Firestore, **Configuración → Copias de seguridad** (plan Blaze) o exportaciones programadas con `gcloud firestore export`.

## 5. Costes orientativos

- **Cloud Run**: capa gratuita mensual; con poco tráfico y `--min-instances 0` suele costar céntimos o nada.
- **Firestore**: capa gratuita de 50.000 lecturas y 20.000 escrituras al día; suficiente para un piloto.
- **Render**: plan gratuito con suspensiones; el plan de pago evita el arranque en frío.
- **Groq**: según el plan de la API; sin clave, el asistente funciona en modo guía local.

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| `/healthz` dice `sqlite` | `FIREBASE_PROJECT_ID` vacío o `.env` no cargado | Revisa la variable en el entorno del servidor |
| «No se pudo inicializar Firebase» | JSON inválido, ruta incorrecta o permisos | Comprueba `FIREBASE_SERVICE_ACCOUNT` y que el JSON sea del mismo proyecto |
| La página carga pero los botones no responden | WebSocket bloqueado por el proxy | Usa Cloud Run/Render directamente, sin un proxy que corte WebSockets |
| Las sesiones se pierden | Varias instancias sin afinidad | `--max-instances 1` o `--session-affinity` |
| Error 503 al arrancar en Cloud Run | El puerto no coincide con `PORT` | El `Dockerfile` ya usa `PORT`; no la fijes a 3000 en el despliegue |
