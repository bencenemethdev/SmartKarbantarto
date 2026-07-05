from datetime import datetime, timezone
from itertools import count
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.schemas import (
    AiEvaluationResponse,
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
from app.core.config import settings
from app.domain.enums import ACTIVE_TICKET_STATUSES, TicketStatus, UserRole
from app.services.ai_evaluation import evaluate_rule_classifier
from app.services.ticket_service import classify_with_rules

UTC = timezone.utc
security = HTTPBearer(auto_error=False)

app = FastAPI(
    title="SmartKarbantarto PoC",
    version="0.1.0-poc",
    description="Docker-mentes, in-memory PoC az AI jegykezelo demofolyamathoz.",
)

cors_origins = list(dict.fromkeys([*settings.cors_origin_list, "http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:3000"]))

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


USERS: dict[int, dict] = {
    1: {
        "id": 1,
        "email": "lako1@demo.local",
        "password": "demo1234",
        "name": "Kovacs Anna",
        "role": UserRole.REPORTER.value,
    },
    2: {
        "id": 2,
        "email": "szerelo1@demo.local",
        "password": "demo1234",
        "name": "Varga Istvan",
        "role": UserRole.TECHNICIAN.value,
    },
    3: {
        "id": 3,
        "email": "szerelo2@demo.local",
        "password": "demo1234",
        "name": "Szabo Laszlo",
        "role": UserRole.TECHNICIAN.value,
    },
    4: {
        "id": 4,
        "email": "admin@demo.local",
        "password": "demo1234",
        "name": "Admin",
        "role": UserRole.ADMIN.value,
    },
}

TECHNICIANS: dict[int, dict] = {
    2: {"max_capacity": 5, "specialties": ["WATER", "HEATING"], "last_assigned_at": None},
    3: {"max_capacity": 5, "specialties": ["ELECTRIC", "COMMON_AREA", "OTHER"], "last_assigned_at": None},
}

_ticket_ids = count(4)

TICKETS: dict[int, dict] = {
    1: {
        "id": 1,
        "reporter_id": 1,
        "title": "Csopog a konyhai csap",
        "description": "A mosogato alatt folyamatosan gyulik a viz.",
        "location": "A/12",
        "category": "WATER",
        "priority": "MEDIUM",
        "status": TicketStatus.RESOLVED.value,
        "assigned_to": 2,
        "ai_metadata": {
            "category": "WATER",
            "priority": "MEDIUM",
            "summary": "Korabbi vizszivargasos demo jegy.",
            "confidence": 0.9,
            "source": "seed",
        },
        "created_at": datetime(2026, 6, 20, 10, 0, tzinfo=UTC),
        "assigned_at": datetime(2026, 6, 20, 10, 5, tzinfo=UTC),
        "resolved_at": datetime(2026, 6, 20, 11, 0, tzinfo=UTC),
        "resolution_note": "A csaptelep gumitomiteset csereltem, a probajaratas utan nem csopogott.",
    },
    2: {
        "id": 2,
        "reporter_id": 1,
        "title": "Nincs futes a nappaliban",
        "description": "A radiator hideg, a tobbi helyisegben mukodik a futes.",
        "location": "B/05",
        "category": "HEATING",
        "priority": "HIGH",
        "status": TicketStatus.ASSIGNED.value,
        "assigned_to": 2,
        "ai_metadata": {
            "category": "HEATING",
            "priority": "HIGH",
            "summary": "Futesi problema demo jegy.",
            "confidence": 0.8,
            "source": "seed",
        },
        "created_at": datetime(2026, 6, 20, 12, 0, tzinfo=UTC),
        "assigned_at": datetime(2026, 6, 20, 12, 3, tzinfo=UTC),
        "resolved_at": None,
        "resolution_note": None,
    },
    3: {
        "id": 3,
        "reporter_id": 1,
        "title": "Folyoso villanykapcsolo hiba",
        "description": "A kozos folyoson sotet marad a lampa kapcsolas utan is.",
        "location": "C/03",
        "category": "ELECTRIC",
        "priority": "HIGH",
        "status": TicketStatus.ASSIGNED.value,
        "assigned_to": 3,
        "ai_metadata": {
            "category": "ELECTRIC",
            "priority": "HIGH",
            "summary": "Elektromos demo jegy.",
            "confidence": 0.8,
            "source": "seed",
        },
        "created_at": datetime(2026, 6, 20, 13, 0, tzinfo=UTC),
        "assigned_at": datetime(2026, 6, 20, 13, 4, tzinfo=UTC),
        "resolved_at": None,
        "resolution_note": None,
    },
}


def _error(status_code: int, code: str, message: str, field: str | None = None) -> HTTPException:
    detail = ErrorResponse(error={"code": code, "message": message, "field": field}).model_dump()
    return HTTPException(status_code=status_code, detail=detail)


def _token_for(user_id: int) -> str:
    return f"poc-{user_id}"


def _current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> dict:
    if not credentials or not credentials.credentials.startswith("poc-"):
        raise _error(401, "NOT_AUTHENTICATED", "Bejelentkezes szukseges.")
    try:
        user_id = int(credentials.credentials.replace("poc-", "", 1))
    except ValueError as exc:
        raise _error(401, "INVALID_TOKEN", "Ervenytelen demo token.") from exc
    user = USERS.get(user_id)
    if not user:
        raise _error(401, "INVALID_TOKEN", "Ervenytelen demo token.")
    return user


def _require_roles(*roles: str):
    def dependency(user: Annotated[dict, Depends(_current_user)]) -> dict:
        if user["role"] not in roles:
            raise _error(403, "FORBIDDEN", "Nincs jogosultsag ehhez a muvelethez.")
        return user

    return dependency


def _active_count(technician_id: int) -> int:
    return sum(
        1
        for ticket in TICKETS.values()
        if ticket["assigned_to"] == technician_id and ticket["status"] in ACTIVE_TICKET_STATUSES
    )


def _find_best_technician(category: str) -> int | None:
    candidates = []
    for technician_id, profile in TECHNICIANS.items():
        if category not in profile["specialties"]:
            continue
        active = _active_count(technician_id)
        if active < profile["max_capacity"]:
            candidates.append((active, profile["last_assigned_at"] or datetime.min.replace(tzinfo=UTC), technician_id))
    if not candidates:
        return None
    return sorted(candidates)[0][2]


def _similar_cases(category: str, current_ticket_id: int | None = None) -> list[dict]:
    cases = []
    for ticket in TICKETS.values():
        if ticket["id"] == current_ticket_id:
            continue
        if ticket["category"] != category or ticket["status"] != TicketStatus.RESOLVED.value:
            continue
        if not ticket.get("resolution_note"):
            continue
        cases.append(
            {
                "ticket_id": ticket["id"],
                "title": ticket["title"],
                "note_text": ticket["resolution_note"],
                "similarity": 0.82,
            }
        )
    return cases[:3]


def _ticket_response(ticket: dict) -> TicketResponse:
    return TicketResponse(
        id=ticket["id"],
        reporter_id=ticket["reporter_id"],
        title=ticket["title"],
        description=ticket["description"],
        location=ticket["location"],
        category=ticket["category"],
        priority=ticket["priority"],
        status=ticket["status"],
        assigned_to=ticket["assigned_to"],
        ai_metadata=ticket["ai_metadata"],
        similar_cases=[SimilarCaseResponse(**case) for case in _similar_cases(ticket["category"], ticket["id"])],
        created_at=ticket["created_at"],
        assigned_at=ticket["assigned_at"],
        resolved_at=ticket["resolved_at"],
    )


def _metrics_summary() -> dict:
    tickets = list(TICKETS.values())
    by_status = {}
    by_category = {}
    for ticket in tickets:
        by_status[ticket["status"]] = by_status.get(ticket["status"], 0) + 1
        by_category[ticket["category"]] = by_category.get(ticket["category"], 0) + 1

    technician_load = []
    for technician_id, profile in TECHNICIANS.items():
        technician_load.append(
            {
                "technician_id": technician_id,
                "name": USERS[technician_id]["name"],
                "active_tickets": _active_count(technician_id),
                "max_capacity": profile["max_capacity"],
            }
        )

    return {
        "total_tickets": len(tickets),
        "open_tickets": sum(1 for ticket in tickets if ticket["status"] in ACTIVE_TICKET_STATUSES),
        "resolved_tickets": sum(1 for ticket in tickets if ticket["status"] == TicketStatus.RESOLVED.value),
        "by_status": [{"name": name, "count": count} for name, count in sorted(by_status.items())],
        "by_category": [{"name": name, "count": count} for name, count in sorted(by_category.items())],
        "technician_load": sorted(technician_load, key=lambda item: item["name"]),
    }


@app.get("/api/v1/health", response_model=HealthResponse, tags=["system"])
async def health():
    return HealthResponse(status="ok", database="in-memory", version="0.1.0-poc")


@app.get("/api/v1/ai/evaluation", response_model=AiEvaluationResponse, tags=["ai"])
async def ai_evaluation(user: Annotated[dict, Depends(_current_user)]):
    return evaluate_rule_classifier()


@app.post("/api/v1/auth/login", response_model=TokenResponse, tags=["auth"])
async def login(payload: LoginRequest):
    user = next((item for item in USERS.values() if item["email"] == payload.email), None)
    if not user or user["password"] != payload.password:
        raise _error(401, "INVALID_CREDENTIALS", "Hibas email vagy jelszo.")
    return TokenResponse(access_token=_token_for(user["id"]))


@app.get("/api/v1/auth/me", response_model=UserResponse, tags=["auth"])
async def me(user: Annotated[dict, Depends(_current_user)]):
    return UserResponse(**user)


@app.get("/api/v1/tickets", response_model=list[TicketResponse], tags=["tickets"])
async def list_tickets(
    user: Annotated[dict, Depends(_current_user)],
    status: str | None = None,
    category: str | None = None,
    priority: str | None = None,
):
    tickets = list(TICKETS.values())
    if user["role"] == UserRole.REPORTER.value:
        tickets = [ticket for ticket in tickets if ticket["reporter_id"] == user["id"]]
    elif user["role"] == UserRole.TECHNICIAN.value:
        tickets = [ticket for ticket in tickets if ticket["assigned_to"] == user["id"]]
    if status:
        tickets = [ticket for ticket in tickets if ticket["status"] == status]
    if category:
        tickets = [ticket for ticket in tickets if ticket["category"] == category]
    if priority:
        tickets = [ticket for ticket in tickets if ticket["priority"] == priority]
    tickets.sort(key=lambda item: item["created_at"], reverse=True)
    return [_ticket_response(ticket) for ticket in tickets]


@app.get("/api/v1/metrics/summary", response_model=MetricsSummaryResponse, tags=["metrics"])
async def metrics_summary(user: Annotated[dict, Depends(_require_roles(UserRole.ADMIN.value))]):
    return _metrics_summary()


@app.get("/api/v1/tickets/{ticket_id}", response_model=TicketResponse, tags=["tickets"])
async def get_ticket(ticket_id: int, user: Annotated[dict, Depends(_current_user)]):
    ticket = TICKETS.get(ticket_id)
    if not ticket:
        raise _error(404, "NOT_FOUND", "A jegy nem talalhato.")
    if user["role"] == UserRole.REPORTER.value and ticket["reporter_id"] != user["id"]:
        raise _error(403, "FORBIDDEN", "Nincs jogosultsag ehhez a jegyhez.")
    if user["role"] == UserRole.TECHNICIAN.value and ticket["assigned_to"] != user["id"]:
        raise _error(403, "FORBIDDEN", "Nincs jogosultsag ehhez a jegyhez.")
    return _ticket_response(ticket)


@app.post("/api/v1/tickets", response_model=TicketResponse, tags=["tickets"])
async def create_ticket(
    payload: TicketCreateRequest,
    user: Annotated[dict, Depends(_require_roles(UserRole.REPORTER.value, UserRole.ADMIN.value))],
):
    classification = classify_with_rules(payload.title, payload.description)
    now = datetime.now(UTC)
    ticket = {
        "id": next(_ticket_ids),
        "reporter_id": user["id"],
        "title": payload.title,
        "description": payload.description,
        "location": payload.location,
        "category": classification.category,
        "priority": classification.priority,
        "status": TicketStatus.NEW.value,
        "assigned_to": None,
        "ai_metadata": classification.to_metadata(),
        "created_at": now,
        "assigned_at": None,
        "resolved_at": None,
        "resolution_note": None,
    }
    technician_id = _find_best_technician(classification.category)
    if technician_id:
        ticket["status"] = TicketStatus.ASSIGNED.value
        ticket["assigned_to"] = technician_id
        ticket["assigned_at"] = now
        TECHNICIANS[technician_id]["last_assigned_at"] = now
    TICKETS[ticket["id"]] = ticket
    return _ticket_response(ticket)


@app.post("/api/v1/tickets/{ticket_id}/resolve", response_model=TicketResponse, tags=["tickets"])
async def resolve_ticket(
    ticket_id: int,
    payload: ResolveTicketRequest,
    user: Annotated[dict, Depends(_require_roles(UserRole.TECHNICIAN.value))],
):
    ticket = TICKETS.get(ticket_id)
    if not ticket:
        raise _error(404, "NOT_FOUND", "A jegy nem talalhato.")
    if ticket["assigned_to"] != user["id"]:
        raise _error(403, "FORBIDDEN", "Csak a hozzarendelt szerelo zarhatja le.")
    if ticket["status"] == TicketStatus.RESOLVED.value:
        raise _error(409, "TICKET_ALREADY_RESOLVED", "A jegy mar le van zarva.")

    ticket["status"] = TicketStatus.RESOLVED.value
    ticket["resolved_at"] = datetime.now(UTC)
    ticket["resolution_note"] = payload.note_text.strip()
    return _ticket_response(ticket)
