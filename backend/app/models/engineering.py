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


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    name = Column(String(160), nullable=False)
    full_name = Column(String(200), nullable=False)
    language = Column(String(60), default="Python / TypeScript")
    source_type = Column(String(32), default="local")  # local | github | demo
    stability_score = Column(Float, default=0.80)
    regression_rate = Column(Float, default=0.10)
    rehabilitation_status = Column(String(40), default="stable")  # stable | flagged | rehabilitating | rehabilitated
    notes = Column(Text, default="")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    reviews = relationship("ChangeReview", back_populates="repository", cascade="all, delete-orphan")
    incidents = relationship("EngineeringIncident", back_populates="repository", cascade="all, delete-orphan")
    decisions = relationship("ArchitecturalDecision", back_populates="repository", cascade="all, delete-orphan")


class ChangeReview(Base):
    __tablename__ = "change_reviews"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    repo_id = Column(String(64), ForeignKey("repositories.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    pr_number = Column(String(32), default="PR-101")
    author = Column(String(100), default="dev-engineer")
    component_path = Column(String(240), nullable=False)
    diff_content = Column(Text, nullable=False)
    status = Column(String(40), default="pending_review")  # pending_review | approved | changes_requested | rejected
    risk_level = Column(String(24), default="medium")  # low | medium | high | critical
    approved_by = Column(String(100), nullable=True)
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    repository = relationship("Repository", back_populates="reviews")


class EngineeringIncident(Base):
    __tablename__ = "engineering_incidents"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    repo_id = Column(String(64), ForeignKey("repositories.id"), nullable=False, index=True)
    component_path = Column(String(240), nullable=False)
    title = Column(String(200), nullable=False)
    incident_type = Column(String(40), default="security")  # security | bug | architecture | performance
    severity = Column(String(24), default="high")
    pattern_key = Column(String(80), default="generic")
    root_cause = Column(Text, nullable=False)
    affected_pattern = Column(Text, default="")
    failed_fix_attempted = Column(Text, default="")
    verified_fix = Column(Text, default="")
    regression_test_name = Column(String(200), default="")
    feedback_status = Column(String(40), default="confirmed")  # confirmed | false_positive | resolved | not_applicable | requires_investigation
    verified_by = Column(String(100), default="security-lead")
    hindsight_memory_id = Column(String(120), nullable=True)
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    repository = relationship("Repository", back_populates="incidents")


class ArchitecturalDecision(Base):
    __tablename__ = "architectural_decisions"

    id = Column(String(64), primary_key=True, index=True)
    org_id = Column(String(64), nullable=False, index=True)
    repo_id = Column(String(64), ForeignKey("repositories.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    context = Column(Text, nullable=False)
    decision = Column(Text, nullable=False)
    tradeoffs = Column(Text, default="")
    outcome_status = Column(String(40), default="adopted")  # adopted | superseded | failed
    created_by = Column(String(100), default="principal-arch")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    repository = relationship("Repository", back_populates="decisions")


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
    mode = Column(String(40), nullable=False)
    model_name = Column(String(80), nullable=False)
    predicted_label = Column(String(80), nullable=False)
    expected_label = Column(String(80), nullable=False)
    correct = Column(Boolean, default=False)
    false_positive = Column(Boolean, default=False)
    latency_ms = Column(Float, default=0.0)
    evidence_count = Column(Integer, default=0)
    abstained = Column(Boolean, default=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
