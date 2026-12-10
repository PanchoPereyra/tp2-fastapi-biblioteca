from datetime import date, timedelta

from fastapi import HTTPException
from sqlmodel import Session, select

from models.libro import Libro
from models.prestamo import Prestamo
from models.schemas import PrestamoCreate
from models.socio import Socio


def crear_prestamo(datos: PrestamoCreate, session: Session) -> Prestamo:
    socio = session.get(Socio, datos.socio_id)
    if socio is None:
        raise HTTPException(status_code=404, detail="Socio no encontrado")
    if not socio.activo:
        raise HTTPException(
            status_code=403,
            detail="Un socio inactivo no puede pedir préstamos",
        )

    prestamos_activos = session.exec(
        select(Prestamo).where(
            Prestamo.socio_id == socio.id,
            Prestamo.fecha_devolucion.is_(None),
        )
    ).all()
    if len(prestamos_activos) >= 3:
        raise HTTPException(
            status_code=409,
            detail="El socio ya tiene 3 préstamos activos",
        )

    libro = session.get(Libro, datos.libro_id)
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
    session.add(prestamo)
    session.add(libro)
    session.commit()
    session.refresh(prestamo)
    return prestamo


def devolver_prestamo(prestamo_id: int, session: Session) -> Prestamo:
    prestamo = session.get(Prestamo, prestamo_id)
    if prestamo is None:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    if prestamo.fecha_devolucion is not None:
        raise HTTPException(
            status_code=409,
            detail="El préstamo ya fue devuelto",
        )

    libro = session.get(Libro, prestamo.libro_id)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    hoy = date.today()
    dias_atraso = max(0, (hoy - prestamo.fecha_vencimiento).days)
    prestamo.fecha_devolucion = hoy
    prestamo.multa = 100 * dias_atraso
    libro.stock += 1

    session.add(prestamo)
    session.add(libro)
    session.commit()
    session.refresh(prestamo)
    return prestamo
