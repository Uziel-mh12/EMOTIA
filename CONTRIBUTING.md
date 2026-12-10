# Cómo contribuir a EMOTIA

Gracias por querer mejorar el proyecto. Cualquier persona puede abrir un issue o enviar un pull request.

## Preparar el entorno

```bash
git clone https://github.com/Uziel-mh12/EMOTIA.git
cd EMOTIA
python -m venv .venv
source .venv/bin/activate      # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Antes de enviar un cambio

1. Ejecuta las pruebas: `.venv/bin/python -m pytest -q` (deben pasar las 17).
2. Si cambias contenido educativo, edita `app/content.py` y ajusta las pruebas de `tests/test_services.py` si hace falta.
3. Si cambias la interfaz, revisa las páginas afectadas en el navegador a 893 px y en móvil.
4. Escribe mensajes de commit claros, en presente: `Añade minijuego de límites` o `Corrige el marcador del radar`.

## Pull requests

Describe qué problema resuelve el cambio y cómo lo probaste. Si toca la base de datos, indica si necesita migración de Alembic. Si toca el asistente, explica cómo afecta a la seguridad y a la privacidad.

## Ideas de contribución

- Traducir la interfaz y el contenido al inglés.
- Añadir minijuegos o misiones nuevas en `app/content.py`.
- Mejorar la accesibilidad (foco, contraste, lectores de pantalla).
- Escribir pruebas E2E con Playwright o NiceGUI Testing.
- Adaptar el diseño a una institución educativa concreta.
