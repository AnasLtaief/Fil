"""Case workflow: creation, suggestion, transitions and the timeline.

Every status change goes through `transition`, which checks the move is allowed
and records it on the append-only timeline. The rules engine is only ever
called from `generate_suggestion`, which never changes the case status.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..engine.rules import evaluate
from ..models import AuditLog, Case, CaseEvent, Rule, Suggestion, User
from .notify import advisors_who_can_see, notify

# Allowed moves (cahier des charges, section 9)
TRANSITIONS = {
    "new": {"in_review"},
    "in_review": {"assessed"},
    "assessed": {"referred", "in_follow_up"},
    "referred": {"in_follow_up"},
    "in_follow_up": {"closed"},
    "closed": {"in_review"},
}


def add_event(db: Session, case: Case, type_: str, actor: User | None, payload: dict | None = None,
              at: datetime | None = None) -> CaseEvent:
    event = CaseEvent(case_id=case.id, type=type_, actor_id=actor.id if actor else None, payload=payload or {})
    if at is not None:
        event.created_at = at
    db.add(event)
    return event


def audit(db: Session, actor: User | None, action: str, entity: str, entity_id) -> None:
    db.add(AuditLog(actor_id=actor.id if actor else None, action=action, entity=entity, entity_id=str(entity_id)))


def transition(db: Session, case: Case, to: str, actor: User, at: datetime | None = None) -> None:
    if to not in TRANSITIONS.get(case.status, set()):
        raise HTTPException(409, f"invalid_transition:{case.status}->{to}")
    previous = case.status
    case.status = to
    if to == "closed":
        case.closed_at = at or datetime.now(timezone.utc)
    if previous == "closed":
        case.closed_at = None
    add_event(db, case, "status_changed", actor, {"from": previous, "to": to}, at=at)
    # Live changes (not the demo seed) tell the person who opened the case where it stands.
    if at is None:
        kind = "request_update" if case.source == "student" else "concern_update"
        if to == "closed" and case.source == "student":
            kind = "feedback_request"  # the student is also invited to say how it went
        notify(db, [case.created_by_id], kind, case, {"status": to}, exclude=actor)


def active_rules(db: Session) -> tuple[list[dict], str]:
    """Latest version of each rule, active ones only, plus a version label."""
    latest = (
        select(Rule.code, func.max(Rule.version).label("v")).group_by(Rule.code).subquery()
    )
    rows = db.execute(
        select(Rule).join(latest, (Rule.code == latest.c.code) & (Rule.version == latest.c.v)).order_by(Rule.code)
    ).scalars().all()
    rules = [dict(r.definition, code=r.code) for r in rows if r.active]
    label = ",".join(f"{r.code}v{r.version}" for r in rows if r.active)
    return rules, label


def case_inputs(db: Session, case: Case) -> dict:
    created = case.created_at or datetime.now(timezone.utc)
    since = created - timedelta(days=90)
    cases_90d = db.scalar(
        select(func.count(Case.id)).where(
            Case.student_id == case.student_id, Case.created_at >= since, Case.created_at <= created
        )
    ) or 1
    return {
        "category": case.requested_category,
        "self_urgency": case.self_urgency,
        "absences_30d": case.absences_30d,
        "grade_change": case.grade_change,
        "missed_deadlines": case.missed_deadlines,
        "tags": list(case.tags or []),
        "cases_90d": cases_90d,
        "source": case.source,
    }


def generate_suggestion(db: Session, case: Case, at: datetime | None = None) -> Suggestion:
    rules, label = active_rules(db)
    inputs = case_inputs(db, case)
    result = evaluate(inputs, rules)
    suggestion = Suggestion(
        case_id=case.id,
        rules_version=label,
        category=result.category,
        resource_type=result.resource_type,
        urgency=result.urgency,
        secondary=result.secondary,
        flags=result.flags,
        trace=result.trace,
        manual_review=result.manual_review,
    )
    if at is not None:
        suggestion.created_at = at
    db.add(suggestion)
    # The engine may only flag a case as sensitive (a protection), never change its status.
    if "sensitive" in result.flags:
        case.sensitive = True
    case.urgency = result.urgency
    if case.category is None:
        case.category = result.category or case.requested_category
    db.flush()
    add_event(db, case, "suggestion_generated", None, {
        "suggestion_id": suggestion.id,
        "category": result.category,
        "urgency": result.urgency,
        "manual_review": result.manual_review,
    }, at=at)
    return suggestion


def next_reference(db: Session) -> str:
    count = db.scalar(select(func.count(Case.id))) or 0
    return f"SUP-{count + 1:04d}"


def new_case(db: Session, *, student_id: int, source: str, creator: User, description: str,
             requested_category: str | None, self_urgency: str | None, tags: list[str],
             absences_30d: int, grade_change: float, missed_deadlines: int,
             at: datetime | None = None) -> Case:
    settings = get_settings()
    created = at or datetime.now(timezone.utc)
    case = Case(
        reference=next_reference(db),
        student_id=student_id,
        source=source,
        created_by_id=creator.id,
        requested_category=requested_category,
        self_urgency=self_urgency,
        description=description,
        tags=tags,
        absences_30d=absences_30d,
        grade_change=grade_change,
        missed_deadlines=missed_deadlines,
        status="new",
        created_at=created,
        updated_at=created,
        retain_until=created.date() + timedelta(days=settings.retention_days),
    )
    db.add(case)
    db.flush()
    add_event(db, case, "created", creator, {"source": source}, at=created)
    suggestion = generate_suggestion(db, case, at=created)
    if at is None:
        notify(db, advisors_who_can_see(db, case), "case_new", case,
               {"category": suggestion.category, "urgency": suggestion.urgency}, exclude=creator)
    return case


def is_overdue(case: Case, today: date | None = None) -> bool:
    today = today or date.today()
    return case.status == "in_follow_up" and case.next_review_date is not None and case.next_review_date < today


def can_see_case(user: User, case: Case) -> bool:
    if user.role == "advisor":
        return (not case.sensitive) or user.can_view_sensitive or case.owner_id == user.id
    return False
