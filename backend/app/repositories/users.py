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

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email))

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def save_profile(self, user: User) -> User:
        user_id, email = user.id, user.email
        try:
            self.session.flush()
            self.session.refresh(user)
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            owner = self.get_by_email(email)
            if owner is not None and owner.id != user_id:
                raise EmailAlreadyRegistered from None
            raise
        return user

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
