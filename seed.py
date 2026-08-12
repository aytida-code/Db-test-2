# Seed the database with demo users and multiplication-table queries.
import asyncio

from dotenv import load_dotenv
load_dotenv('.env_0b7c106d-9595-4ce2-b3cc-0b7ff444a228', override=True)

from sqlalchemy import select

from app.core.security import get_password_hash
from app.database import AsyncSessionLocal, Base, engine
from app.models import MultiplicationQuery, UserAccount
from app.routers.tables import build_table


async def seed() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        existing_users = await db.execute(select(UserAccount))
        if len(existing_users.scalars().all()) == 0:
            users = [
                UserAccount(email="demo1@example.com", hashed_password=get_password_hash("password123")),
                UserAccount(email="demo2@example.com", hashed_password=get_password_hash("password123")),
                UserAccount(email="demo3@example.com", hashed_password=get_password_hash("password123")),
            ]
            db.add_all(users)
            await db.flush()
            for idx, user in enumerate(users, start=1):
                for number in (idx, idx + 3):
                    db.add(MultiplicationQuery(number=number, table_values=build_table(number), owner_id=user.id))
            await db.commit()

        query_rows = await db.execute(select(MultiplicationQuery))
        user_rows = await db.execute(select(UserAccount))
        print(f"Seed complete: {len(user_rows.scalars().all())} users, {len(query_rows.scalars().all())} table queries")


if __name__ == "__main__":
    asyncio.run(seed())
