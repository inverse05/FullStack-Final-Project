CREATE DATABASE IF NOT EXISTS fullstack_salas
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fullstack_salas;

CREATE TABLE IF NOT EXISTS personas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS recursos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    categoria VARCHAR(60) NOT NULL
);

CREATE TABLE IF NOT EXISTS reservas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    persona_id INT NOT NULL,
    recurso_id INT NOT NULL,
    inicio DATETIME NOT NULL,
    motivo VARCHAR(200) NOT NULL,
    CONSTRAINT fk_reserva_persona
      FOREIGN KEY (persona_id) REFERENCES personas(id),
    CONSTRAINT fk_reserva_recurso
      FOREIGN KEY (recurso_id) REFERENCES recursos(id),
    CONSTRAINT uq_sala_hora UNIQUE (recurso_id, inicio),
    CONSTRAINT uq_persona_hora UNIQUE (persona_id, inicio)
);

-- Sample data: four physical rooms and one sample user.
INSERT IGNORE INTO recursos (id, nombre, categoria) VALUES
(1, 'Sala A102', 'Trabajo colaborativo'),
(2, 'Sala B205', 'Presentación'),
(3, 'Sala C110', 'Estudio silencioso'),
(4, 'Sala D301', 'Reunión');

INSERT IGNORE INTO personas (id, nombre, email) VALUES
(1, 'Alex Rivera', 'alex.rivera@example.com');

