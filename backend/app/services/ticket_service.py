import asyncio
import json
import logging
import math
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.domain.enums import (
    ACTIVE_TICKET_STATUSES,
    TicketCategory,
    TicketPriority,
    TicketStatus,
    UserRole,
)
from app.infra.models import Notification, ResolutionNote, TechnicianProfile, Ticket, User

UTC = timezone.utc

logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: int, role: str) -> str:
    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])


class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, field: str | None = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.field = field


class ClassificationResult:
    def __init__(
        self,
        category: str,
        priority: str,
        summary: str,
        confidence: float,
        source: str,
    ):
        self.category = category
        self.priority = priority
        self.summary = summary
        self.confidence = confidence
        self.source = source

    def to_metadata(self) -> dict:
        return {
            "category": self.category,
            "priority": self.priority,
            "summary": self.summary,
            "confidence": self.confidence,
            "source": self.source,
        }


KEYWORD_RULES: list[tuple[str, TicketCategory, TicketPriority]] = [
    ("fűt", TicketCategory.HEATING, TicketPriority.HIGH),
    ("meleg", TicketCategory.HEATING, TicketPriority.HIGH),
    ("csöp", TicketCategory.WATER, TicketPriority.MEDIUM),
    ("víz", TicketCategory.WATER, TicketPriority.MEDIUM),
    ("csap", TicketCategory.WATER, TicketPriority.MEDIUM),
    ("villany", TicketCategory.ELECTRIC, TicketPriority.HIGH),
    ("áram", TicketCategory.ELECTRIC, TicketPriority.HIGH),
    ("lift", TicketCategory.COMMON_AREA, TicketPriority.URGENT),
    ("közös", TicketCategory.COMMON_AREA, TicketPriority.MEDIUM),
]


def classify_with_rules(title: str, description: str) -> ClassificationResult:
    text = f"{title} {description}".lower()
    for keyword, category, priority in KEYWORD_RULES:
        if keyword in text:
            return ClassificationResult(
                category=category.value,
                priority=priority.value,
                summary=f"Szabály alapú osztályozás: {category.value}",
                confidence=0.6,
                source="rules",
            )
    return ClassificationResult(
        category=TicketCategory.OTHER.value,
        priority=TicketPriority.MEDIUM.value,
        summary="Általános karbantartási bejelentés",
        confidence=0.5,
        source="rules",
    )


class AIService:
    async def classify(self, title: str, description: str, location: str) -> ClassificationResult:
        if not settings.ai_classification_enabled or not settings.gemini_api_key:
            return classify_with_rules(title, description)

        try:
            from google import genai

            client = genai.Client(api_key=settings.gemini_api_key)
            prompt = (
                "Classify this building maintenance ticket. Return ONLY valid JSON with keys: "
                "category (WATER|HEATING|ELECTRIC|COMMON_AREA|OTHER), "
                "priority (LOW|MEDIUM|HIGH|URGENT), summary (string), confidence (0-1). "
                f"Title: {title}. Description: {description}. Location code: {location}."
            )
            response = await asyncio.to_thread(
                client.models.generate_content,
                model=settings.gemini_model,
                contents=prompt,
            )
            text = (response.text or "").strip()
            if not text:
                raise ValueError("Gemini returned an empty classification response")
            if text.startswith("```"):
                text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            data = json.loads(text)
            category = data.get("category", TicketCategory.OTHER.value)
            priority = data.get("priority", TicketPriority.MEDIUM.value)
            confidence = float(data.get("confidence", 0.8))
            if category not in {item.value for item in TicketCategory}:
                raise ValueError("Gemini returned an unknown category")
            if priority not in {item.value for item in TicketPriority}:
                raise ValueError("Gemini returned an unknown priority")
            if not 0 <= confidence <= 1:
                raise ValueError("Gemini returned an invalid confidence")
            return ClassificationResult(
                category=category,
                priority=priority,
                summary=str(data.get("summary", title))[:1000],
                confidence=confidence,
                source="gemini",
            )
        except Exception as exc:
            logger.warning("AI classification failed, using fallback: %s", exc)
            return classify_with_rules(title, description)

    async def embed_text(
        self,
        text: str,
        task_type: str = "RETRIEVAL_QUERY",
        title: str | None = None,
    ) -> list[float] | None:
        if not settings.gemini_api_key:
            return None

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.gemini_api_key)
            result = await asyncio.to_thread(
                client.models.embed_content,
                model=settings.gemini_embedding_model,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    title=title,
                    output_dimensionality=768,
                ),
            )
            values = result.embeddings[0].values
            if len(values) != 768:
                logger.error("Embedding model returned %s dimensions; expected 768", len(values))
                return None
            norm = math.sqrt(sum(value * value for value in values))
            if norm == 0:
                return None
            return [value / norm for value in values]
        except Exception as exc:
            logger.warning("Embedding unavailable: %s", exc)
            return None


