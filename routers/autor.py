
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from database import get_session
from models.autor import Autor
from models.libro_autor import LibroAutor


router = APIRouter(prefix="/autores", tags=["Autores"])


@router.post("/")
def crear_autor(
    autor: Autor,
    session: Session = Depends(get_session),
):
    session.add(autor)
    session.commit()
    session.refresh(autor)

    return autor


@router.get("/")
def listar_autores(
    session: Session = Depends(get_session),
):
    autores = session.exec(
        select(Autor)
    ).all()

    return autores


@router.get("/{autor_id}")
def obtener_autor(
    autor_id: int,
    session: Session = Depends(get_session),
):
    autor = session.get(Autor, autor_id)

    if not autor:
        raise HTTPException(
            status_code=404,
            detail="Autor no encontrado"
        )

    return autor



@router.put("/{autor_id}")
def modificar_autor(
    autor_id: int,
    datos: Autor,
    session: Session = Depends(get_session),
):
    autor = session.get(Autor, autor_id)

    if not autor:
        raise HTTPException(
            status_code=404,
            detail="Autor no encontrado"
        )

    autor.nombre = datos.nombre
    autor.nacionalidad = datos.nacionalidad

    session.add(autor)
    session.commit()
    session.refresh(autor)

    return autor



@router.delete("/{autor_id}")
def eliminar_autor(
    autor_id: int,
    session: Session = Depends(get_session),
):
    autor = session.get(Autor, autor_id)

    if not autor:
        raise HTTPException(
            status_code=404,
            detail="Autor no encontrado"
        )

    asociaciones = session.exec(
        select(LibroAutor).where(LibroAutor.autor_id == autor_id)
    ).all()
    for asociacion in asociaciones:
        session.delete(asociacion)
    session.delete(autor)
    session.commit()

    return {"mensaje": "Autor eliminado correctamente"}
