from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class TransactionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REVERSED = "reversed"
    DISPUTED = "disputed"


class MatchType(str, Enum):
    EXACT = "exact"
    FUZZY = "fuzzy"
    PARTIAL = "partial"
    UNMATCHED = "unmatched"


class DiscrepancyType(str, Enum):
    MISSING = "missing"
    AMOUNT_MISMATCH = "amount_mismatch"
    DUPLICATE = "duplicate"
    TIMING = "timing"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RecoveryStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RECOVERED = "recovered"
    FAILED = "failed"
    ESCALATED = "escalated"


class EmailStatus(str, Enum):
    DRAFT = "draft"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"


class Transaction(BaseModel):
    id: str
    merchant_id: str
    amount: float
    currency: str = "USD"
    timestamp: datetime
    source: str
    status: TransactionStatus
    reference: str
    payer_name: str
    payment_method: str
    raw_data: Optional[dict[str, Any]] = None


class MatchResult(BaseModel):
    transaction_a: Transaction
    transaction_b: Optional[Transaction] = None
    confidence_score: float = Field(ge=0.0, le=100.0)
    match_type: MatchType
    discrepancy_details: Optional[dict[str, Any]] = None


class Discrepancy(BaseModel):
    id: str
    transaction_ids: list[str]
    type: DiscrepancyType
    severity: Severity
    root_cause: Optional[str] = None
    suggested_action: Optional[str] = None


class RecoveryAttempt(BaseModel):
    id: str
    original_transaction_id: str
    channel_used: str
    status: RecoveryStatus
    retry_count: int = 0
    timestamp: datetime


class DisputeEmail(BaseModel):
    id: str
    recipient: str
    subject: str
    body: str
    evidence_refs: list[str] = []
    status: EmailStatus = EmailStatus.DRAFT


class ReconciliationReport(BaseModel):
    merchant_id: str
    period: str
    total_transactions: int
    matched_count: int
    discrepancy_count: int
    recovery_count: int
    summary: str
    details: Optional[dict[str, Any]] = None
