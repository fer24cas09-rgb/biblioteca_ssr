from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, or_, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Libro, Usuario, Prestamo

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="BiblioTec - Biblioteca Digital (SSR)")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

Base.metadata.create_all(bind=engine)

DIAS_PRESTAMO = 7


def volver(url: str, msg: str, tipo: str = "ok") -> RedirectResponse:
    """Patrón Post/Redirect/Get con mensaje flash en la URL."""
    sep = "&" if "?" in url else "?"
    return RedirectResponse(f"{url}{sep}msg={quote(msg)}&tipo={tipo}", status_code=303)


def render(request: Request, nombre: str, **ctx):
    ctx["msg"] = request.query_params.get("msg")
    ctx["tipo"] = request.query_params.get("tipo", "ok")
    return templates.TemplateResponse(request, nombre, ctx)


# ---------- Inicio ----------
@app.get("/")
def inicio(request: Request, db: Session = Depends(get_db)):
    activos = db.scalars(
        select(Prestamo).where(Prestamo.fecha_devolucion.is_(None)).order_by(Prestamo.fecha_limite)
    ).all()
    stats = {
        "libros": db.scalar(select(func.count(Libro.id))),
        "usuarios": db.scalar(select(func.count(Usuario.id))),
        "activos": len(activos),
        "vencidos": sum(1 for p in activos if p.vencido),
    }
    return render(request, "index.html", stats=stats, activos=activos[:5])


# ---------- Libros ----------
@app.get("/libros")
def libros_lista(request: Request, q: str = "", db: Session = Depends(get_db)):
    stmt = select(Libro).order_by(Libro.titulo)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(Libro.titulo.ilike(like), Libro.autor.ilike(like), Libro.isbn.ilike(like)))
    return render(request, "libros.html", libros=db.scalars(stmt).all(), q=q)


@app.get("/libros/nuevo")
def libro_nuevo(request: Request):
    return render(request, "libro_form.html", libro=None)


@app.post("/libros")
def libro_crear(isbn: str = Form(...), titulo: str = Form(...), autor: str = Form(...),
                editorial: str = Form(...), anio: int = Form(...), ejemplares: int = Form(...),
                db: Session = Depends(get_db)):
    if ejemplares < 1:
        return volver("/libros/nuevo", "Los ejemplares deben ser al menos 1.", "error")
    try:
        db.add(Libro(isbn=isbn.strip(), titulo=titulo.strip(), autor=autor.strip(),
                     editorial=editorial.strip(), anio=anio, ejemplares=ejemplares))
        db.commit()
    except IntegrityError:
        db.rollback()
        return volver("/libros/nuevo", "Ya existe un libro con ese ISBN.", "error")
    return volver("/libros", "Libro registrado correctamente.")


@app.get("/libros/{libro_id}/editar")
def libro_editar(libro_id: int, request: Request, db: Session = Depends(get_db)):
    libro = db.get(Libro, libro_id)
    if not libro:
        return volver("/libros", "El libro no existe.", "error")
    return render(request, "libro_form.html", libro=libro)


@app.post("/libros/{libro_id}/editar")
def libro_actualizar(libro_id: int, isbn: str = Form(...), titulo: str = Form(...), autor: str = Form(...),
                     editorial: str = Form(...), anio: int = Form(...), ejemplares: int = Form(...),
                     db: Session = Depends(get_db)):
    libro = db.get(Libro, libro_id)
    if not libro:
        return volver("/libros", "El libro no existe.", "error")
    if ejemplares < libro.prestados or ejemplares < 1:
        return volver(f"/libros/{libro_id}/editar",
                      f"Hay {libro.prestados} ejemplares prestados; no puedes bajar de esa cantidad.", "error")
    libro.isbn, libro.titulo, libro.autor = isbn.strip(), titulo.strip(), autor.strip()
    libro.editorial, libro.anio, libro.ejemplares = editorial.strip(), anio, ejemplares
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return volver(f"/libros/{libro_id}/editar", "Ya existe otro libro con ese ISBN.", "error")
    return volver("/libros", "Libro actualizado correctamente.")


@app.post("/libros/{libro_id}/eliminar")
def libro_eliminar(libro_id: int, db: Session = Depends(get_db)):
    libro = db.get(Libro, libro_id)
    if not libro:
        return volver("/libros", "El libro no existe.", "error")
    if libro.prestamos:
        return volver("/libros", "No se puede eliminar: el libro tiene préstamos registrados.", "error")
    db.delete(libro)
    db.commit()
    return volver("/libros", "Libro eliminado.")


# ---------- Usuarios ----------
@app.get("/usuarios")
def usuarios_lista(request: Request, q: str = "", db: Session = Depends(get_db)):
    stmt = select(Usuario).order_by(Usuario.nombre)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(Usuario.nombre.ilike(like), Usuario.num_control.ilike(like),
                              Usuario.carrera.ilike(like)))
    return render(request, "usuarios.html", usuarios=db.scalars(stmt).all(), q=q)


