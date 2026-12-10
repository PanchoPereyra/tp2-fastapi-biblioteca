from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from database import get_session
from models.autor import Autor
from models.libro import Libro
from models.libro_autor import LibroAutor
from models.prestamo import Prestamo
from models.schemas import LibroPublic


router = APIRouter(prefix="/libros", tags=["Libros"])


@router.post("/", response_model=LibroPublic, status_code=201)
def crear_libro(
    libro: Libro,
    session: Session = Depends(get_session),
):
    session.add(libro)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="El ISBN ya está registrado",
        ) from error

    session.refresh(libro)
    return libro


@router.get("/", response_model=list[LibroPublic])
def listar_libros(
    disponibles: bool | None = None,
    session: Session = Depends(get_session),
):
    consulta = select(Libro).options(selectinload(Libro.autores))
    if disponibles is True:
        consulta = consulta.where(Libro.stock > 0)
    return session.exec(consulta).all()


@router.get("/{libro_id}", response_model=LibroPublic)
def obtener_libro(
    libro_id: int,
    session: Session = Depends(get_session),
):
    libro = session.exec(
        select(Libro)
        .where(Libro.id == libro_id)
        .options(selectinload(Libro.autores))
    ).first()
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro


@router.put("/{libro_id}", response_model=LibroPublic)
def modificar_libro(
    libro_id: int,
    datos: Libro,
    session: Session = Depends(get_session),
):
    libro = session.get(Libro, libro_id)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    libro.titulo = datos.titulo
    libro.isbn = datos.isbn
    libro.stock = datos.stock
    libro.anio = datos.anio
    session.add(libro)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="El ISBN ya está registrado",
        ) from error

    session.refresh(libro)
    return libro


@router.delete("/{libro_id}")
def eliminar_libro(
    libro_id: int,
    session: Session = Depends(get_session),
):
    libro = session.get(Libro, libro_id)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    prestamos = session.exec(
        select(Prestamo).where(Prestamo.libro_id == libro_id)
    ).all()
    if prestamos:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un libro con préstamos registrados",
        )

    asociaciones = session.exec(
        select(LibroAutor).where(LibroAutor.libro_id == libro_id)
    ).all()
    for asociacion in asociaciones:
        session.delete(asociacion)
    session.delete(libro)
    session.commit()
    return {"mensaje": "Libro eliminado correctamente"}


@router.post("/{libro_id}/autores/{autor_id}", status_code=201)
def asociar_autor(
    libro_id: int,
    autor_id: int,
    session: Session = Depends(get_session),
):
    libro = session.get(Libro, libro_id)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    autor = session.get(Autor, autor_id)
    if autor is None:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    if session.get(LibroAutor, (libro_id, autor_id)) is not None:
        raise HTTPException(
            status_code=409,
            detail="El autor ya está asociado a este libro",
        )

    session.add(LibroAutor(libro_id=libro_id, autor_id=autor_id))
    session.commit()
    return {"mensaje": "Autor asociado correctamente"}
