# Nos permite abrir una sesión para consultar, insertar, modificar o eliminar registros de la base de datos.
from sqlmodel import SQLModel, create_engine, Session

# Dirección de la base de datos SQLite
DATABASE_URL = "sqlite:///biblioteca.db"

# Configuración del motor de base de datos
engine = create_engine(
    DATABASE_URL,
    echo=True,
    connect_args={"check_same_thread": False}
)


# Función para obtener una sesión de base de datos
def get_session():
    with Session(engine) as session:
        yield session
