from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.util.exc import CommandError
from sqlalchemy import CheckConstraint, URL, create_engine, inspect, text
from sqlalchemy.exc import DBAPIError, SQLAlchemyError

from .database import engine
from .models import User


def ensure_database() -> None:
    url = engine.url
    server_url = URL.create(
        url.drivername, username=url.username, password=url.password,
        host=url.host, port=url.port, query=url.query,
    )
    server = create_engine(server_url, isolation_level="AUTOCOMMIT", connect_args={"connect_timeout": 3})
    try:
        with server.connect() as connection:
            schemas = text("SELECT DEFAULT_CHARACTER_SET_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = :name")
            charset = connection.scalar(schemas, {"name": url.database})
            print("Conexión al servidor MySQL verificada.")
            if charset is not None:
                print(f"Se usará el esquema existente, con codificación {charset}.")
                return

            name = connection.dialect.identifier_preparer.quote_identifier(url.database)
            try:
                connection.exec_driver_sql(f"CREATE DATABASE IF NOT EXISTS {name} CHARACTER SET utf8mb4")
            except DBAPIError as error:
                if getattr(error.orig, "args", (None,))[0] in (1044, 1142, 1227):
                    raise RuntimeError("La cuenta MySQL no tiene permiso CREATE para el esquema configurado.") from None
                raise
            print("Esquema disponible. La creación usa utf8mb4.")
    finally:
        server.dispose()


def verify_primary_keys_and_checks(inspector, metadata) -> None:
    for table in metadata.sorted_tables:
        primary_key = inspector.get_pk_constraint(table.name)["constrained_columns"]
        if primary_key != list(table.primary_key.columns.keys()):
            raise RuntimeError(f"Clave primaria inesperada en {table.name}.")
        expected = {check.name for check in table.constraints if isinstance(check, CheckConstraint)}
        actual = {check["name"] for check in inspector.get_check_constraints(table.name)}
        if not expected <= actual:
            raise RuntimeError(f"Faltan restricciones CHECK en {table.name}: {', '.join(sorted(expected - actual))}.")


def main() -> int:
    try:
        ensure_database()
        config = Config(Path(__file__).resolve().parents[1] / "alembic.ini")
        command.upgrade(config, "head")
        print("Migraciones aplicadas hasta head.")
        command.check(config)
        verify_primary_keys_and_checks(inspect(engine), User.metadata)
        print("Tablas, columnas, claves, índices y restricciones verificadas.")
    except SQLAlchemyError as error:
        args = getattr(getattr(error, "orig", None), "args", ())
        code = args[0] if args and isinstance(args[0], int) else "desconocido"
        print(f"Falló una operación de MySQL (código {code}). Revisá la conexión y los permisos del esquema.")
        return 1
    except (CommandError, RuntimeError) as error:
        print(f"No se completó la inicialización: {error}")
        return 1
    finally:
        engine.dispose()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