@app.get("/usuarios/nuevo")
def usuario_nuevo(request: Request):
    return render(request, "usuario_form.html", usuario=None)


@app.post("/usuarios")
def usuario_crear(num_control: str = Form(...), nombre: str = Form(...), correo: str = Form(...),
                  carrera: str = Form(...), db: Session = Depends(get_db)):
    try:
        db.add(Usuario(num_control=num_control.strip(), nombre=nombre.strip(),
                       correo=correo.strip(), carrera=carrera.strip()))
        db.commit()
    except IntegrityError:
        db.rollback()
        return volver("/usuarios/nuevo", "Ya existe un usuario con ese número de control.", "error")
    return volver("/usuarios", "Usuario registrado correctamente.")


@app.get("/usuarios/{usuario_id}/editar")
def usuario_editar(usuario_id: int, request: Request, db: Session = Depends(get_db)):
    usuario = db.get(Usuario, usuario_id)
    if not usuario:
        return volver("/usuarios", "El usuario no existe.", "error")
    return render(request, "usuario_form.html", usuario=usuario)


@app.post("/usuarios/{usuario_id}/editar")
def usuario_actualizar(usuario_id: int, num_control: str = Form(...), nombre: str = Form(...),
                       correo: str = Form(...), carrera: str = Form(...), db: Session = Depends(get_db)):
    usuario = db.get(Usuario, usuario_id)
    if not usuario:
        return volver("/usuarios", "El usuario no existe.", "error")
    usuario.num_control, usuario.nombre = num_control.strip(), nombre.strip()
    usuario.correo, usuario.carrera = correo.strip(), carrera.strip()
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return volver(f"/usuarios/{usuario_id}/editar", "Ya existe otro usuario con ese número de control.", "error")
    return volver("/usuarios", "Usuario actualizado correctamente.")


@app.post("/usuarios/{usuario_id}/eliminar")
def usuario_eliminar(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.get(Usuario, usuario_id)
    if not usuario:
        return volver("/usuarios", "El usuario no existe.", "error")
    if usuario.prestamos:
        return volver("/usuarios", "No se puede eliminar: el usuario tiene préstamos registrados.", "error")
    db.delete(usuario)
    db.commit()
    return volver("/usuarios", "Usuario eliminado.")


# ---------- Préstamos y devoluciones ----------
@app.get("/prestamos")
def prestamos_lista(request: Request, estado: str = "", db: Session = Depends(get_db)):
    stmt = select(Prestamo).order_by(Prestamo.fecha_devolucion.is_(None).desc(), Prestamo.fecha_limite)
    if estado == "activos":
        stmt = stmt.where(Prestamo.fecha_devolucion.is_(None))
    elif estado == "devueltos":
        stmt = stmt.where(Prestamo.fecha_devolucion.is_not(None))
    return render(request, "prestamos.html", prestamos=db.scalars(stmt).all(), estado=estado)


@app.get("/prestamos/nuevo")
def prestamo_nuevo(request: Request, db: Session = Depends(get_db)):
    libros = [l for l in db.scalars(select(Libro).order_by(Libro.titulo)).all() if l.disponibles > 0]
    usuarios = db.scalars(select(Usuario).order_by(Usuario.nombre)).all()
    return render(request, "prestamo_form.html", libros=libros, usuarios=usuarios, dias=DIAS_PRESTAMO)


@app.post("/prestamos")
def prestamo_crear(libro_id: int = Form(...), usuario_id: int = Form(...), db: Session = Depends(get_db)):
    libro, usuario = db.get(Libro, libro_id), db.get(Usuario, usuario_id)
    if not libro or not usuario:
        return volver("/prestamos/nuevo", "Selecciona un libro y un usuario válidos.", "error")
    if libro.disponibles < 1:
        return volver("/prestamos/nuevo", "No hay ejemplares disponibles de ese libro.", "error")
    hoy = date.today()
    db.add(Prestamo(libro_id=libro_id, usuario_id=usuario_id, fecha_prestamo=hoy,
                    fecha_limite=hoy + timedelta(days=DIAS_PRESTAMO)))
    db.commit()
    return volver("/prestamos", "Préstamo registrado correctamente.")


@app.post("/prestamos/{prestamo_id}/devolver")
def prestamo_devolver(prestamo_id: int, db: Session = Depends(get_db)):
    p = db.get(Prestamo, prestamo_id)
    if not p or p.fecha_devolucion is not None:
        return volver("/prestamos", "El préstamo no existe o ya fue devuelto.", "error")
    p.fecha_devolucion = date.today()
    db.commit()
    return volver("/prestamos", "Devolución registrada correctamente.")
