import os, tempfile
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app, follow_redirects=True)
LIBRO = dict(isbn="111", titulo="Libro A", autor="Autor", editorial="Ed", anio=2020, ejemplares=1)
USER = dict(num_control="001", nombre="Ana", correo="a@a.com", carrera="ISC")


def test_paginas_cargan():
    for ruta in ["/", "/libros", "/usuarios", "/prestamos", "/libros/nuevo", "/usuarios/nuevo", "/prestamos/nuevo"]:
        assert c.get(ruta).status_code == 200


def test_crud_libro():
    assert "registrado correctamente" in c.post("/libros", data=LIBRO).text
    assert "Libro A" in c.get("/libros").text
    assert "Ya existe un libro" in c.post("/libros", data=LIBRO).text      # ISBN duplicado
    r = c.post("/libros/1/editar", data={**LIBRO, "titulo": "Libro B", "ejemplares": 2})
    assert "actualizado correctamente" in r.text and "Libro B" in r.text
    assert "Libro B" in c.get("/libros?q=Libro B").text


def test_crud_usuario():
    assert "registrado correctamente" in c.post("/usuarios", data=USER).text
    assert "Ya existe un usuario" in c.post("/usuarios", data=USER).text
    assert "actualizado correctamente" in c.post("/usuarios/1/editar", data={**USER, "nombre": "Ana M"}).text


def test_prestamo_y_devolucion():
    assert "Préstamo registrado" in c.post("/prestamos", data={"libro_id": 1, "usuario_id": 1}).text
    c.post("/prestamos", data={"libro_id": 1, "usuario_id": 1})  # libro con 2 ejemplares
    r = c.post("/prestamos", data={"libro_id": 1, "usuario_id": 1})
    assert "No hay ejemplares disponibles" in r.text
    assert "No se puede eliminar" in c.post("/libros/1/eliminar").text
    assert "Devolución registrada" in c.post("/prestamos/1/devolver").text
    assert "ya fue devuelto" in c.post("/prestamos/1/devolver").text


def test_eliminar_sin_prestamos():
    c.post("/libros", data={**LIBRO, "isbn": "222"})
    c.post("/usuarios", data={**USER, "num_control": "002"})
    assert "Libro eliminado" in c.post("/libros/2/eliminar").text
    assert "Usuario eliminado" in c.post("/usuarios/2/eliminar").text
