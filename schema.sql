-- Base de datos: biblioteca_ssr (PostgreSQL)
-- La aplicación crea las tablas automáticamente al iniciar; este script es equivalente y sirve como referencia.
CREATE TABLE IF NOT EXISTS libros (
    id         SERIAL PRIMARY KEY,
    isbn       VARCHAR(20)  NOT NULL UNIQUE,
    titulo     VARCHAR(150) NOT NULL,
    autor      VARCHAR(100) NOT NULL,
    editorial  VARCHAR(100) NOT NULL,
    anio       INTEGER      NOT NULL,
    ejemplares INTEGER      NOT NULL DEFAULT 1 CHECK (ejemplares >= 1)
);

CREATE TABLE IF NOT EXISTS usuarios (
    id          SERIAL PRIMARY KEY,
    num_control VARCHAR(20)  NOT NULL UNIQUE,
    nombre      VARCHAR(100) NOT NULL,
    correo      VARCHAR(120) NOT NULL,
    carrera     VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS prestamos (
    id               SERIAL PRIMARY KEY,
    libro_id         INTEGER NOT NULL REFERENCES libros(id),
    usuario_id       INTEGER NOT NULL REFERENCES usuarios(id),
    fecha_prestamo   DATE    NOT NULL DEFAULT CURRENT_DATE,
    fecha_limite     DATE    NOT NULL,
    fecha_devolucion DATE
);