class AssignmentService:
    async def find_best_technician(self, session: AsyncSession, category: str) -> User | None:
        stmt = (
            select(User, TechnicianProfile)
            .join(TechnicianProfile, TechnicianProfile.user_id == User.id)
            .where(User.role == UserRole.TECHNICIAN.value, TechnicianProfile.is_available.is_(True))
        )
        rows = (await session.execute(stmt)).all()
        candidates: list[tuple[User, TechnicianProfile, int]] = []

        for user, profile in rows:
            if profile.specialties and category not in profile.specialties:
                continue
            active_count = await session.scalar(
                select(func.count())
                .select_from(Ticket)
                .where(
                    Ticket.assigned_to == user.id,
                    Ticket.status.in_(list(ACTIVE_TICKET_STATUSES)),
                )
            )
            active_count = active_count or 0
            if active_count < profile.max_capacity:
                candidates.append((user, profile, active_count))

        if not candidates:
            return None

        candidates.sort(key=lambda item: (item[2], item[1].last_assigned_at or datetime.min.replace(tzinfo=UTC)))
        return candidates[0][0]


class SimilarCaseService:
    async def find_similar(
        self,
        session: AsyncSession,
        category: str,
        title: str,
        description: str,
        limit: int = 3,
    ) -> list[dict]:
        ai = AIService()
        query_embedding = await ai.embed_text(f"{title}. {description}", task_type="RETRIEVAL_QUERY")
        if not query_embedding:
            return []

        stmt = (
            select(ResolutionNote, Ticket)
            .join(Ticket, Ticket.id == ResolutionNote.ticket_id)
            .where(
                Ticket.category == category,
                ResolutionNote.embedding.is_not(None),
                ResolutionNote.embedding_model == settings.gemini_embedding_model,
            )
            .order_by(ResolutionNote.embedding.cosine_distance(query_embedding))
            .limit(limit)
        )
        rows = (await session.execute(stmt)).all()
        results = []
        for note, ticket in rows:
            similarity = 1.0 - _cosine_distance(note.embedding, query_embedding)
            results.append(
                {
                    "ticket_id": ticket.id,
                    "title": ticket.title,
                    "note_text": note.note_text,
                    "similarity": round(similarity, 3),
                }
            )
        return results


