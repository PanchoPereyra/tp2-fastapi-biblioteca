"""Consultas y cambios de libros y sus autores en la base de datos."""

from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from models.libro import Libro
from models.libro_autor import LibroAutor


def crear(libro: Libro, session: Session) -> Libro:
    session.add(libro)
    session.commit()
    session.refresh(libro)
    return libro


def listar(disponibles: bool | None, session: Session) -> list[Libro]:
    consulta = select(Libro).options(selectinload(Libro.autores))
    if disponibles is True:
        consulta = consulta.where(Libro.stock > 0)
    return session.exec(consulta).all()


def obtener(libro_id: int, session: Session) -> Libro | None:
    return session.get(Libro, libro_id)


def obtener_con_autores(libro_id: int, session: Session) -> Libro | None:
    consulta = (
        select(Libro)
        .where(Libro.id == libro_id)
        .options(selectinload(Libro.autores))
    )
    return session.exec(consulta).first()


def guardar(libro: Libro, session: Session) -> Libro:
    session.add(libro)
    session.commit()
    session.refresh(libro)
    return libro


def eliminar(libro: Libro, session: Session) -> None:
    asociaciones = session.exec(
        select(LibroAutor).where(LibroAutor.libro_id == libro.id)
    ).all()
    for asociacion in asociaciones:
        session.delete(asociacion)
    session.delete(libro)
    session.commit()


def obtener_asociacion(
    libro_id: int,
    autor_id: int,
    session: Session,
) -> LibroAutor | None:
    return session.get(LibroAutor, (libro_id, autor_id))


def asociar_autor(
    libro_id: int,
    autor_id: int,
    session: Session,
) -> None:
    session.add(LibroAutor(libro_id=libro_id, autor_id=autor_id))
    session.commit()


def deshacer_cambios(session: Session) -> None:
    session.rollback()
