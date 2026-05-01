from sqlalchemy import Column, Integer, String, DateTime

from app.models.core import TimestampMixin, Base


class User(TimestampMixin, Base):
    __repr_name__ = "Пользователь"
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    max_id = Column(String, unique=True, comment="ID Max аккаунта пользователя", nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=True)
    phone = Column(String, unique=True, comment="Номер телефона пользователя")
    access_token = Column(String, nullable=True)
    refresh_token = Column(String, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
