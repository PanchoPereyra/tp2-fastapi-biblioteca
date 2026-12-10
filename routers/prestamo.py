from fastapi import APIRouter, Depends
from sqlmodel import Session

from database import get_session
from models.schemas import PrestamoCreate, PrestamoPublic
from services.prestamos import crear_prestamo, devolver_prestamo


router = APIRouter(prefix="/prestamos", tags=["Prestamos"])


@router.post("/", response_model=PrestamoPublic, status_code=201)
def registrar_prestamo(
    datos: PrestamoCreate,
    session: Session = Depends(get_session),
):
    return crear_prestamo(datos, session)


@router.post("/{prestamo_id}/devolucion", response_model=PrestamoPublic)
def registrar_devolucion(
    prestamo_id: int,
    session: Session = Depends(get_session),
):
    return devolver_prestamo(prestamo_id, session)
