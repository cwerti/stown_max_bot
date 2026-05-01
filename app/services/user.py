from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.general import User

async def get_user_by_max_id(session: AsyncSession, max_id: str) -> User | None:
    stmt = select(User).where(User.max_id == max_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(
    session: AsyncSession, 
    max_id: str, 
    first_name: str, 
    last_name: str | None = None, 
    phone: str | None = None
) -> User:
    user = User(
        max_id=max_id,
        first_name=first_name,
        last_name=last_name,
        phone=phone
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

async def update_user_phone(session: AsyncSession, user_id: int, phone: str) -> None:
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if user:
        user.phone = phone
        await session.commit()
