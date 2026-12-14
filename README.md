# Sistema de Biblioteca

Este proyecto es una API para manejar libros, autores, socios y préstamos.
Está hecho con FastAPI, SQLModel y SQLite.

## Qué se puede hacer

- Crear, ver, modificar y borrar autores, libros y socios.
- Asociar varios autores a un libro.
- Ver todos los libros o solo los que tienen stock.
- Registrar préstamos y devoluciones.
- Consultar los préstamos de un socio.

## Estructura principal

```text
tp2-fastapi-biblioteca/
├── main.py                 # Inicia la API y registra las rutas
├── database.py             # Configura SQLite y entrega sesiones
├── models/                 # Modelos y datos de entrada y salida
│   ├── autor.py
│   ├── libro.py
│   ├── libro_autor.py
│   ├── prestamo.py
│   ├── schemas.py
│   └── socio.py
├── repositories/           # Consultas y cambios en la base de datos
│   ├── autores.py
│   ├── libros.py
│   ├── prestamos.py
│   └── socios.py
├── routers/                # Reciben las peticiones HTTP
│   ├── autor.py
│   ├── libro.py
│   ├── prestamo.py
│   └── socio.py
├── services/               # Reglas y validaciones de la aplicación
│   ├── autores.py          # Validaciones y operaciones de autores
│   ├── libros.py           # Validaciones y operaciones de libros
│   ├── prestamos.py        # Reglas para crear y devolver préstamos
│   └── socios.py           # Validaciones y operaciones de socios
├── tests/
│   └── test_api.py         # Pruebas de la API y sus reglas
├── pyproject.toml          # Dependencias y configuración
├── uv.lock                 # Versiones exactas de las dependencias
└── README.md
```

## Cómo se organiza el código

Cada parte tiene una tarea distinta:

- **Routers:** reciben las peticiones y llaman a los services.
- **Services:** revisan las reglas del sistema, por ejemplo, que un socio no
  tenga más de tres préstamos activos.
- **Repositories:** buscan, guardan, modifican y eliminan datos en la base.
- **Models:** representan los datos que se guardan y se envían en las respuestas.
- **`database.py`:** configura SQLite y proporciona la sesión que se usa para
  trabajar con la base.

Por ejemplo, al registrar un préstamo, el router recibe los datos, el service
valida las reglas y el repository guarda el préstamo y actualiza el stock.
Así, las consultas a la base quedan separadas de las reglas de la aplicación.

## Requisitos

- Python 3.12 o superior.
- `uv` para instalar las dependencias y ejecutar el proyecto.

Si todavía no tenés `uv`, instalalo una vez desde PowerShell:

```powershell
py -m pip install uv
```

## Instalar y ejecutar

Abrí PowerShell en la carpeta principal del proyecto e instalá las dependencias:

```powershell
uv sync
```

Después, iniciá la API:

```powershell
uv run uvicorn main:app --reload
```

La API estará en <http://127.0.0.1:8000>. Para ver y probar las rutas desde el
navegador, entrá a <http://127.0.0.1:8000/docs>.

La base de datos `biblioteca.db` se crea automáticamente al iniciar la API.
Para detenerla, presioná `Ctrl+C` en la terminal.

## Rutas principales

### Autores

- `POST /autores/`: crear un autor.
- `GET /autores/`: ver todos los autores.
- `GET /autores/{autor_id}`: ver un autor.
- `PUT /autores/{autor_id}`: modificar un autor.
- `DELETE /autores/{autor_id}`: borrar un autor.

### Libros

- `POST /libros/`: crear un libro.
- `GET /libros/`: ver todos los libros.
- `GET /libros/?disponibles=true`: ver solo los libros con stock.
- `GET /libros/{libro_id}`: ver un libro y sus autores.
- `PUT /libros/{libro_id}`: modificar un libro.
- `DELETE /libros/{libro_id}`: borrar un libro.
- `POST /libros/{libro_id}/autores/{autor_id}`: asociar un autor a un libro.

### Socios

- `POST /socios/`: crear un socio.
- `GET /socios/`: ver todos los socios.
- `GET /socios/{socio_id}`: ver un socio.
- `PUT /socios/{socio_id}`: modificar un socio.
- `DELETE /socios/{socio_id}`: borrar un socio.
- `GET /socios/{socio_id}/prestamos`: ver todos sus préstamos.
- `GET /socios/{socio_id}/prestamos?activos=true`: ver solo los préstamos que
  todavía no fueron devueltos.

### Préstamos

- `POST /prestamos/`: registrar un préstamo. Hay que enviar el socio y el libro:

  ```json
  {
    "socio_id": 1,
    "libro_id": 1
  }
  ```

- `POST /prestamos/{prestamo_id}/devolucion`: registrar la devolución de un
  préstamo.

La fecha del préstamo y la de vencimiento se completan automáticamente. El
vencimiento es 14 días después de la fecha del préstamo.

## Reglas de negocio

| Regla | Qué pasa si no se cumple |
|---|---|
| Un socio puede tener hasta 3 préstamos activos. | `409` |
| No se presta un libro sin stock; al prestar se descuenta 1. | `409` |
| Un socio inactivo no puede pedir préstamos. | `403` |
| El plazo del préstamo es de 14 días. | No aplica |
| Al devolver se repone el stock y se calcula la multa: $100 por cada día de atraso. | No aplica |
| No se puede devolver un préstamo ya devuelto. | `409` |
| Si el recurso no existe. | `404` |
| Si el ISBN o el email ya están registrados. | `409` |

Las reglas de la aplicación están en `services/`. Las consultas y los cambios
en la base de datos están en `repositories/`.

## Ejecutar los tests

Los tests usan una base de datos en memoria, así que no modifican `biblioteca.db`.

Para correr los tests:

```powershell
uv run pytest
```

Para ver la cobertura del código:

```powershell
uv run pytest --cov=main --cov=routers --cov=services --cov=repositories --cov=models --cov-report=term-missing
```

El TP pide una cobertura de al menos el 80 %. Para que el comando también
compruebe ese mínimo y termine con error si no se alcanza:

```powershell
uv run pytest --cov=main --cov=routers --cov=services --cov=repositories --cov=models --cov-report=term-missing --cov-fail-under=80
```
