from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from models.libro import Libro
from repositories import autores as repositorio_autores
from repositories import libros as repositorio_libros
from repositories import prestamos as repositorio_prestamos


def crear_libro(libro: Libro, session: Session) -> Libro:
    try:
        return repositorio_libros.crear(libro, session)
    except IntegrityError as error:
        repositorio_libros.deshacer_cambios(session)
        raise HTTPException(
            status_code=409,
            detail="El ISBN ya está registrado",
        ) from error


def listar_libros(disponibles: bool | None, session: Session) -> list[Libro]:
    return repositorio_libros.listar(disponibles, session)


def obtener_libro(libro_id: int, session: Session) -> Libro:
    libro = repositorio_libros.obtener_con_autores(libro_id, session)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro


def modificar_libro(libro_id: int, datos: Libro, session: Session) -> Libro:
    libro = repositorio_libros.obtener(libro_id, session)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    libro.titulo = datos.titulo
    libro.isbn = datos.isbn
    libro.stock = datos.stock
    libro.anio = datos.anio
    try:
        return repositorio_libros.guardar(libro, session)
    except IntegrityError as error:
        repositorio_libros.deshacer_cambios(session)
        raise HTTPException(
            status_code=409,
            detail="El ISBN ya está registrado",
        ) from error


def eliminar_libro(libro_id: int, session: Session) -> dict[str, str]:
    libro = repositorio_libros.obtener(libro_id, session)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    if repositorio_prestamos.listar_por_libro(libro_id, session):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un libro con préstamos registrados",
        )
    repositorio_libros.eliminar(libro, session)
    return {"mensaje": "Libro eliminado correctamente"}


def asociar_autor(
    libro_id: int,
    autor_id: int,
    session: Session,
) -> dict[str, str]:
    if repositorio_libros.obtener(libro_id, session) is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    if repositorio_autores.obtener(autor_id, session) is None:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    if repositorio_libros.obtener_asociacion(libro_id, autor_id, session):
        raise HTTPException(
            status_code=409,
            detail="El autor ya está asociado a este libro",
        )
    repositorio_libros.asociar_autor(libro_id, autor_id, session)
    return {"mensaje": "Autor asociado correctamente"}
