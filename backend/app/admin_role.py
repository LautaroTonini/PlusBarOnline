import argparse
from collections.abc import Sequence

from pydantic import TypeAdapter, ValidationError
from sqlalchemy.orm import Session

from .database import engine
from .repositories.users import UserRepository
from .schemas.users import NormalizedEmail


def set_admin_role(session: Session, email: str, *, enabled: bool) -> bool:
    user = UserRepository(session).get_by_email(email)
    if user is None or (enabled and not user.is_active):
        return False
    user.is_admin = enabled
    session.commit()
    return True


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gestiona el rol administrador de una cuenta existente.")
    parser.add_argument("action", choices=("grant", "revoke"))
    parser.add_argument("email", help="Correo de la cuenta existente")
    args = parser.parse_args(argv)
    try:
        email = TypeAdapter(NormalizedEmail).validate_python(args.email)
    except ValidationError:
        parser.error("Ingresá un correo válido.")

    with Session(engine) as session:
        if not set_admin_role(session, email, enabled=args.action == "grant"):
            parser.error("No se encontró una cuenta apta para esta operación.")
    print("Rol actualizado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
