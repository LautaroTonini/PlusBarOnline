from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import User


class EmailAlreadyRegistered(Exception):
    pass


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def email_exists(self, email: str) -> bool:
        user_id = self.session.scalar(select(User.id).where(User.email == email))
        return user_id is not None

    def create(self, user: User) -> User:
        email = user.email
        self.session.add(user)
        try:
            self.session.flush()
            self.session.refresh(user)
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            # A concurrent request can insert this email after the initial lookup.
            if self.email_exists(email):
                raise EmailAlreadyRegistered from None
            raise
        return user
