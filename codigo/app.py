import os
import re
from datetime import date, datetime, time, timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from models import db, Persona, Recurso, Reserva
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.engine import URL

load_dotenv()

app = Flask(__name__)
db_user = os.getenv("DB_USER", "root")
db_password = os.getenv("DB_PASSWORD", "")
db_host = os.getenv("DB_HOST", "localhost")
db_port = int(os.getenv("DB_PORT", "3306"))
db_name = os.getenv("DB_NAME", "fullstack_salas")

app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    drivername="mysql+pymysql",
    username=db_user,
    password=db_password,
    host=db_host,
    port=db_port,
    database=db_name,
    query={"charset": "utf8mb4"},
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)

OPEN_HOUR = 8
CLOSE_HOUR = 17  # Last reservation starts at 16:00 and ends at 17:00.

SLOT_MINUTES = 60
MAX_DAYS_AHEAD = 30


def error(message, status=400):
    return jsonify({"error": message}), status


def parse_date(value):
    """Parse only the exact YYYY-MM-DD date format used by the API."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def valid_reservation_time(start):
    today = date.today()
    if start.date() < today:
        return False, "No puedes realizar una reserva en una fecha pasada"
    if start.date() > today + timedelta(days=MAX_DAYS_AHEAD):
        return False, "La fecha  no puede superar los próximos 30 días."
    if start.minute != 0 or start.second != 0 or start.microsecond != 0:
        return False, "La reserva debe comenzar exactamente en una hora en punto."
    if not (OPEN_HOUR <= start.hour < CLOSE_HOUR):
        return (
            False,
            "El horario permitido es de 08:00 a 16:00; cada reserva dura 60 minutos.",
        )
    if start.date() == today and start <= datetime.now().replace(
        second=0, microsecond=0
    ):
        return False, "No se pueden reservar horarios pasados."
    return True, ""


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/personas")
def get_people():
    personas = Persona.query.order_by(Persona.nombre).all()
    return jsonify(
        [{"id": p.id, "nombre": p.nombre, "email": p.email} for p in personas]
    )


@app.post("/api/personas")
def create_persona():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Envía los datos de la persona en formato JSON.")
    raw_name = data.get("nombre")
    raw_email = data.get("email")
    if not isinstance(raw_name, str) or not isinstance(raw_email, str):
        return error("El nombre y el correo deben ser texto.")
    name = raw_name.strip()
    email = raw_email.strip().lower()

    if not 2 <= len(name) <= 80:
        return error("El nombre debe tener entre 2 y 80 caracteres.")
    if not 2 <= len(email) <= 120 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return error("Escribe un correo electrónico válido (máximo 120 caracteres).")
    if Persona.query.filter_by(email=email).first():
        return error("Ese correo ya está registrado.", 409)

    persona = Persona(nombre=name, email=email)
    db.session.add(persona)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error("Ese correo ya está registrado.", 409)
    except SQLAlchemyError:
        db.session.rollback()
        return error("No se pudo guardar la persona.", 500)
    return jsonify(
        {"id": persona.id, "nombre": persona.nombre, "email": persona.email}
    ), 201


@app.get("/api/recursos")
def get_rooms():
    recursos = Recurso.query.order_by(Recurso.nombre).all()
    return jsonify(
        [
            {
                "id": r.id,
                "nombre": r.nombre,
                "categoria": r.categoria,
            }
            for r in recursos
        ]
    )


@app.get("/api/disponibilidad")
def availability():
    day = parse_date(request.args.get("fecha"))
    recurso_id = request.args.get("recurso_id", type=int)
    if not day or not recurso_id:
        return error("Indica una fecha válida y un recurso_id.")
    if not db.session.get(Recurso, recurso_id):
        return error("La sala no existe.", 404)

    starts = [
        datetime.combine(day, time(hour)) for hour in range(OPEN_HOUR, CLOSE_HOUR)
    ]
    booked = {
        r.inicio
        for r in Reserva.query.filter(
            Reserva.recurso_id == recurso_id,
            Reserva.inicio >= datetime.combine(day, time.min),
            Reserva.inicio < datetime.combine(day + timedelta(days=1), time.min),
        ).all()
    }

    result = []
    for start in starts:
        valid, _ = valid_reservation_time(start)
        result.append(
            {
                "hora": start.strftime("%H:%M"),
                "disponible": start not in booked and valid,
            }
        )
    return jsonify(result)


@app.get("/api/reservas")
def get_reservations():
    day = parse_date(request.args.get("fecha"))
    if not day:
        return error("Indica una fecha válida en formato YYYY-MM-DD.")
    reservas = (
        Reserva.query.filter(
            Reserva.inicio >= datetime.combine(day, time.min),
            Reserva.inicio < datetime.combine(day + timedelta(days=1), time.min),
        )
        .order_by(Reserva.inicio)
        .all()
    )
    return jsonify(
        [
            {
                "id": r.id,
                "persona_id": r.persona_id,
                "persona": r.persona.nombre,
                "email": r.persona.email,
                "recurso_id": r.recurso_id,
                "recurso": r.recurso.nombre,
                "categoria": r.recurso.categoria,
                "inicio": r.inicio.isoformat(timespec="minutes"),
                "hora": r.inicio.strftime("%H:%M"),
                "motivo": r.motivo,
            }
            for r in reservas
        ]
    )


@app.post("/api/reservas")
def create_reserva():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Envía los datos de la reserva en formato JSON.")
    persona_id = data.get("persona_id")
    recurso_id = data.get("recurso_id")
    raw_reason = data.get("motivo")
    reason = raw_reason.strip() if isinstance(raw_reason, str) else ""
    day = parse_date(data.get("fecha"))
    hour_text = data.get("hora")

    if (
        type(persona_id) is not int
        or type(recurso_id) is not int
        or persona_id <= 0
        or recurso_id <= 0
    ):
        return error("Selecciona una persona y una sala.")
    if not day or not isinstance(hour_text, str):
        return error("Selecciona una fecha y una hora válidas.")
    if not 5 <= len(reason) <= 200:
        return error("El motivo debe tener entre 5 y 200 caracteres.")
    if not re.fullmatch(r"(?:0[8-9]|1[0-6]):00", hour_text):
        return error("La hora debe estar entre 08:00 y 16:00, en punto.")
    try:
        hour, minute = map(int, hour_text.split(":"))
        start = datetime.combine(day, time(hour, minute))
    except (ValueError, TypeError):
        return error("La hora no es válida.")

    valid, message = valid_reservation_time(start)
    if not valid:
        return error(message)
    persona = db.session.get(Persona, persona_id)
    recurso = db.session.get(Recurso, recurso_id)
    if not persona or not recurso:
        return error("La persona o la sala no existe.", 404)

    # The database UNIQUE constraints are the final protection against simultaneous requests.
    reserva = Reserva(
        persona_id=persona_id, recurso_id=recurso_id, inicio=start, motivo=reason
    )
    db.session.add(reserva)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error(
            "Conflicto: la sala o la persona ya tiene una reserva en ese horario.", 409
        )
    except SQLAlchemyError:
        db.session.rollback()
        return error("No se pudo guardar la reserva. Inténtalo de nuevo.", 500)

    return jsonify({"mensaje": "Reserva creada.", "id": reserva.id}), 201


@app.delete("/api/reservas/<int:reserva_id>")
def delete_reserva(reserva_id):
    reserva = db.session.get(Reserva, reserva_id)
    if not reserva:
        return error("La reserva no existe.", 404)
    if reserva.inicio <= datetime.now():
        return error("Solo se pueden cancelar reservas futuras.", 400)

    try:
        db.session.delete(reserva)
        db.session.commit()
        return "", 204
    except SQLAlchemyError:
        db.session.rollback()
        return error("No se pudo cancelar la reservación.", 500)


@app.get("/api/resumen")
def summary():
    day = parse_date(request.args.get("fecha"))
    if not day:
        return error("Indica una fecha válida en formato YYYY-MM-DD.")
    recursos = Recurso.query.all()
    reservas = Reserva.query.filter(
        Reserva.inicio >= datetime.combine(day, time.min),
        Reserva.inicio < datetime.combine(day + timedelta(days=1), time.min),
    ).all()

    total_slots = len(recursos) * (CLOSE_HOUR - OPEN_HOUR)
    used_slots = len(reservas)
    percentage = round((used_slots / total_slots) * 100, 1) if total_slots else 0
    by_recurso = []
    for recurso in recursos:
        count = sum(1 for r in reservas if r.recurso_id == recurso.id)
        by_recurso.append(
            {
                "sala": recurso.nombre,
                "reservas": count,
                "bloques_disponibles": (CLOSE_HOUR - OPEN_HOUR) - count,
            }
        )
    return jsonify(
        {
            "fecha": day.isoformat(),
            "total_reservas": used_slots,
            "capacidad_total": total_slots,
            "porcentaje_ocupacion": percentage,
            "por_sala": by_recurso,
        }
    )


@app.errorhandler(500)
def internal_error(_):
    db.session.rollback()
    return jsonify({"error": "Ocurrió un error interno del servidor."}), 500


if __name__ == "__main__":
    app.run(debug=True)
