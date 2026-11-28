from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str
    message: str
    field: str | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str

    model_config = {"from_attributes": True}


class CountItem(BaseModel):
    name: str
    count: int


class TechnicianLoadResponse(BaseModel):
    technician_id: int
    name: str
    active_tickets: int
    max_capacity: int


class MetricsSummaryResponse(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    by_status: list[CountItem]
    by_category: list[CountItem]
    technician_load: list[TechnicianLoadResponse]


class TicketCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=10, max_length=5000)
    location: str = Field(min_length=2, max_length=64)


class SimilarCaseResponse(BaseModel):
    ticket_id: int
    title: str
    note_text: str
    similarity: float


class TicketResponse(BaseModel):
    id: int
    reporter_id: int
    title: str
    description: str
    location: str
    category: str
    priority: str
    status: str
    assigned_to: int | None
    ai_metadata: dict | None
    similar_cases: list[SimilarCaseResponse] = []
    created_at: datetime
    assigned_at: datetime | None
    resolved_at: datetime | None

    model_config = {"from_attributes": True}


class ResolveTicketRequest(BaseModel):
    note_text: str = Field(min_length=20, max_length=5000)


class HealthResponse(BaseModel):
    status: str
    database: str
    version: str = "0.1.0"


class AiEvaluationItem(BaseModel):
    id: str
    title: str
    expected_category: str
    actual_category: str
    category_ok: bool
    expected_priority: str
    actual_priority: str
    priority_ok: bool
    source: str
    confidence: float


class AiEvaluationResponse(BaseModel):
    total_cases: int
    category_accuracy: float
    priority_accuracy: float
    fallback_source: str
    items: list[AiEvaluationItem]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class AssistantRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=8)


class AssistantSource(BaseModel):
    ticket_id: int
    title: str
    category: str
    note_text: str
    similarity: float


class AssistantResponse(BaseModel):
    answer: str
    sources: list[AssistantSource]
