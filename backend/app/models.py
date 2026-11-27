"""Data model (cahier des charges, section 10).

All student data in this prototype is synthetic. No national ID, phone number
or medical detail is stored anywhere.
"""
from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy import JSON, Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# Fixed vocabularies. The frontend translates every code into French or English.
ROLES = ("student", "teacher", "advisor", "admin")
CATEGORIES = ("wellbeing", "academic", "attendance", "study_methods", "administrative", "orientation")
URGENCIES = ("low", "medium", "high")
STATUSES = ("new", "in_review", "assessed", "referred", "in_follow_up", "closed")
TAGS = (
    "disengagement",
    "behaviour_change",
    "personal_difficulty",
    "missed_exams",
    "late_submissions",
    "isolation",
    "financial_concern",
    "career_doubt",
)
OUTCOMES = ("resolved", "partly_resolved", "referred_onward", "no_response", "withdrawn")
CHANNELS = ("email", "phone", "in_person")
TIMES = ("morning", "afternoon", "evening", "any")

# Bump when the tables change: in demo mode the database is then rebuilt with fresh demo data.
SCHEMA_VERSION = "4"


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(20))
    department: Mapped[str | None] = mapped_column(String(80))
    password_hash: Mapped[str] = mapped_column(String(200))
    can_view_sensitive: Mapped[bool] = mapped_column(Boolean, default=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    # Personal preferences (section 1 of the personalization plan)
    language: Mapped[str | None] = mapped_column(String(5))
    text_size: Mapped[str] = mapped_column(String(10), default="normal")  # normal | large
    high_contrast: Mapped[bool] = mapped_column(Boolean, default=False)


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), unique=True)
    pseudonym: Mapped[str] = mapped_column(String(20), unique=True)  # internal key, e.g. S-07
    full_name: Mapped[str] = mapped_column(String(80), default="")      # invented name shown to authorised staff
    student_number: Mapped[str] = mapped_column(String(20), default="")  # invented student number
    program: Mapped[str] = mapped_column(String(40))
    level: Mapped[str] = mapped_column(String(10))
    # A class is a study level + a specialty (program) + a group number: e.g. ING3, Networks, group 1.
    class_group: Mapped[str] = mapped_column(String(10), default="1")
    absences_30d: Mapped[int] = mapped_column(Integer, default=0)
    grade_change: Mapped[float] = mapped_column(Float, default=0.0)
    missed_deadlines: Mapped[int] = mapped_column(Integer, default=0)
    # How the student prefers to be contacted (set by the student)
    preferred_channel: Mapped[str | None] = mapped_column(String(20))  # email | phone | in_person
    preferred_time: Mapped[str | None] = mapped_column(String(20))     # morning | afternoon | evening | any


class Case(Base):
    __tablename__ = "cases"
    id: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student_profiles.id"), index=True)
    source: Mapped[str] = mapped_column(String(10))  # student | staff
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    requested_category: Mapped[str | None] = mapped_column(String(30))
    category: Mapped[str | None] = mapped_column(String(30))
    self_urgency: Mapped[str | None] = mapped_column(String(10))
    urgency: Mapped[str] = mapped_column(String(10), default="low")
    status: Mapped[str] = mapped_column(String(20), default="new", index=True)
    sensitive: Mapped[bool] = mapped_column(Boolean, default=False)
    description: Mapped[str] = mapped_column(Text)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    # Indicators captured when the case was opened (synthetic)
    absences_30d: Mapped[int] = mapped_column(Integer, default=0)
    grade_change: Mapped[float] = mapped_column(Float, default=0.0)
    missed_deadlines: Mapped[int] = mapped_column(Integer, default=0)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    next_review_date: Mapped[date | None] = mapped_column(Date)
    retain_until: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    student: Mapped[StudentProfile] = relationship()
    owner: Mapped[User | None] = relationship(foreign_keys=[owner_id])
    created_by: Mapped[User] = relationship(foreign_keys=[created_by_id])


