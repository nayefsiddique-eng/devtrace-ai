from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    name = Column(String(160), nullable=False)
    category = Column(String(100), nullable=False)
    reliability_score = Column(Float, default=0.75)
    on_time_rate = Column(Float, default=0.80)
    quality_acceptance_rate = Column(Float, default=0.85)
    rehabilitation_status = Column(String(40), default="stable")  # stable | flagged | rehabilitating | rehabilitated
    notes = Column(Text, default="")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    quotations = relationship("Quotation", back_populates="vendor", cascade="all, delete-orphan")
    outcomes = relationship("ProcurementOutcome", back_populates="vendor", cascade="all, delete-orphan")
    commitments = relationship("Commitment", back_populates="vendor", cascade="all, delete-orphan")


class ProcurementRequest(Base):
    __tablename__ = "procurement_requests"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    quantity = Column(Integer, default=1)
    budget_limit = Column(Float, nullable=False)
    delivery_deadline_days = Column(Integer, default=14)
    status = Column(String(40), default="open")  # open | analyzing | awaiting_approval | approved | completed
    recommended_vendor_id = Column(String(64), nullable=True)
    approved_vendor_id = Column(String(64), nullable=True)
    created_by = Column(String(100), default="procurement-lead")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    quotations = relationship("Quotation", back_populates="request", cascade="all, delete-orphan")
    outcomes = relationship("ProcurementOutcome", back_populates="request", cascade="all, delete-orphan")
    commitments = relationship("Commitment", back_populates="request", cascade="all, delete-orphan")


class Quotation(Base):
    __tablename__ = "quotations"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    request_id = Column(String(64), ForeignKey("procurement_requests.id"), nullable=False, index=True)
    vendor_id = Column(String(64), ForeignKey("vendors.id"), nullable=False, index=True)
    quoted_price = Column(Float, nullable=False)
    shipping_cost = Column(Float, default=0.0)
    additional_charges = Column(Float, default=0.0)
    confirmed_discount = Column(Float, default=0.0)
    delivery_days = Column(Integer, default=14)
    warranty_months = Column(Integer, default=12)
    payment_terms = Column(String(120), default="Net 30")
    replacement_policy = Column(String(200), default="Standard 7-day defect replacement")
    notes = Column(Text, default="")
    source_type = Column(String(20), default="manual")  # manual | csv | pdf
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    request = relationship("ProcurementRequest", back_populates="quotations")
    vendor = relationship("Vendor", back_populates="quotations")


class Commitment(Base):
    __tablename__ = "commitments"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    vendor_id = Column(String(64), ForeignKey("vendors.id"), nullable=False, index=True)
    request_id = Column(String(64), ForeignKey("procurement_requests.id"), nullable=True, index=True)
    commitment_type = Column(String(60), nullable=False)  # delivery | discount | warranty | quality | replacement
    description = Column(Text, nullable=False)
    promised_value = Column(String(160), nullable=False)
    due_date = Column(String(40), nullable=True)
    status = Column(String(32), default="pending")  # pending | fulfilled | violated | overdue
    verified_value = Column(String(160), nullable=True)
    evidence_note = Column(Text, default="")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    vendor = relationship("Vendor", back_populates="commitments")
    request = relationship("ProcurementRequest", back_populates="commitments")


class ProcurementOutcome(Base):
    __tablename__ = "procurement_outcomes"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    request_id = Column(String(64), ForeignKey("procurement_requests.id"), nullable=True, index=True)
    vendor_id = Column(String(64), ForeignKey("vendors.id"), nullable=False, index=True)
    quoted_price = Column(Float, default=0.0)
    final_price = Column(Float, nullable=False)
    promised_delivery_days = Column(Integer, default=14)
    actual_delivery_days = Column(Integer, nullable=False)
    quality_accepted = Column(Boolean, default=True)
    additional_expenses = Column(Float, default=0.0)
    rework_cost = Column(Float, default=0.0)
    delivery_delay_cost = Column(Float, default=0.0)
    negotiation_strategy_used = Column(String(200), default="")
    negotiation_succeeded = Column(Boolean, default=True)
    human_decision = Column(String(40), default="verified")  # approved | rejected | modified | verified
    verified_by = Column(String(100), default="procurement-lead")
    notes = Column(Text, default="")
    hindsight_memory_id = Column(String(120), nullable=True)
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    vendor = relationship("Vendor", back_populates="outcomes")
    request = relationship("ProcurementRequest", back_populates="outcomes")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    org_id = Column(String(64), nullable=False, index=True)
    actor = Column(String(100), nullable=False)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(60), nullable=False)
    entity_id = Column(String(64), nullable=False)
    details_json = Column(Text, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class BenchmarkRun(Base):
    __tablename__ = "benchmark_runs"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    scenario_id = Column(String(80), nullable=False)
    mode = Column(String(40), nullable=False)  # stateless | db_retrieval | hindsight
    model_name = Column(String(80), nullable=False)
    recommended_vendor = Column(String(120), nullable=False)
    expected_vendor = Column(String(120), nullable=False)
    correct = Column(Boolean, default=False)
    cost_error_inr = Column(Float, default=0.0)
    latency_ms = Column(Float, default=0.0)
    evidence_count = Column(Integer, default=0)
    abstained = Column(Boolean, default=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
