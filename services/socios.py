from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from models.prestamo import Prestamo
from models.socio import Socio
from repositories import prestamos as repositorio_prestamos
from repositories import socios as repositorio_socios


def crear_socio(socio: Socio, session: Session) -> Socio:
    try:
        return repositorio_socios.crear(socio, session)
    except IntegrityError as error:
        repositorio_socios.deshacer_cambios(session)
        raise HTTPException(
            status_code=409,
            detail="El email ya está registrado",
        ) from error


def listar_socios(session: Session) -> list[Socio]:
    return repositorio_socios.listar(session)


def obtener_socio(socio_id: int, session: Session) -> Socio:
    socio = repositorio_socios.obtener(socio_id, session)
    if socio is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
    return socio


def modificar_socio(socio_id: int, datos: Socio, session: Session) -> Socio:
    socio = obtener_socio(socio_id, session)
    socio.nombre = datos.nombre
    socio.email = datos.email
    socio.activo = datos.activo
    try:
        return repositorio_socios.guardar(socio, session)
    except IntegrityError as error:
        repositorio_socios.deshacer_cambios(session)
        raise HTTPException(
            status_code=409,
            detail="El email ya está registrado",
        ) from error


def eliminar_socio(socio_id: int, session: Session) -> dict[str, str]:
    socio = obtener_socio(socio_id, session)
    if repositorio_prestamos.listar_por_socio(socio_id, False, session):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un socio con préstamos registrados",
        )
    repositorio_socios.eliminar(socio, session)
    return {"mensaje": "Socio eliminado correctamente"}


def listar_prestamos_socio(
    socio_id: int,
    activos: bool,
    session: Session,
) -> list[Prestamo]:
    obtener_socio(socio_id, session)
    return repositorio_prestamos.listar_por_socio(socio_id, activos, session)