class Suggestion(Base):
    __tablename__ = "suggestions"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    rules_version: Mapped[str] = mapped_column(String(60))
    category: Mapped[str | None] = mapped_column(String(30))
    resource_type: Mapped[str | None] = mapped_column(String(30))
    urgency: Mapped[str] = mapped_column(String(10))
    secondary: Mapped[list] = mapped_column(JSON, default=list)
    flags: Mapped[list] = mapped_column(JSON, default=list)
    trace: Mapped[list] = mapped_column(JSON, default=list)
    manual_review: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Decision(Base):
    __tablename__ = "decisions"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    suggestion_id: Mapped[int] = mapped_column(ForeignKey("suggestions.id"))
    advisor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    verdict: Mapped[str] = mapped_column(String(10))  # accepted | modified | rejected
    final_category: Mapped[str | None] = mapped_column(String(30))
    final_urgency: Mapped[str] = mapped_column(String(10))
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Assessment(Base):
    __tablename__ = "assessments"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    advisor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    notes: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(30))
    urgency: Mapped[str] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Resource(Base):
    __tablename__ = "resources"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True)
    name_en: Mapped[str] = mapped_column(String(120))
    name_fr: Mapped[str] = mapped_column(String(120))
    type: Mapped[str] = mapped_column(String(30))
    category: Mapped[str] = mapped_column(String(30))
    contact: Mapped[str] = mapped_column(String(200))
    student_visible: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Referral(Base):
    __tablename__ = "referrals"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"))
    reason: Mapped[str] = mapped_column(Text)
    referred_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resource: Mapped[Resource] = relationship()


class Action(Base):
    __tablename__ = "actions"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    description: Mapped[str] = mapped_column(Text)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    due_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(10), default="open")  # open | done
    comment: Mapped[str | None] = mapped_column(Text)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    owner: Mapped[User] = relationship()
    case: Mapped[Case] = relationship()


class Outcome(Base):
    __tablename__ = "outcomes"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    result: Mapped[str] = mapped_column(String(20))
    note: Mapped[str] = mapped_column(Text)
    recorded_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CaseEvent(Base):
    """Append-only timeline. Rows are never updated or deleted by the application."""

    __tablename__ = "case_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    type: Mapped[str] = mapped_column(String(30))
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    actor: Mapped[User | None] = relationship()


class Rule(Base):
    """Versioned rule. A change adds a row with a higher version; old rows are kept."""

    __tablename__ = "rules"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(10), index=True)
    version: Mapped[int] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    definition: Mapped[dict] = mapped_column(JSON)
    changed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Consent(Base):
    __tablename__ = "consents"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"))
    notice_version: Mapped[str] = mapped_column(String(30))
    accepted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(40))
    entity: Mapped[str] = mapped_column(String(30))
    entity_id: Mapped[str | None] = mapped_column(String(40))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    actor: Mapped[User | None] = relationship()


class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    type: Mapped[str] = mapped_column(String(30))
    case_id: Mapped[int | None] = mapped_column(ForeignKey("cases.id"))
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Feedback(Base):
    """The student's own rating of the support received, after closure. One per case."""

    __tablename__ = "feedback"
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    rating: Mapped[int] = mapped_column(Integer)  # 1 to 5
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AppMeta(Base):
    __tablename__ = "app_meta"
    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    value: Mapped[str] = mapped_column(String(200))


class PilotSnapshot(Base):
    """Aggregate-only pilot progress and evaluation measurements."""

    __tablename__ = "pilot_snapshots"
    id: Mapped[int] = mapped_column(primary_key=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    institutional_contacts: Mapped[int] = mapped_column(Integer)
    sponsor_meetings: Mapped[int] = mapped_column(Integer)
    approved_demos: Mapped[int] = mapped_column(Integer)
    staff_onboarded: Mapped[int] = mapped_column(Integer)
    students_invited: Mapped[int] = mapped_column(Integer)
    consenting_active_users: Mapped[int] = mapped_column(Integer)
    context_retrieval_seconds: Mapped[float | None] = mapped_column(Float)
    staff_clarity_average: Mapped[float | None] = mapped_column(Float)
    student_usefulness_average: Mapped[float | None] = mapped_column(Float)
    privacy_access_incidents: Mapped[int] = mapped_column(Integer)
