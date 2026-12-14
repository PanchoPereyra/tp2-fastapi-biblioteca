from fastapi import APIRouter, Depends
from sqlmodel import Session

from database import get_session
from models.schemas import PrestamoPublic
from models.socio import Socio
from services import socios as servicio_socios


router = APIRouter(prefix="/socios", tags=["Socios"])


@router.post("/", status_code=201)
def crear_socio(
    socio: Socio,
    session: Session = Depends(get_session),
):
    return servicio_socios.crear_socio(socio, session)


@router.get("/")
def listar_socios(session: Session = Depends(get_session)):
    return servicio_socios.listar_socios(session)


@router.get("/{socio_id}")
def obtener_socio(
    socio_id: int,
    session: Session = Depends(get_session),
):
    return servicio_socios.obtener_socio(socio_id, session)


@router.put("/{socio_id}")
def modificar_socio(
    socio_id: int,
    datos: Socio,
    session: Session = Depends(get_session),
):
    return servicio_socios.modificar_socio(socio_id, datos, session)


@router.delete("/{socio_id}")
def eliminar_socio(
    socio_id: int,
    session: Session = Depends(get_session),
):
    return servicio_socios.eliminar_socio(socio_id, session)


@router.get(
    "/{socio_id}/prestamos",
    response_model=list[PrestamoPublic],
)
def listar_prestamos_socio(
    socio_id: int,
    activos: bool = False,
    session: Session = Depends(get_session),
):
    return servicio_socios.listar_prestamos_socio(
        socio_id,
        activos,
        session,
    )
