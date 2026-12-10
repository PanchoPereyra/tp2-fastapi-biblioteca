from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from database import get_session
from models.prestamo import Prestamo
from models.schemas import PrestamoPublic
from models.socio import Socio


router = APIRouter(prefix="/socios", tags=["Socios"])


@router.post("/", status_code=201)
def crear_socio(
    socio: Socio,
    session: Session = Depends(get_session),
):
    session.add(socio)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="El email ya está registrado",
        ) from error

    session.refresh(socio)
    return socio


@router.get("/")
def listar_socios(session: Session = Depends(get_session)):
    return session.exec(select(Socio)).all()


@router.get("/{socio_id}")
def obtener_socio(
    socio_id: int,
    session: Session = Depends(get_session),
):
    socio = session.get(Socio, socio_id)
    if socio is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
    return socio


@router.put("/{socio_id}")
def modificar_socio(
    socio_id: int,
    datos: Socio,
    session: Session = Depends(get_session),
):
    socio = session.get(Socio, socio_id)
    if socio is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")

    socio.nombre = datos.nombre
    socio.email = datos.email
    socio.activo = datos.activo
    session.add(socio)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="El email ya está registrado",
        ) from error

    session.refresh(socio)
    return socio


@router.delete("/{socio_id}")
def eliminar_socio(
    socio_id: int,
    session: Session = Depends(get_session),
):
    socio = session.get(Socio, socio_id)
    if socio is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")

    prestamos = session.exec(
        select(Prestamo).where(Prestamo.socio_id == socio_id)
    ).all()
    if prestamos:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un socio con préstamos registrados",
        )

    session.delete(socio)
    session.commit()
    return {"mensaje": "Socio eliminado correctamente"}


@router.get(
    "/{socio_id}/prestamos",
    response_model=list[PrestamoPublic],
)
def listar_prestamos_socio(
    socio_id: int,
    activos: bool = False,
    session: Session = Depends(get_session),
):
    if session.get(Socio, socio_id) is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")

    consulta = select(Prestamo).where(Prestamo.socio_id == socio_id)
    if activos:
        consulta = consulta.where(Prestamo.fecha_devolucion.is_(None))
    return session.exec(consulta).all()
