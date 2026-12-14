from fastapi import HTTPException
from sqlmodel import Session

from models.autor import Autor
from repositories import autores as repositorio_autores


def crear_autor(autor: Autor, session: Session) -> Autor:
    return repositorio_autores.crear(autor, session)


def listar_autores(session: Session) -> list[Autor]:
    return repositorio_autores.listar(session)


def obtener_autor(autor_id: int, session: Session) -> Autor:
    autor = repositorio_autores.obtener(autor_id, session)
    if autor is None:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return autor


def modificar_autor(autor_id: int, datos: Autor, session: Session) -> Autor:
    autor = obtener_autor(autor_id, session)
    autor.nombre = datos.nombre
    autor.nacionalidad = datos.nacionalidad
    return repositorio_autores.guardar(autor, session)


def eliminar_autor(autor_id: int, session: Session) -> dict[str, str]:
    autor = obtener_autor(autor_id, session)
    repositorio_autores.eliminar(autor, session)
    return {"mensaje": "Autor eliminado correctamente"}
