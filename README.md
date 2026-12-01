# FitAnalytics AI · Backend

API de **FastAPI, SQLAlchemy y PostgreSQL** para cuentas, entrenamientos, indicadores, metas y administración. El análisis ajusta una regresión lineal con al menos cuatro semanas del mismo ejercicio y número de repeticiones. Si supera las validaciones, estima la carga de la semana siguiente. La meta se muestra por separado.

[Aplicación](https://gym-frontend-beta-eight.vercel.app/) · [Swagger](https://gym-ai-backend-2ne5.onrender.com/docs) · [Estado de la API](https://gym-ai-backend-2ne5.onrender.com/health) · [Frontend](https://github.com/Maxi-ING/Gym-Frontend)

## Acceso de prueba

Abre la [aplicación publicada](https://gym-frontend-beta-eight.vercel.app/) y selecciona **Iniciar sesión**. Estas cuentas de exposición usan la API de producción y guardan los datos en PostgreSQL.

| Usuario   | Correo electrónico                   | Rol           | Contraseña                 | Módulos con acceso                                                               |
| --------- | ------------------------------------ | ------------- | -------------------------- | -------------------------------------------------------------------------------- |
| Alexander | `expo-fit-20261201-278f@example.com` | Socio         | Archivo privado del equipo | Inicio y progreso, Entrenamiento, Análisis y metas, Perfil y Configuración       |
| Maximo    | `expo-maximo-6ad770@example.com`     | Administrador | Archivo privado del equipo | Resumen, Usuarios, Gestión de entrenamientos, Ejercicios, Perfil y Configuración |

Alexander tiene un perfil completo, entrenamientos de ocho semanas y metas de ejemplo. Maximo puede consultar su ficha y su historial desde **Usuarios**. Las contraseñas se entregan al equipo en privado.

**Explorar demo** y **Explorar demo de administrador** abren modos separados con datos ficticios que se reinician al recargar.

## Ejecutar localmente

Requiere **Python 3.12** y **PostgreSQL**. Docker es opcional.

```bash
git clone https://github.com/Maxi-ING/GymAI-Backend.git
cd GymAI-Backend
python -m venv .venv
```

Activa el entorno con `.\.venv\Scripts\Activate.ps1` en PowerShell o `source .venv/bin/activate` en Linux/macOS. Copia [`.env.example`](.env.example) a `.env` y genera un valor para `JWT_SECRET` con:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

```bash
python -m pip install -r requirements.txt
docker compose up -d --wait
alembic upgrade head
python -m app.cli seed-catalog
uvicorn app.main:app --reload
```

Si ya tienes PostgreSQL, omite Docker y ajusta `DATABASE_URL`. Verifica [Swagger local](http://localhost:8000/docs) o [la conexión](http://localhost:8000/health). Para crear un administrador local, ejecuta `python -m app.cli create-admin --nombre "Administrador" --correo "admin@example.com"`. La CLI pide la contraseña.

## Variables de entorno

| Variable | Valor local o dónde consultarlo |
| --- | --- |
| `DATABASE_URL` | Docker local: `postgresql+psycopg://gym:gym_local@localhost:5432/gym`. En producción: **Supabase → Gym App → Connect → Session pooler** (5432, `sslmode=require`). Se guarda en **Render → Environment**. |
| `JWT_SECRET` | Genera uno para tu `.env`. El valor del servicio está en **Render → Environment**. |
| `CORS_ORIGINS` | Local: `["http://localhost:5173","http://localhost:4173"]`. Render: `["https://gym-frontend-beta-eight.vercel.app"]`. |
| `ENVIRONMENT` | `development` local y `production` en Render. |
| `TOKEN_MINUTES`, `AUTH_RATE_LIMIT` | Valores por defecto: `60` y `true`. |
| `PYTHON_VERSION` | `3.12.14` en [`render.yaml`](render.yaml). Render inyecta `PORT` al arrancar. |
| `ADMIN_NOMBRE`, `ADMIN_CORREO`, `ADMIN_CLAVE` | Opcionales para `create-admin --from-env`. Se configuran en `.env.admin` local o en el entorno donde se ejecuta la CLI. |
| `TEST_DATABASE_URL` | Solo para integración. Debe apuntar a una base de prueba separada cuyo nombre termine en `_test`. |

Render ejecuta la API desde `main`. Supabase aloja el esquema `gym_app`. Las credenciales de PostgreSQL y el secreto JWT se consultan en el entorno autorizado del servicio.

## Verificación y documentación

```bash
python -m pip install -r requirements-dev.txt
ruff check app migrations tests scripts
pytest -q
```

Para las pruebas de integración, aplica las migraciones en la base de pruebas indicada. GitHub Actions verifica también el recorrido con React y PostgreSQL.

[Contrato API](docs/api-contract.md) · [Base de datos](docs/base-datos.md) · [Despliegue](docs/despliegue.md) · [Convenciones](docs/convenciones.md) · [Ejemplo del análisis semanal](docs/demostracion-prediccion.md)
