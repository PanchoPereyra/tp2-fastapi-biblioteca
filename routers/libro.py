from fastapi import APIRouter, Depends
from sqlmodel import Session

from database import get_session
from models.libro import Libro
from models.schemas import LibroPublic
from services import libros as servicio_libros


router = APIRouter(prefix="/libros", tags=["Libros"])


@router.post("/", response_model=LibroPublic, status_code=201)
def crear_libro(
    libro: Libro,
    session: Session = Depends(get_session),
):
    return servicio_libros.crear_libro(libro, session)


@router.get("/", response_model=list[LibroPublic])
def listar_libros(
    disponibles: bool | None = None,
    session: Session = Depends(get_session),
):
    return servicio_libros.listar_libros(disponibles, session)


@router.get("/{libro_id}", response_model=LibroPublic)
def obtener_libro(
    libro_id: int,
    session: Session = Depends(get_session),
):
    return servicio_libros.obtener_libro(libro_id, session)


@router.put("/{libro_id}", response_model=LibroPublic)
def modificar_libro(
    libro_id: int,
    datos: Libro,
    session: Session = Depends(get_session),
):
    return servicio_libros.modificar_libro(libro_id, datos, session)


@router.delete("/{libro_id}")
def eliminar_libro(
    libro_id: int,
    session: Session = Depends(get_session),
):
    return servicio_libros.eliminar_libro(libro_id, session)


@router.post("/{libro_id}/autores/{autor_id}", status_code=201)
def asociar_autor(
    libro_id: int,
    autor_id: int,
    session: Session = Depends(get_session),
):
    return servicio_libros.asociar_autor(libro_id, autor_id, session)
