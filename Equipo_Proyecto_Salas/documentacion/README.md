# Reservas de salas

## Descripción

Este proyecto es una aplicación web para organizar reservas de salas. Permite registrar personas, ver las salas disponibles para una fecha, hacer una reserva, consultar las reservas del día y cancelar una reserva futura. También muestra un resumen de la ocupación de las salas.

## Tecnologías utilizadas

- Python
- Flask
- Flask-SQLAlchemy
- MySQL
- PyMySQL
- HTML
- CSS
- JavaScript
- python-dotenv
- pytest

Las versiones de las librerías de Python están indicadas en `requirements.txt`.

## Archivos del proyecto


.
├── app.py
├── models.py
├── requirements.txt
├── .env.example
├── .gitignore
├── sql/
│   └── salas.sql
├── static/
│   ├── app.js
│   └── styles.css
├── templates/
│   └── index.html
└── tests/
    └── test_app.py


- `app.py`: contiene las rutas de la aplicación y las validaciones.
- `models.py`: define las tablas y sus relaciones.
- `sql/salas.sql`: crea la base de datos, las tablas y los datos de ejemplo.
- `templates/index.html`: contiene la página principal.
- `static/app.js`: maneja las acciones de la página y las peticiones a la API.
- `static/styles.css`: contiene los estilos.
- `tests/test_app.py`: contiene las pruebas automatizadas.
- `.env.example`: muestra las variables necesarias para conectar con MySQL.

## Lo que se necesita

Antes de ejecutar el proyecto, hay que tener instalado:

- Python
- MySQL Server
- pip

También se necesita una cuenta de MySQL con permiso para crear la base de datos y sus tablas.

## Instalación

Abre una terminal en la carpeta del proyecto y crea un entorno virtual.

En Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

En macOS o Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Después instala las librerías:

```bash
pip install -r requirements.txt
```

## Configurar MySQL

Primero inicia MySQL. Luego, desde la carpeta principal del proyecto, ejecuta el archivo SQL:

```bash
mysql -u root -p < sql/salas.sql
```

El script crea la base de datos `fullstack_salas` y las tablas `personas`, `recursos` y `reservas`. También inserta cuatro salas de ejemplo y una persona de ejemplo.

Ahora crea un archivo llamado `.env` en la carpeta principal. Puedes copiar el contenido de `.env.example` y cambiar los datos para que coincidan con tu instalación de MySQL:

```env
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=fullstack_salas
```

Escribe tu usuario y contraseña local de MySQL en ese archivo. Si tu servidor usa otros datos de conexión, actualiza también el host o el puerto. El archivo `.env` contiene datos de conexión y no se debe subir con contraseñas reales.

## Ejecutar la aplicación

Con MySQL iniciado, la base de datos creada y el archivo `.env` configurado, ejecuta:

```bash
python app.py
```

Después abre en el navegador:

```text
http://127.0.0.1:5000/
```

## Cómo usarla

1. Selecciona la fecha y la sala para revisar los horarios disponibles.
2. Si la persona todavía no está registrada, agrega su nombre y correo.
3. Selecciona la persona, la sala, la fecha y la hora.
4. Escribe el motivo de la reserva y envía el formulario.
5. Revisa las reservas del día en la lista.
6. Si necesitas cancelar una reserva futura, utiliza la opción de cancelar.
7. Consulta el resumen para ver cuántas reservas hay y el porcentaje de ocupación.

## Reglas de las reservas

- Cada reserva dura 60 minutos.
- Se puede seleccionar una hora de inicio entre las 08:00 y las 16:00. El último bloque termina a las 17:00.
- La fecha no puede estar en el pasado ni superar los próximos 30 días.
- Para el día actual, no se pueden elegir horas que ya pasaron.
- La hora debe estar en punto.
- El motivo debe tener entre 5 y 200 caracteres.
- El correo electrónico de una persona no se puede repetir. Se guarda en minúsculas.
- El nombre de una sala no se puede repetir.
- Una misma sala no puede tener dos reservas que comiencen a la misma hora.
- Una persona tampoco puede tener dos reservas que comiencen a la misma hora, aunque sean en salas diferentes.
- Solo se pueden cancelar reservas futuras.

## Base de datos

El diagrama de la base de datos se encuentra en `diagrama_datos.png`.

### Tabla `personas`

| Campo | Tipo | Restricción |
|---|---|---|
| `id` | INT | Clave primaria, AUTO_INCREMENT |
| `nombre` | VARCHAR(80) | NOT NULL |
| `email` | VARCHAR(120) | NOT NULL, UNIQUE |

### Tabla `recursos`

| Campo | Tipo | Restricción |
|---|---|---|
| `id` | INT | Clave primaria, AUTO_INCREMENT |
| `nombre` | VARCHAR(80) | NOT NULL, UNIQUE |
| `categoria` | VARCHAR(60) | NOT NULL |

### Tabla `reservas`

| Campo | Tipo | Restricción |
|---|---|---|
| `id` | INT | Clave primaria, AUTO_INCREMENT |
| `persona_id` | INT | Clave foránea a `personas.id`, NOT NULL |
| `recurso_id` | INT | Clave foránea a `recursos.id`, NOT NULL |
| `inicio` | DATETIME | NOT NULL |
| `motivo` | VARCHAR(200) | NOT NULL |

Cada reserva está relacionada con una persona y una sala. Una persona puede tener varias reservas y una sala puede aparecer en varias reservas.

La tabla `reservas` también tiene estas restricciones:

- `UNIQUE (recurso_id, inicio)`: evita reservar la misma sala a la misma hora.
- `UNIQUE (persona_id, inicio)`: evita que una persona tenga dos reservas a la misma hora.

## Rutas de la API

| Método | Ruta | Para qué sirve |
|---|---|---|
| GET | `/api/personas` | Muestra las personas registradas. |
| POST | `/api/personas` | Registra una persona. |
| GET | `/api/recursos` | Muestra las salas. |
| GET | `/api/disponibilidad?fecha=YYYY-MM-DD&recurso_id=ID` | Consulta los horarios de una sala. |
| GET | `/api/reservas?fecha=YYYY-MM-DD` | Muestra las reservas de una fecha. |
| POST | `/api/reservas` | Registra una reserva. |
| DELETE | `/api/reservas/<id>` | Cancela una reserva futura. |
| GET | `/api/resumen?fecha=YYYY-MM-DD` | Muestra el resumen de reservas y ocupación. |

Las rutas que reciben datos para crear una persona o una reserva esperan información en formato JSON. Para registrar una persona se envían `nombre` y `email`. Para registrar una reserva se envían `persona_id`, `recurso_id`, `fecha`, `hora` y `motivo`.

## Ejecutar las pruebas

Las pruebas están en `tests/test_app.py`. Para ejecutarlas, activa el entorno virtual y usa:

```bash
pytest -q
```

Las pruebas trabajan con una base de datos SQLite en memoria, por lo que no utilizan la base de datos MySQL de la aplicación.

Se prueban, entre otras cosas, el registro de personas, la creación de reservas, los correos repetidos, los horarios y fechas permitidos, los conflictos de reservas, la disponibilidad, la cancelación y el resumen diario.

## Limitaciones

La aplicación no tiene inicio de sesión ni diferentes tipos de usuario. Tampoco tiene manera de editar o borrar usuarios, editar reservas. Está preparada para ejecutarse localmente con una base de datos MySQL configurada en el archivo `.env`.
