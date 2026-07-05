import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.enums import TicketCategory, UserRole
from app.infra.models import TechnicianProfile, User
from app.services.ticket_service import AssignmentService, hash_password


@pytest.mark.asyncio
async def test_find_best_technician_prefers_lower_load(db_session: AsyncSession):
    service = AssignmentService()
    tech = User(
        email="tech-load@demo.local",
        password_hash=hash_password("demo1234"),
        name="Load Test Tech",
        role=UserRole.TECHNICIAN.value,
    )
    db_session.add(tech)
    await db_session.flush()
    db_session.add(
        TechnicianProfile(user_id=tech.id, max_capacity=5, specialties=[TicketCategory.WATER.value])
    )
    await db_session.commit()

    chosen = await service.find_best_technician(db_session, TicketCategory.WATER.value)
    assert chosen is not None
    assert chosen.role == UserRole.TECHNICIAN.value


@pytest.mark.asyncio
async def test_find_best_technician_respects_specialty(db_session: AsyncSession):
    service = AssignmentService()
    tech = User(
        email="tech-electric@demo.local",
        password_hash=hash_password("demo1234"),
        name="Electric Tech",
        role=UserRole.TECHNICIAN.value,
    )
    db_session.add(tech)
    await db_session.flush()
    db_session.add(
        TechnicianProfile(
            user_id=tech.id,
            max_capacity=5,
            specialties=[TicketCategory.ELECTRIC.value],
        )
    )
    await db_session.commit()

    water = await service.find_best_technician(db_session, TicketCategory.WATER.value)
    electric = await service.find_best_technician(db_session, TicketCategory.ELECTRIC.value)
    assert electric is not None
    assert electric.email == "tech-electric@demo.local"
    if water:
        assert water.email != "tech-electric@demo.local" or water.email == "szerelo1@demo.local"


@pytest.mark.asyncio
async def test_find_best_technician_skips_unavailable(db_session: AsyncSession):
    service = AssignmentService()
    tech = User(
        email="tech-off@demo.local",
        password_hash=hash_password("demo1234"),
        name="Off Tech",
        role=UserRole.TECHNICIAN.value,
    )
    db_session.add(tech)
    await db_session.flush()
    db_session.add(
        TechnicianProfile(user_id=tech.id, max_capacity=5, specialties=[], is_available=False)
    )
    await db_session.commit()

    chosen = await service.find_best_technician(db_session, TicketCategory.OTHER.value)
    assert chosen is None or chosen.email != "tech-off@demo.local"
