from datetime import date

from sqlmodel import SQLModel


class AutorPublic(SQLModel):
    id: int
    nombre: str
    nacionalidad: str


class LibroPublic(SQLModel):
    id: int
    titulo: str
    isbn: str
    stock: int
    anio: int
    autores: list[AutorPublic]


class PrestamoCreate(SQLModel):
    socio_id: int
    libro_id: int


class PrestamoPublic(SQLModel):
    id: int
    socio_id: int
    libro_id: int
    fecha_prestamo: date
    fecha_vencimiento: date
    fecha_devolucion: date | None
    multa: int
