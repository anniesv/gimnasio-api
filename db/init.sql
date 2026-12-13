-- Base de datos: Gimnasio (PostgreSQL)
-- Se ejecuta automáticamente al levantar el contenedor (docker-entrypoint-initdb.d)

DROP TABLE IF EXISTS inscripciones, pagos, clases, miembros, planes CASCADE;

CREATE TABLE planes (
    id_plan        SERIAL PRIMARY KEY,
    nombre         VARCHAR(50)   NOT NULL UNIQUE,
    precio         NUMERIC(8,2)  NOT NULL CHECK (precio > 0),
    duracion_dias  INT           NOT NULL CHECK (duracion_dias > 0)
);

CREATE TABLE miembros (
    id_miembro        SERIAL PRIMARY KEY,
    nombre            VARCHAR(60)  NOT NULL,
    apellido          VARCHAR(60)  NOT NULL,
    email             VARCHAR(100) NOT NULL UNIQUE,
    telefono          VARCHAR(20),
    fecha_nacimiento  DATE,
    fecha_registro    DATE         NOT NULL DEFAULT CURRENT_DATE,
    activo            BOOLEAN      NOT NULL DEFAULT TRUE,
    id_plan           INT          NOT NULL REFERENCES planes(id_plan)
);

CREATE TABLE pagos (
    id_pago     SERIAL PRIMARY KEY,
    id_miembro  INT          NOT NULL REFERENCES miembros(id_miembro) ON DELETE CASCADE,
    id_plan     INT          NOT NULL REFERENCES planes(id_plan),
    monto       NUMERIC(8,2) NOT NULL CHECK (monto > 0),
    fecha_pago  DATE         NOT NULL DEFAULT CURRENT_DATE,
    metodo      VARCHAR(20)  NOT NULL CHECK (metodo IN ('efectivo','tarjeta','transferencia'))
);

CREATE TABLE clases (
    id_clase     SERIAL PRIMARY KEY,
    nombre       VARCHAR(60) NOT NULL,
    instructor   VARCHAR(80) NOT NULL,
    dia_semana   VARCHAR(10) NOT NULL,
    hora_inicio  TIME        NOT NULL,
    cupo_maximo  INT         NOT NULL CHECK (cupo_maximo > 0)
);

CREATE TABLE inscripciones (
    id_inscripcion     SERIAL PRIMARY KEY,
    id_miembro         INT  NOT NULL REFERENCES miembros(id_miembro) ON DELETE CASCADE,
    id_clase           INT  NOT NULL REFERENCES clases(id_clase) ON DELETE CASCADE,
    fecha_inscripcion  DATE NOT NULL DEFAULT CURRENT_DATE,
    UNIQUE (id_miembro, id_clase)
);

-- ===== Datos de prueba =====
INSERT INTO planes (nombre, precio, duracion_dias) VALUES
('Básico',  450.00,  30),
('Premium', 750.00,  30),
('Anual',  6500.00, 365);

INSERT INTO miembros (nombre, apellido, email, telefono, fecha_nacimiento, fecha_registro, id_plan) VALUES
('Juan',    'Pérez',     'juan@mail.com',    '9531000001', '1995-04-12', '2026-10-01', 1),
('María',   'López',     'maria@mail.com',   '9531000002', '1992-08-30', '2026-11-05', 2),
('Carlos',  'Hernández', 'carlos@mail.com',  '9531000003', '1988-01-20', '2026-03-01', 3),
('Lucía',   'Gómez',     'lucia@mail.com',   '9531000004', '2000-06-15', '2026-10-10', 1),
('Pedro',   'Santos',    'pedro@mail.com',   '9531000005', '1998-11-02', '2026-12-01', 2),
('Ana',     'Cruz',      'ana@mail.com',     '9531000006', '1994-03-25', '2026-11-18', 1),
('Sofía',   'Ramírez',   'sofia@mail.com',   '9531000007', '2001-09-09', '2026-09-20', 2),
('Diego',   'Torres',    'diego@mail.com',   '9531000008', '1990-12-05', '2026-12-08', 1);

INSERT INTO pagos (id_miembro, id_plan, monto, fecha_pago, metodo) VALUES
(1, 1,  450.00, '2026-10-05', 'efectivo'),
(1, 1,  450.00, '2026-11-05', 'efectivo'),
(1, 1,  450.00, '2026-12-05', 'tarjeta'),
(2, 2,  750.00, '2026-11-10', 'tarjeta'),
(2, 2,  750.00, '2026-12-10', 'tarjeta'),
(3, 3, 6500.00, '2026-03-01', 'transferencia'),
(4, 1,  450.00, '2026-10-15', 'efectivo'),
(5, 2,  750.00, '2026-12-02', 'tarjeta'),
(6, 1,  450.00, '2026-11-20', 'efectivo'),
(7, 2,  750.00, '2026-09-25', 'tarjeta'),
(8, 1,  450.00, '2026-12-08', 'efectivo');

INSERT INTO clases (nombre, instructor, dia_semana, hora_inicio, cupo_maximo) VALUES
('Yoga',     'Ana Ruiz',    'Lunes',     '07:00', 3),
('Spinning', 'Luis Mora',   'Martes',    '18:00', 4),
('Zumba',    'Carla Soto',  'Miércoles', '19:00', 5),
('CrossFit', 'Diego Paz',   'Jueves',    '06:00', 3),
('Pilates',  'Ana Ruiz',    'Viernes',   '08:00', 4);

INSERT INTO inscripciones (id_miembro, id_clase, fecha_inscripcion) VALUES
(1, 1, '2026-11-01'), (2, 1, '2026-11-12'), (5, 1, '2026-12-03'),
(1, 2, '2026-11-02'), (2, 2, '2026-11-12'), (4, 2, '2026-10-16'),
(1, 3, '2026-11-03'), (5, 3, '2026-12-03'), (6, 3, '2026-11-21'), (8, 3, '2026-12-09'),
(2, 4, '2026-11-13'), (3, 4, '2026-03-02'),
(5, 5, '2026-12-04'), (6, 5, '2026-11-22');
