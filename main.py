
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import SQLModel

from database import engine

from models.autor import Autor
from models.libro import Libro
from models.socio import Socio
from models.libro_autor import LibroAutor
from models.prestamo import Prestamo

from routers.autor import router as autor_router
from routers.libro import router as libro_router
from routers.prestamo import router as prestamo_router
from routers.socio import router as socio_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)

# Registra el router de autores
app.include_router(autor_router)
app.include_router(libro_router)
app.include_router(socio_router)
app.include_router(prestamo_router)

@app.get("/")
def inicio():
    return {"mensaje": "API de Biblioteca funcionando"}
