# BiblioTec · Biblioteca Digital (SSR)

Proyecto Unidad 4 · Desarrollo web SSR · ITGAM.
Registro de libros, usuarios, préstamos y devoluciones con renderizado del lado del servidor
(FastAPI + Jinja2) y PostgreSQL.

## Ejecución local
```bash
pip install -r requirements.txt
# 1) Crear la base en PostgreSQL:  CREATE DATABASE biblioteca_ssr;
# 2) Ajustar la conexión si es necesario (por defecto postgres:postgres@localhost:5432):
export DATABASE_URL="postgresql+psycopg2://usuario:clave@localhost:5432/biblioteca_ssr"
python seed.py            # opcional: datos de ejemplo
uvicorn app.main:app --reload
```
Abrir http://127.0.0.1:8000. Las tablas se crean solas al iniciar (`schema.sql` es la referencia).
En Windows (PowerShell) usa `$env:DATABASE_URL="..."` en lugar de `export`.

## Pruebas
```bash
pip install pytest httpx
python -m pytest -q tests
```

## Publicación (Render)
1. Subir la carpeta a un repositorio de GitHub.
2. En Render: New → Blueprint → seleccionar el repositorio (usa `render.yaml`, crea web service + PostgreSQL).
3. Al terminar el despliegue, Render entrega la URL pública.
