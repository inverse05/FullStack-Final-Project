from datetime import date, timedelta

import pytest

from app import app as flask_app
from models import db, Persona, Recurso, Reserva


@pytest.fixture()
def client():
    "Each test gets a clean in-memory SQLite database."
    flask_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    with flask_app.app_context():
        db.drop_all()
        db.create_all()

        persona = Persona(nombre="Ana Pérez", email="ana@example.com")
        sala_a = Recurso(nombre="Sala A", categoria="Reunión")
        sala_b = Recurso(nombre="Sala B", categoria="Estudio")
        db.session.add_all([persona, sala_a, sala_b])
        db.session.commit()

        yield flask_app.test_client()

        db.session.remove()
        db.drop_all()


def future_date(days=1):
    return (date.today() + timedelta(days=days)).isoformat()


def person_payload(name="Carlos Ruiz", email="carlos@example.com"):
    return {"nombre": name, "email": email}


def reservation_payload(**overrides):
    payload = {
        "persona_id": 1,
        "recurso_id": 1,
        "fecha": future_date(),
        "hora": "09:00",
        "motivo": "Preparar una presentación",
    }
    payload.update(overrides)
    return payload


def test_people_can_be_created_and_listed(client):
    response = client.post("/api/personas", json=person_payload())
    assert response.status_code == 201
    assert response.get_json()["email"] == "carlos@example.com"

    listed = client.get("/api/personas")
    assert listed.status_code == 200
    assert any(p["email"] == "carlos@example.com" for p in listed.get_json())


def test_duplicate_email_is_rejected_case_insensitively(client):
    first = client.post("/api/personas", json=person_payload(email="NEW@example.com"))
    second = client.post(
        "/api/personas",
        json=person_payload(name="Otra Persona", email="new@EXAMPLE.com"),
    )
    assert first.status_code == 201
    assert second.status_code == 409


def test_person_requires_valid_json_and_fields(client):
    assert (
        client.post(
            "/api/personas", data="not json", content_type="application/json"
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/personas", json={"nombre": 123, "email": "x@example.com"}
        ).status_code
        == 400
    )


def test_room_reservation_can_be_created_and_persisted(client):
    response = client.post("/api/reservas", json=reservation_payload())
    assert response.status_code == 201

    rows = client.get(f"/api/reservas?fecha={future_date()}").get_json()
    assert len(rows) == 1
    assert rows[0]["motivo"] == "Preparar una presentación"


def test_same_room_and_start_time_cannot_be_reserved_twice(client):
    first = client.post("/api/reservas", json=reservation_payload())
    second = client.post("/api/reservas", json=reservation_payload(persona_id=1))
    assert first.status_code == 201
    assert second.status_code == 409


def test_same_person_cannot_book_two_rooms_at_same_time(client):
    first = client.post("/api/reservas", json=reservation_payload(recurso_id=1))
    second = client.post("/api/reservas", json=reservation_payload(recurso_id=2))
    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.parametrize("bad_hour", ["09:30", "07:00", "17:00", "9:00", "25:00"])
def test_invalid_hour_is_rejected(client, bad_hour):
    response = client.post("/api/reservas", json=reservation_payload(hora=bad_hour))
    assert response.status_code == 400


def test_motive_must_have_between_five_and_two_hundred_characters(client):
    too_short = client.post("/api/reservas", json=reservation_payload(motivo="abcd"))
    valid = client.post(
        "/api/reservas", json=reservation_payload(hora="10:00", motivo="abcde")
    )
    too_long = client.post(
        "/api/reservas", json=reservation_payload(hora="11:00", motivo="x" * 201)
    )
    assert too_short.status_code == 400
    assert valid.status_code == 201
    assert too_long.status_code == 400


def test_dates_outside_allowed_window_are_rejected(client):
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    too_far = (date.today() + timedelta(days=31)).isoformat()
    assert (
        client.post(
            "/api/reservas", json=reservation_payload(fecha=yesterday)
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/reservas", json=reservation_payload(fecha=too_far)
        ).status_code
        == 400
    )


def test_nonexistent_person_or_room_is_rejected(client):
    assert (
        client.post(
            "/api/reservas", json=reservation_payload(persona_id=999)
        ).status_code
        == 404
    )
    assert (
        client.post(
            "/api/reservas", json=reservation_payload(recurso_id=999)
        ).status_code
        == 404
    )


def test_availability_marks_reserved_slot_unavailable(client):
    client.post("/api/reservas", json=reservation_payload())
    response = client.get(f"/api/disponibilidad?fecha={future_date()}&recurso_id=1")
    assert response.status_code == 200
    slot = next(item for item in response.get_json() if item["hora"] == "09:00")
    assert slot["disponible"] is False


def test_future_reservation_can_be_cancelled_with_204(client):
    created = client.post("/api/reservas", json=reservation_payload())
    reservation_id = created.get_json()["id"]

    response = client.delete(f"/api/reservas/{reservation_id}")
    assert response.status_code == 204
    assert response.data == b""

    rows = client.get(f"/api/reservas?fecha={future_date()}").get_json()
    assert rows == []


def test_cancelling_missing_reservation_returns_404(client):
    assert client.delete("/api/reservas/999").status_code == 404


def test_daily_summary_calculates_capacity_and_occupancy(client):
    client.post("/api/reservas", json=reservation_payload(recurso_id=1))
    client.post("/api/reservas", json=reservation_payload(recurso_id=2, hora="10:00"))

    response = client.get(f"/api/resumen?fecha={future_date()}")
    data = response.get_json()
    assert response.status_code == 200
    assert data["total_reservas"] == 2
    assert data["capacidad_total"] == 18
    assert data["porcentaje_ocupacion"] == 11.1


def test_date_api_requires_exact_iso_format(client):
    for invalid in ["20261202", "12/02/2026", "2026-2-2", "not-a-date"]:
        response = client.get(f"/api/reservas?fecha={invalid}")
        assert response.status_code == 400


def test_accessibility_basics_are_present():
    """The page exposes labels, status announcements and responsive viewport."""
    html = flask_app.root_path + "/templates/index.html"
    from pathlib import Path

    source = Path(html).read_text(encoding="utf-8")
    assert 'name="viewport"' in source
    assert 'aria-live="polite"' in source
    assert "<label" in source
    assert 'id="mensaje" role="status"' in source


def test_motive_is_rendered_as_text_not_html():
    """User-provided motive is assigned with textContent in the browser."""
    from pathlib import Path

    source = Path(flask_app.root_path + "/static/app.js").read_text(encoding="utf-8")
    assert "td.textContent = value" in source
    assert (
        "innerHTML"
        not in source[source.find("rows.forEach") : source.find("table.append(body)")]
    )


def test_conflict_does_not_prevent_a_later_valid_reservation(client):
    first = client.post("/api/reservas", json=reservation_payload())
    conflict = client.post("/api/reservas", json=reservation_payload())
    recovered = client.post("/api/reservas", json=reservation_payload(hora="10:00"))
    assert first.status_code == 201
    assert conflict.status_code == 409
    assert recovered.status_code == 201
