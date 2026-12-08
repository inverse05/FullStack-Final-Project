from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint

db = SQLAlchemy()


class Persona(db.Model):
    __tablename__ = "personas"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)


class Recurso(db.Model):
    __tablename__ = "recursos"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), nullable=False, unique=True)
    categoria = db.Column(db.String(60), nullable=False)


class Reserva(db.Model):
    __tablename__ = "reservas"

    id = db.Column(db.Integer, primary_key=True)
    persona_id = db.Column(db.Integer, db.ForeignKey("personas.id"), nullable=False)
    recurso_id = db.Column(db.Integer, db.ForeignKey("recursos.id"), nullable=False)
    inicio = db.Column(db.DateTime, nullable=False)
    motivo = db.Column(db.String(200), nullable=False)

    persona = db.relationship("Persona")
    recurso = db.relationship("Recurso")

    __table_args__ = (
        UniqueConstraint("recurso_id", "inicio", name="uq_sala_hora"),
        UniqueConstraint("persona_id", "inicio", name="uq_persona_hora"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "persona_id": self.persona_id,
            "persona": self.persona.nombre,
            "recurso_id": self.recurso_id,
            "recurso": self.recurso.nombre,
            "inicio": self.inicio.isoformat(timespec="minutes"),
            "motivo": self.motivo,
        }
