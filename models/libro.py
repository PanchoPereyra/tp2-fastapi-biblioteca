
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from models.libro_autor import LibroAutor

if TYPE_CHECKING:
    from models.autor import Autor
    from models.prestamo import Prestamo


class Libro(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    isbn: str = Field(unique=True, index=True)
    stock: int = Field(ge=0)
    anio: int

    autores: list["Autor"] = Relationship(
        back_populates="libros",
        link_model=LibroAutor,
    )
    prestamos: list["Prestamo"] = Relationship(back_populates="libro")
