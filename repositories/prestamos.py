"""Consultas y cambios de préstamos en la base de datos."""

from sqlmodel import Session, select

from models.libro import Libro
from models.prestamo import Prestamo


def obtener(prestamo_id: int, session: Session) -> Prestamo | None:
    return session.get(Prestamo, prestamo_id)


def listar_por_socio(
    socio_id: int,
    activos: bool,
    session: Session,
) -> list[Prestamo]:
    consulta = select(Prestamo).where(Prestamo.socio_id == socio_id)
    if activos:
        consulta = consulta.where(Prestamo.fecha_devolucion.is_(None))
    return session.exec(consulta).all()


def listar_por_libro(libro_id: int, session: Session) -> list[Prestamo]:
    consulta = select(Prestamo).where(Prestamo.libro_id == libro_id)
    return session.exec(consulta).all()


def guardar(prestamo: Prestamo, libro: Libro, session: Session) -> Prestamo:
    session.add(prestamo)
    session.add(libro)
    session.commit()
    session.refresh(prestamo)
    return prestamo
