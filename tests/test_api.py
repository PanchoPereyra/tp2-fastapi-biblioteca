from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from database import get_session
from main import app


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(test_engine)

    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    test_client = TestClient(app)
    yield test_client
    app.dependency_overrides.clear()
    test_engine.dispose()


def crear_socio(
    client: TestClient,
    email: str = "ana@example.com",
    activo: bool = True,
) -> int:
    response = client.post(
        "/socios/",
        json={"nombre": "Ana", "email": email, "activo": activo},
    )
    assert response.status_code == 201
    return response.json()["id"]


def crear_libro(
    client: TestClient,
    isbn: str = "978-0000000001",
    stock: int = 5,
) -> int:
    response = client.post(
        "/libros/",
        json={
            "titulo": "Libro de prueba",
            "isbn": isbn,
            "stock": stock,
            "anio": 2020,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_socio_crud_y_email_duplicado(client: TestClient):
    socio_id = crear_socio(client)

    assert client.get("/socios/").status_code == 200
    assert client.get(f"/socios/{socio_id}").json()["nombre"] == "Ana"
    assert client.put(
        f"/socios/{socio_id}",
        json={
            "nombre": "Ana Actualizada",
            "email": "ana@example.com",
            "activo": False,
        },
    ).json()["activo"] is False
    assert client.post(
        "/socios/",
        json={"nombre": "Otra", "email": "ana@example.com", "activo": True},
    ).status_code == 409
    assert client.delete(f"/socios/{socio_id}").status_code == 200
    assert client.get(f"/socios/{socio_id}").status_code == 404


def test_libros_disponibles_y_relacion_con_autores(client: TestClient):
    libro_id = crear_libro(client)
    sin_stock_id = crear_libro(client, "978-0000000002", stock=0)
    autor = client.post(
        "/autores/",
        json={"nombre": "Autora", "nacionalidad": "Argentina"},
    ).json()

    assert client.post(
        f"/libros/{libro_id}/autores/{autor['id']}"
    ).status_code == 201
    assert client.post(
        f"/libros/{libro_id}/autores/{autor['id']}"
    ).status_code == 409

    disponibles = client.get("/libros/?disponibles=true").json()
    assert [libro["id"] for libro in disponibles] == [libro_id]
    assert disponibles[0]["autores"] == [autor]
    assert client.get(f"/libros/{sin_stock_id}").json()["autores"] == []


def test_isbn_duplicado_y_recursos_inexistentes(client: TestClient):
    crear_libro(client)
    assert client.post(
        "/libros/",
        json={
            "titulo": "Otro",
            "isbn": "978-0000000001",
            "stock": 1,
            "anio": 2021,
        },
    ).status_code == 409
    assert client.get("/libros/999").status_code == 404
    assert client.put(
        "/libros/999",
        json={
            "titulo": "Otro",
            "isbn": "978-0000000009",
            "stock": 1,
            "anio": 2021,
        },
    ).status_code == 404
    assert client.delete("/libros/999").status_code == 404


def test_crear_prestamo_descontar_stock_y_vencimiento(client: TestClient):
    socio_id = crear_socio(client)
    libro_id = crear_libro(client)

    response = client.post(
        "/prestamos/",
        json={"socio_id": socio_id, "libro_id": libro_id},
    )

    assert response.status_code == 201
    prestamo = response.json()
    assert prestamo["fecha_prestamo"] == date.today().isoformat()
    assert prestamo["fecha_vencimiento"] == (
        date.today() + timedelta(days=14)
    ).isoformat()
    assert client.get(f"/libros/{libro_id}").json()["stock"] == 4
    assert len(
        client.get(f"/socios/{socio_id}/prestamos?activos=true").json()
    ) == 1


def test_prestamo_rechaza_socio_inactivo_sin_stock_y_faltantes(
    client: TestClient,
):
    inactivo_id = crear_socio(client, "inactivo@example.com", activo=False)
    sin_stock_id = crear_libro(client, "978-0000000003", stock=0)

    assert client.post(
        "/prestamos/",
        json={"socio_id": inactivo_id, "libro_id": sin_stock_id},
    ).status_code == 403
    activo_id = crear_socio(client, "activo@example.com")
    assert client.post(
        "/prestamos/",
        json={"socio_id": activo_id, "libro_id": sin_stock_id},
    ).status_code == 409
    assert client.post(
        "/prestamos/",
        json={"socio_id": 999, "libro_id": sin_stock_id},
    ).status_code == 404
    assert client.post(
        "/prestamos/",
        json={"socio_id": activo_id, "libro_id": 999},
    ).status_code == 404
    assert client.post("/prestamos/999/devolucion").status_code == 404


def test_limite_de_tres_prestamos_activos(client: TestClient):
    socio_id = crear_socio(client)
    libro_ids = [
        crear_libro(client, f"978-000000000{number}", stock=1)
        for number in range(4, 8)
    ]

    for libro_id in libro_ids[:3]:
        assert client.post(
            "/prestamos/",
            json={"socio_id": socio_id, "libro_id": libro_id},
        ).status_code == 201

    assert client.post(
        "/prestamos/",
        json={"socio_id": socio_id, "libro_id": libro_ids[3]},
    ).status_code == 409
    assert client.get(f"/libros/{libro_ids[3]}").json()["stock"] == 1


def test_devolucion_a_tiempo_repone_stock_y_no_se_repite(client: TestClient):
    socio_id = crear_socio(client)
    libro_id = crear_libro(client, stock=1)
    prestamo = client.post(
        "/prestamos/",
        json={"socio_id": socio_id, "libro_id": libro_id},
    ).json()

    devolucion = client.post(
        f"/prestamos/{prestamo['id']}/devolucion"
    )

    assert devolucion.status_code == 200
    assert devolucion.json()["multa"] == 0
    assert client.get(f"/libros/{libro_id}").json()["stock"] == 1
    assert client.post(
        f"/prestamos/{prestamo['id']}/devolucion"
    ).status_code == 409
    assert client.get(f"/socios/{socio_id}/prestamos?activos=true").json() == []
    assert len(client.get(f"/socios/{socio_id}/prestamos").json()) == 1


def test_devolucion_con_atraso_calcula_multa(client: TestClient, monkeypatch):
    import services.prestamos as servicio_prestamos

    class FechaFija(date):
        actual = date(2030, 1, 1)

        @classmethod
        def today(cls):
            return cls.actual

    monkeypatch.setattr(servicio_prestamos, "date", FechaFija)
    socio_id = crear_socio(client)
    libro_id = crear_libro(client, stock=1)
    prestamo = client.post(
        "/prestamos/",
        json={"socio_id": socio_id, "libro_id": libro_id},
    ).json()

    FechaFija.actual += timedelta(days=20)
    devolucion = client.post(
        f"/prestamos/{prestamo['id']}/devolucion"
    )

    assert devolucion.status_code == 200
    assert devolucion.json()["multa"] == 600
