"""Consultas y cambios de socios en la base de datos."""

from sqlmodel import Session, select

from models.socio import Socio


def crear(socio: Socio, session: Session) -> Socio:
    session.add(socio)
    session.commit()
    session.refresh(socio)
    return socio


def listar(session: Session) -> list[Socio]:
    return session.exec(select(Socio)).all()


def obtener(socio_id: int, session: Session) -> Socio | None:
    return session.get(Socio, socio_id)


def guardar(socio: Socio, session: Session) -> Socio:
    session.add(socio)
    session.commit()
    session.refresh(socio)
    return socio


def eliminar(socio: Socio, session: Session) -> None:
    session.delete(socio)
    session.commit()


def deshacer_cambios(session: Session) -> None:
    session.rollback()
