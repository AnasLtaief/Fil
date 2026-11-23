"""Turn database rows into API responses. Each role gets only what it may see."""
from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import (
    Action, Assessment, Case, CaseEvent, Decision, Feedback, Notification, Outcome, Referral, Resource,
    StudentProfile, Suggestion, User,
)
from .services.workflow import is_overdue


def as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def iso(dt: datetime | date | None) -> str | None:
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return as_utc(dt).isoformat()
    return dt.isoformat()


def user_brief(user: User | None) -> dict | None:
    if user is None:
        return None
    return {"id": user.id, "name": user.name, "role": user.role}


def student_brief(s: StudentProfile) -> dict:
    return {"id": s.id, "pseudonym": s.pseudonym, "full_name": s.full_name, "student_number": s.student_number, "program": s.program, "level": s.level,
            "class_group": s.class_group}


def student_full(s: StudentProfile) -> dict:
    return student_brief(s) | {
        "absences_30d": s.absences_30d,
        "grade_change": s.grade_change,
        "missed_deadlines": s.missed_deadlines,
    }


def preferences_out(db: Session, user: User) -> dict:
    """Personal settings. Contact preferences exist only for students."""
    out = {"language": user.language, "text_size": user.text_size, "high_contrast": user.high_contrast,
           "preferred_channel": None, "preferred_time": None}
    if user.role == "student":
        profile = db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id)).scalar_one_or_none()
        if profile is not None:
            out["preferred_channel"] = profile.preferred_channel
            out["preferred_time"] = profile.preferred_time
    return out


def notification_out(n: Notification) -> dict:
    return {"id": n.id, "type": n.type, "case_id": n.case_id, "payload": n.payload, "read": n.read,
            "created_at": iso(n.created_at)}


def feedback_out(f: Feedback | None) -> dict | None:
    if f is None:
        return None
    return {"rating": f.rating, "comment": f.comment, "created_at": iso(f.created_at)}


def resource_out(r: Resource) -> dict:
    return {
        "id": r.id, "code": r.code, "name_en": r.name_en, "name_fr": r.name_fr, "type": r.type,
        "category": r.category, "contact": r.contact, "student_visible": r.student_visible, "active": r.active,
    }


def case_has_overdue_action(db: Session, case: Case, today: date | None = None) -> bool:
    today = today or date.today()
    return db.scalar(
        select(Action.id).where(Action.case_id == case.id, Action.status == "open", Action.due_date < today).limit(1)
    ) is not None


def case_summary(db: Session, case: Case) -> dict:
    overdue = is_overdue(case) or (case.status == "in_follow_up" and case_has_overdue_action(db, case))
    return {
        "id": case.id,
        "reference": case.reference,
        "student": student_brief(case.student),
        "source": case.source,
        "category": case.category,
        "urgency": case.urgency,
        "status": case.status,
        "sensitive": case.sensitive,
        "owner": user_brief(case.owner),
        "next_review_date": iso(case.next_review_date),
        "overdue": overdue,
        "created_at": iso(case.created_at),
        "updated_at": iso(case.updated_at),
    }


def suggestion_out(s: Suggestion | None) -> dict | None:
    if s is None:
        return None
    return {
        "id": s.id, "rules_version": s.rules_version, "category": s.category, "resource_type": s.resource_type,
        "urgency": s.urgency, "secondary": s.secondary, "flags": s.flags, "trace": s.trace,
        "manual_review": s.manual_review, "created_at": iso(s.created_at),
    }


def case_detail(db: Session, case: Case) -> dict:
    def rows(model, order=None):
        q = select(model).where(model.case_id == case.id)
        q = q.order_by(order, model.id.desc()) if order is not None else q.order_by(model.id)
        return db.execute(q).scalars().all()

    suggestion = db.execute(
        select(Suggestion).where(Suggestion.case_id == case.id).order_by(Suggestion.id.desc()).limit(1)
    ).scalar_one_or_none()
    feedback = db.execute(select(Feedback).where(Feedback.case_id == case.id)).scalar_one_or_none()
    users = {u.id: u for u in db.execute(select(User)).scalars().all()}

    return case_summary(db, case) | {
        "description": case.description,
        "requested_category": case.requested_category,
        "self_urgency": case.self_urgency,
        "tags": case.tags,
        "indicators": {
            "absences_30d": case.absences_30d,
            "grade_change": case.grade_change,
            "missed_deadlines": case.missed_deadlines,
        },
        "created_by": user_brief(case.created_by),
        "student_contact": {"channel": case.student.preferred_channel, "time": case.student.preferred_time},
        "feedback": feedback_out(feedback),
        "retain_until": iso(case.retain_until),
        "closed_at": iso(case.closed_at),
        "suggestion": suggestion_out(suggestion),
        "decisions": [
            {"id": d.id, "verdict": d.verdict, "final_category": d.final_category, "final_urgency": d.final_urgency,
             "reason": d.reason, "advisor": user_brief(users.get(d.advisor_id)), "created_at": iso(d.created_at)}
            for d in rows(Decision)
        ],
        "assessments": [
            {"id": a.id, "notes": a.notes, "category": a.category, "urgency": a.urgency,
             "advisor": user_brief(users.get(a.advisor_id)), "created_at": iso(a.created_at)}
            for a in rows(Assessment)
        ],
        "referrals": [
            {"id": r.id, "resource": resource_out(r.resource), "reason": r.reason,
             "referred_by": user_brief(users.get(r.referred_by_id)), "created_at": iso(r.created_at)}
            for r in rows(Referral)
        ],
        "actions": [action_out(a) for a in rows(Action)],
        "outcomes": [
            {"id": o.id, "result": o.result, "note": o.note, "recorded_by": user_brief(users.get(o.recorded_by_id)),
             "created_at": iso(o.created_at)}
            for o in rows(Outcome)
        ],
        "timeline": [
            {"id": e.id, "type": e.type, "actor": user_brief(users.get(e.actor_id)), "payload": e.payload,
             "created_at": iso(e.created_at)}
            for e in rows(CaseEvent, CaseEvent.created_at.desc())
        ],
    }


def action_out(a: Action) -> dict:
    return {
        "id": a.id, "case_id": a.case_id, "case_reference": a.case.reference if a.case else None,
        "description": a.description, "owner": user_brief(a.owner), "due_date": iso(a.due_date),
        "status": a.status, "comment": a.comment, "completed_at": iso(a.completed_at),
        "overdue": a.status == "open" and a.due_date < date.today(), "created_at": iso(a.created_at),
    }
