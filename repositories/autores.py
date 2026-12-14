"""Consultas y cambios de autores en la base de datos."""

from sqlmodel import Session, select

from models.autor import Autor
from models.libro_autor import LibroAutor


def crear(autor: Autor, session: Session) -> Autor:
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


def listar(session: Session) -> list[Autor]:
    return session.exec(select(Autor)).all()


def obtener(autor_id: int, session: Session) -> Autor | None:
    return session.get(Autor, autor_id)


def guardar(autor: Autor, session: Session) -> Autor:
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


def eliminar(autor: Autor, session: Session) -> None:
    asociaciones = session.exec(
        select(LibroAutor).where(LibroAutor.autor_id == autor.id)
    ).all()
    for asociacion in asociaciones:
        session.delete(asociacion)
    session.delete(autor)
    session.commit()
