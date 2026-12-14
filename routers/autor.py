
from fastapi import APIRouter, Depends
from sqlmodel import Session

from database import get_session
from models.autor import Autor
from services import autores as servicio_autores


router = APIRouter(prefix="/autores", tags=["Autores"])


@router.post("/")
def crear_autor(
    autor: Autor,
    session: Session = Depends(get_session),
):
    return servicio_autores.crear_autor(autor, session)


@router.get("/")
def listar_autores(
    session: Session = Depends(get_session),
):
    return servicio_autores.listar_autores(session)


@router.get("/{autor_id}")
def obtener_autor(
    autor_id: int,
    session: Session = Depends(get_session),
):
    return servicio_autores.obtener_autor(autor_id, session)



@router.put("/{autor_id}")
def modificar_autor(
    autor_id: int,
    datos: Autor,
    session: Session = Depends(get_session),
):
    return servicio_autores.modificar_autor(autor_id, datos, session)



@router.delete("/{autor_id}")
def eliminar_autor(
    autor_id: int,
    session: Session = Depends(get_session),
):
    return servicio_autores.eliminar_autor(autor_id, session)
