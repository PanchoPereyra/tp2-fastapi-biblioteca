from datetime import date, timedelta

from fastapi import HTTPException
from sqlmodel import Session

from models.libro import Libro
from models.prestamo import Prestamo
from models.schemas import PrestamoCreate
from models.socio import Socio
from repositories import libros as repositorio_libros
from repositories import prestamos as repositorio_prestamos
from repositories import socios as repositorio_socios


def crear_prestamo(datos: PrestamoCreate, session: Session) -> Prestamo:
    socio = repositorio_socios.obtener(datos.socio_id, session)
    if socio is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
    if not socio.activo:
        raise HTTPException(
            status_code=403,
            detail="Un socio inactivo no puede pedir préstamos",
        )

    prestamos_activos = repositorio_prestamos.listar_por_socio(
        socio.id,
        True,
        session,
    )
    if len(prestamos_activos) >= 3:
        raise HTTPException(
            status_code=409,
            detail="El socio ya tiene 3 préstamos activos",
        )

    libro = repositorio_libros.obtener(datos.libro_id, session)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    if libro.stock <= 0:
        raise HTTPException(
            status_code=409,
            detail="No hay ejemplares disponibles",
        )

    hoy = date.today()
    prestamo = Prestamo(
        socio_id=socio.id,
        libro_id=libro.id,
        fecha_prestamo=hoy,
        fecha_vencimiento=hoy + timedelta(days=14),
    )
    libro.stock -= 1
    return repositorio_prestamos.guardar(prestamo, libro, session)


def devolver_prestamo(prestamo_id: int, session: Session) -> Prestamo:
    prestamo = repositorio_prestamos.obtener(prestamo_id, session)
    if prestamo is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    if prestamo.fecha_devolucion is not None:
        raise HTTPException(
            status_code=409,
            detail="El préstamo ya fue devuelto",
        )

    libro = repositorio_libros.obtener(prestamo.libro_id, session)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    hoy = date.today()
    dias_atraso = max(0, (hoy - prestamo.fecha_vencimiento).days)
    prestamo.fecha_devolucion = hoy
    prestamo.multa = 100 * dias_atraso
    libro.stock += 1

    return repositorio_prestamos.guardar(prestamo, libro, session)
