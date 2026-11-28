from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.api.schemas import (
    AiEvaluationResponse,
    AssistantRequest,
    AssistantResponse,
    ErrorResponse,
    HealthResponse,
    LoginRequest,
    MetricsSummaryResponse,
    ResolveTicketRequest,
    SimilarCaseResponse,
    TicketCreateRequest,
    TicketResponse,
    TokenResponse,
    UserResponse,
)
from app.domain.enums import UserRole
from app.infra.database import get_db
from app.infra.models import User
from app.services.ai_evaluation import evaluate_rule_classifier
from app.services.assistant_service import MaintenanceAssistant
from app.services.ticket_service import (
    AppError,
    TicketService,
    create_access_token,
    verify_password,
)

router = APIRouter()
ticket_service = TicketService()
maintenance_assistant = MaintenanceAssistant()


def _ticket_response(ticket) -> TicketResponse:
    similar = getattr(ticket, "_similar_cases", []) or []
    return TicketResponse(
        id=ticket.id,
        reporter_id=ticket.reporter_id,
        title=ticket.title,
        description=ticket.description,
        location=ticket.location,
        category=ticket.category,
        priority=ticket.priority,
        status=ticket.status,
        assigned_to=ticket.assigned_to,
        ai_metadata=ticket.ai_metadata,
        similar_cases=[SimilarCaseResponse(**case) for case in similar],
        created_at=ticket.created_at,
        assigned_at=ticket.assigned_at,
        resolved_at=ticket.resolved_at,
    )


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health(session: AsyncSession = Depends(get_db)):
    db_status = "ok"
    try:
        await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"
    return HealthResponse(status="ok" if db_status == "ok" else "degraded", database=db_status)


@router.get("/ai/evaluation", response_model=AiEvaluationResponse, tags=["ai"])
async def ai_evaluation(_: User = Depends(get_current_user)):
    return evaluate_rule_classifier()


@router.post("/assistant/chat", response_model=AssistantResponse, tags=["assistant"])
async def chat_with_assistant(
    payload: AssistantRequest,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    answer, sources = await maintenance_assistant.answer(session, payload.question, payload.history)
    return AssistantResponse(answer=answer, sources=sources)


@router.post("/auth/login", response_model=TokenResponse, tags=["auth"])
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db)):
    user = await session.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail=ErrorResponse(error={"code": "INVALID_CREDENTIALS", "message": "Hibás email vagy jelszó."}).model_dump(),
        )
    return TokenResponse(access_token=create_access_token(user.id, user.role))


@router.get("/auth/me", response_model=UserResponse, tags=["auth"])
async def me(user: User = Depends(get_current_user)):
    return user


@router.post("/tickets", response_model=TicketResponse, tags=["tickets"])
async def create_ticket(
    payload: TicketCreateRequest,
    user: User = Depends(require_roles(UserRole.REPORTER.value, UserRole.ADMIN.value)),
    session: AsyncSession = Depends(get_db),
):
    try:
        ticket = await ticket_service.create_ticket(
            session, user, payload.title, payload.description, payload.location
        )
        return _ticket_response(ticket)
    except AppError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=ErrorResponse(error={"code": exc.code, "message": exc.message, "field": exc.field}).model_dump(),
        ) from exc


@router.get("/tickets", response_model=list[TicketResponse], tags=["tickets"])
async def list_tickets(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
    status: str | None = Query(default=None),
    category: str | None = Query(default=None),
    priority: str | None = Query(default=None),
):
    tickets = await ticket_service.list_tickets(session, user, status=status, category=category, priority=priority)
    return [_ticket_response(ticket) for ticket in tickets]


@router.get("/metrics/summary", response_model=MetricsSummaryResponse, tags=["metrics"])
async def metrics_summary(
    _: User = Depends(require_roles(UserRole.ADMIN.value)),
    session: AsyncSession = Depends(get_db),
):
    return await ticket_service.metrics_summary(session)


@router.get("/tickets/{ticket_id}", response_model=TicketResponse, tags=["tickets"])
async def get_ticket(
    ticket_id: int,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    try:
        ticket = await ticket_service.get_ticket_for_user(session, ticket_id, user)
        return _ticket_response(ticket)
    except AppError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=ErrorResponse(error={"code": exc.code, "message": exc.message}).model_dump(),
        ) from exc


@router.post("/tickets/{ticket_id}/resolve", response_model=TicketResponse, tags=["tickets"])
async def resolve_ticket(
    ticket_id: int,
    payload: ResolveTicketRequest,
    user: User = Depends(require_roles(UserRole.TECHNICIAN.value)),
    session: AsyncSession = Depends(get_db),
):
    try:
        ticket = await ticket_service.get_ticket_for_user(session, ticket_id, user)
        ticket = await ticket_service.resolve_ticket(session, ticket, user, payload.note_text)
        return _ticket_response(ticket)
    except AppError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=ErrorResponse(error={"code": exc.code, "message": exc.message, "field": exc.field}).model_dump(),
        ) from exc
