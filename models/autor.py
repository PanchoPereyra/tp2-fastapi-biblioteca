
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from models.libro_autor import LibroAutor

if TYPE_CHECKING:
    from models.libro import Libro


class Autor(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    nacionalidad: str

    libros: list["Libro"] = Relationship(
        back_populates="autores",
        link_model=LibroAutor,
    )

