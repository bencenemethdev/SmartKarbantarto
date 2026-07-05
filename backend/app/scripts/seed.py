"""Seed demo users and sample tickets."""

import asyncio

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.enums import TicketCategory, TicketPriority, TicketStatus, UserRole
from app.infra.database import async_session_factory
from app.infra.models import Notification, ResolutionNote, TechnicianProfile, Ticket, User
from app.services.ticket_service import AIService, hash_password


async def seed_data(session: AsyncSession) -> None:
    existing = await session.scalar(select(User).limit(1))
    if existing:
        return

    reporter1 = User(
        email="lako1@demo.local",
        password_hash=hash_password("demo1234"),
        name="Kovács Anna",
        role=UserRole.REPORTER.value,
    )
    reporter2 = User(
        email="lako2@demo.local",
        password_hash=hash_password("demo1234"),
        name="Nagy Péter",
        role=UserRole.REPORTER.value,
    )
    tech1 = User(
        email="szerelo1@demo.local",
        password_hash=hash_password("demo1234"),
        name="Varga István",
        role=UserRole.TECHNICIAN.value,
    )
    tech2 = User(
        email="szerelo2@demo.local",
        password_hash=hash_password("demo1234"),
        name="Szabó László",
        role=UserRole.TECHNICIAN.value,
    )
    tech3 = User(
        email="szerelo3@demo.local",
        password_hash=hash_password("demo1234"),
        name="Tóth Géza",
        role=UserRole.TECHNICIAN.value,
    )
    admin = User(
        email="admin@demo.local",
        password_hash=hash_password("demo1234"),
        name="Admin",
        role=UserRole.ADMIN.value,
    )
    session.add_all([reporter1, reporter2, tech1, tech2, tech3, admin])
    await session.flush()

    session.add_all(
        [
            TechnicianProfile(
                user_id=tech1.id,
                max_capacity=5,
                specialties=[TicketCategory.WATER.value, TicketCategory.HEATING.value],
            ),
            TechnicianProfile(
                user_id=tech2.id,
                max_capacity=5,
                specialties=[TicketCategory.ELECTRIC.value, TicketCategory.COMMON_AREA.value],
            ),
            TechnicianProfile(user_id=tech3.id, max_capacity=3, specialties=[]),
        ]
    )

    resolved_ticket = Ticket(
        reporter_id=reporter1.id,
        title="Csöpög a konyhai csap",
        description="A konyhai csap alatt állandóan gyűlik a víz, csöpög a szerelvény.",
        location="A/12",
        category=TicketCategory.WATER.value,
        priority=TicketPriority.MEDIUM.value,
        status=TicketStatus.RESOLVED.value,
        assigned_to=tech1.id,
    )
    session.add(resolved_ticket)
    await session.flush()

    ai = AIService()
    embedding = await ai.embed_text(
        "Csöpög a konyhai csap. Csere a csaptelep gumitömítése, majd ellenőrzés."
    )
    session.add(
        ResolutionNote(
            ticket_id=resolved_ticket.id,
            technician_id=tech1.id,
            note_text="A csaptelep gumitömítését cseréltem, majd 30 percnyi próba alatt nem csöpögött.",
            embedding=embedding,
        )
    )

    session.add_all(
        [
            Ticket(
                reporter_id=reporter2.id,
                title="Nincs fűtés a nappaliban",
                description="A radiátor hideg maradt egész nap, a szomszédoknak van fűtés.",
                location="B/05",
                category=TicketCategory.HEATING.value,
                priority=TicketPriority.HIGH.value,
                status=TicketStatus.ASSIGNED.value,
                assigned_to=tech1.id,
            ),
            Ticket(
                reporter_id=reporter1.id,
                title="Villanykapcsoló nem működik",
                description="A folyosó villanykapcsolója nem kapcsol, sötét marad az emelet.",
                location="C/03",
                category=TicketCategory.ELECTRIC.value,
                priority=TicketPriority.HIGH.value,
                status=TicketStatus.NEW.value,
            ),
        ]
    )
    await session.commit()


async def clear_data(session: AsyncSession) -> None:
    await session.execute(delete(Notification))
    await session.execute(delete(ResolutionNote))
    await session.execute(delete(Ticket))
    await session.execute(delete(TechnicianProfile))
    await session.execute(delete(User))
    await session.commit()


async def seed() -> None:
    async with async_session_factory() as session:
        await seed_data(session)
        print("Seed completed.")


if __name__ == "__main__":
    asyncio.run(seed())
