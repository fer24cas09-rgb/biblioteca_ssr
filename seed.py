"""Datos de ejemplo (opcional): python seed.py"""
from app.database import SessionLocal, Base, engine
from app.models import Libro, Usuario, Prestamo
from datetime import date, timedelta

Base.metadata.create_all(bind=engine)
db = SessionLocal()
if not db.query(Libro).first():
    libros = [
        Libro(isbn="9780132350884", titulo="Clean Code", autor="Robert C. Martin", editorial="Prentice Hall", anio=2008, ejemplares=3),
        Libro(isbn="9780596517748", titulo="JavaScript: The Good Parts", autor="Douglas Crockford", editorial="O'Reilly", anio=2008, ejemplares=2),
        Libro(isbn="9780135957059", titulo="The Pragmatic Programmer", autor="Andrew Hunt", editorial="Addison-Wesley", anio=2019, ejemplares=2),
        Libro(isbn="9780134685991", titulo="Effective Java", autor="Joshua Bloch", editorial="Addison-Wesley", anio=2018, ejemplares=1),
    ]
    usuarios = [
        Usuario(num_control="231130001", nombre="Ana López Ramírez", correo="ana@example.com", carrera="Ing. en Sistemas Computacionales"),
        Usuario(num_control="231130002", nombre="Luis Hernández Cruz", correo="luis@example.com", carrera="Ing. en Tecnologías de la Información"),
    ]
    db.add_all(libros + usuarios)
    db.flush()
    hoy = date.today()
    db.add(Prestamo(libro_id=libros[0].id, usuario_id=usuarios[0].id, fecha_prestamo=hoy - timedelta(days=10), fecha_limite=hoy - timedelta(days=3)))
    db.add(Prestamo(libro_id=libros[2].id, usuario_id=usuarios[1].id, fecha_prestamo=hoy - timedelta(days=2), fecha_limite=hoy + timedelta(days=5)))
    db.commit()
    print("Datos de ejemplo cargados.")
db.close()