def _cosine_distance(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(x * x for x in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 1.0
    return 1.0 - (dot / (norm_a * norm_b))


class NotificationService:
    async def send_assignment_email(
        self,
        session: AsyncSession,
        ticket: Ticket,
        technician: User,
        similar_cases: list[dict],
    ) -> Notification:
        body_lines = [
            f"Új jegy hozzárendelve: #{ticket.id}",
            f"Cím: {ticket.title}",
            f"Kategória: {ticket.category} | Prioritás: {ticket.priority}",
            f"Helyszín: {ticket.location}",
            f"Leírás: {ticket.description}",
            "",
        ]
        if similar_cases:
            body_lines.append("Korábbi hasonló esetek:")
            for case in similar_cases:
                body_lines.append(f"- #{case['ticket_id']} {case['title']}: {case['note_text'][:200]}")
        body = "\n".join(body_lines)

        notification = Notification(
            ticket_id=ticket.id,
            recipient_id=technician.id,
            channel="email",
            status="pending",
            payload={"subject": f"Új jegy #{ticket.id}", "body": body},
        )
        session.add(notification)
        await session.flush()

        try:
            await self._send_smtp(technician.email, f"Új jegy #{ticket.id}", body)
            notification.status = "sent"
            notification.sent_at = datetime.now(UTC)
        except Exception as exc:
            logger.error("Email send failed: %s", exc)
            notification.status = "failed"

        return notification

    async def _send_smtp(self, to_email: str, subject: str, body: str) -> None:
        from email.message import EmailMessage

        import aiosmtplib

        message = EmailMessage()
        message["From"] = settings.smtp_from
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)

        await aiosmtplib.send(
            message,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            use_tls=settings.smtp_use_tls,
        )


class TicketService:
    def __init__(self) -> None:
        self.ai = AIService()
        self.assignment = AssignmentService()
        self.similar = SimilarCaseService()
        self.notifications = NotificationService()

    async def create_ticket(
        self,
        session: AsyncSession,
        reporter: User,
        title: str,
        description: str,
        location: str,
    ) -> Ticket:
        classification = await self.ai.classify(title, description, location)
        similar_cases = await self.similar.find_similar(
            session, classification.category, title, description
        )

        ticket = Ticket(
            reporter_id=reporter.id,
            title=title,
            description=description,
            location=location,
            category=classification.category,
            priority=classification.priority,
            status=TicketStatus.NEW.value,
            ai_metadata=classification.to_metadata(),
        )
        session.add(ticket)
        await session.flush()

        technician = await self.assignment.find_best_technician(session, classification.category)
        if technician:
            ticket.status = TicketStatus.ASSIGNED.value
            ticket.assigned_to = technician.id
            ticket.assigned_at = datetime.now(UTC)
            profile = await session.scalar(
                select(TechnicianProfile).where(TechnicianProfile.user_id == technician.id)
            )
            if profile:
                profile.last_assigned_at = datetime.now(UTC)
            await self.notifications.send_assignment_email(session, ticket, technician, similar_cases)

        await session.commit()
        await session.refresh(ticket)
        ticket._similar_cases = similar_cases  # type: ignore[attr-defined]
        return ticket

    async def resolve_ticket(
        self,
        session: AsyncSession,
        ticket: Ticket,
        technician: User,
        note_text: str,
    ) -> Ticket:
        if ticket.status == TicketStatus.RESOLVED.value:
            raise AppError("TICKET_ALREADY_RESOLVED", "A jegy már le van zárva.", 409)
        if ticket.assigned_to != technician.id:
            raise AppError("FORBIDDEN", "Csak a hozzárendelt szerelő zárhatja le.", 403)
        if len(note_text.strip()) < 20:
            raise AppError("VALIDATION_ERROR", "A megoldási jegyzet túl rövid.", 400, "note_text")

        embedding = await self.ai.embed_text(
            f"{ticket.description}. {note_text}",
            task_type="RETRIEVAL_DOCUMENT",
            title=ticket.title,
        )
        note = ResolutionNote(
            ticket_id=ticket.id,
            technician_id=technician.id,
            note_text=note_text.strip(),
            embedding=embedding,
            embedding_model=settings.gemini_embedding_model if embedding else None,
        )
        ticket.status = TicketStatus.RESOLVED.value
        ticket.resolved_at = datetime.now(UTC)
        session.add(note)
        await session.commit()
        await session.refresh(ticket)
        return ticket

    async def get_ticket_for_user(self, session: AsyncSession, ticket_id: int, user: User) -> Ticket:
        ticket = await session.get(Ticket, ticket_id)
        if not ticket:
            raise AppError("NOT_FOUND", "A jegy nem található.", 404)
        if user.role == UserRole.REPORTER.value and ticket.reporter_id != user.id:
            raise AppError("FORBIDDEN", "Nincs jogosultság ehhez a jegyhez.", 403)
        if user.role == UserRole.TECHNICIAN.value and ticket.assigned_to not in (None, user.id):
            raise AppError("FORBIDDEN", "Nincs jogosultság ehhez a jegyhez.", 403)
        similar_cases = await self.similar.find_similar(
            session, ticket.category, ticket.title, ticket.description
        )
        ticket._similar_cases = similar_cases  # type: ignore[attr-defined]
        return ticket

    async def list_tickets(
        self,
        session: AsyncSession,
        user: User,
        status: str | None = None,
        category: str | None = None,
        priority: str | None = None,
    ) -> list[Ticket]:
        stmt = select(Ticket).order_by(Ticket.created_at.desc())
        if user.role == UserRole.REPORTER.value:
            stmt = stmt.where(Ticket.reporter_id == user.id)
        elif user.role == UserRole.TECHNICIAN.value:
            stmt = stmt.where(Ticket.assigned_to == user.id)
        if status:
            stmt = stmt.where(Ticket.status == status)
        if category:
            stmt = stmt.where(Ticket.category == category)
        if priority:
            stmt = stmt.where(Ticket.priority == priority)
        tickets = (await session.execute(stmt)).scalars().all()
        for ticket in tickets:
            ticket._similar_cases = []  # type: ignore[attr-defined]
        return list(tickets)

    async def metrics_summary(self, session: AsyncSession) -> dict:
        total_tickets = await session.scalar(select(func.count()).select_from(Ticket)) or 0
        open_tickets = (
            await session.scalar(
                select(func.count())
                .select_from(Ticket)
                .where(Ticket.status.in_(list(ACTIVE_TICKET_STATUSES)))
            )
            or 0
        )
        resolved_tickets = (
            await session.scalar(
                select(func.count())
                .select_from(Ticket)
                .where(Ticket.status == TicketStatus.RESOLVED.value)
            )
            or 0
        )
        status_rows = (
            await session.execute(select(Ticket.status, func.count()).group_by(Ticket.status))
        ).all()
        category_rows = (
            await session.execute(select(Ticket.category, func.count()).group_by(Ticket.category))
        ).all()
        technicians = (
            await session.execute(
                select(User, TechnicianProfile)
                .join(TechnicianProfile, TechnicianProfile.user_id == User.id)
                .where(User.role == UserRole.TECHNICIAN.value)
            )
        ).all()

        technician_load = []
        for technician, profile in technicians:
            active = (
                await session.scalar(
                    select(func.count())
                    .select_from(Ticket)
                    .where(
                        Ticket.assigned_to == technician.id,
                        Ticket.status.in_(list(ACTIVE_TICKET_STATUSES)),
                    )
                )
                or 0
            )
            technician_load.append(
                {
                    "technician_id": technician.id,
                    "name": technician.name,
                    "active_tickets": active,
                    "max_capacity": profile.max_capacity,
                }
            )

        return {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "resolved_tickets": resolved_tickets,
            "by_status": [{"name": name, "count": count} for name, count in status_rows],
            "by_category": [{"name": name, "count": count} for name, count in category_rows],
            "technician_load": sorted(technician_load, key=lambda item: item["name"]),
        }
