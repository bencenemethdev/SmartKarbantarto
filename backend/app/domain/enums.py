import enum


class UserRole(str, enum.Enum):
    REPORTER = "REPORTER"
    TECHNICIAN = "TECHNICIAN"
    ADMIN = "ADMIN"


class TicketStatus(str, enum.Enum):
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class TicketPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class TicketCategory(str, enum.Enum):
    WATER = "WATER"
    HEATING = "HEATING"
    ELECTRIC = "ELECTRIC"
    COMMON_AREA = "COMMON_AREA"
    OTHER = "OTHER"


ACTIVE_TICKET_STATUSES = {
    TicketStatus.NEW.value,
    TicketStatus.ASSIGNED.value,
    TicketStatus.IN_PROGRESS.value,
}

MIN_RESOLUTION_NOTE_LENGTH = 20
