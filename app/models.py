from datetime import date
from sqlalchemy import String, Integer, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base


class Libro(Base):
    __tablename__ = "libros"
    id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str] = mapped_column(String(20), unique=True)
    titulo: Mapped[str] = mapped_column(String(150))
    autor: Mapped[str] = mapped_column(String(100))
    editorial: Mapped[str] = mapped_column(String(100))
    anio: Mapped[int] = mapped_column(Integer)
    ejemplares: Mapped[int] = mapped_column(Integer, default=1)
    prestamos: Mapped[list["Prestamo"]] = relationship(back_populates="libro")

    @property
    def prestados(self) -> int:
        return sum(1 for p in self.prestamos if p.fecha_devolucion is None)

    @property
    def disponibles(self) -> int:
        return self.ejemplares - self.prestados


class Usuario(Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(primary_key=True)
    num_control: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(100))
    correo: Mapped[str] = mapped_column(String(120))
    carrera: Mapped[str] = mapped_column(String(100))
    prestamos: Mapped[list["Prestamo"]] = relationship(back_populates="usuario")


class Prestamo(Base):
    __tablename__ = "prestamos"
    id: Mapped[int] = mapped_column(primary_key=True)
    libro_id: Mapped[int] = mapped_column(ForeignKey("libros.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    fecha_prestamo: Mapped[date] = mapped_column(Date, default=date.today)
    fecha_limite: Mapped[date] = mapped_column(Date)
    fecha_devolucion: Mapped[date | None] = mapped_column(Date, nullable=True)
    libro: Mapped[Libro] = relationship(back_populates="prestamos")
    usuario: Mapped[Usuario] = relationship(back_populates="prestamos")

    @property
    def vencido(self) -> bool:
        return self.fecha_devolucion is None and self.fecha_limite < date.today()
