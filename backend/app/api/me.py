"""Personal endpoints: preferences, role home page, notifications."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import CHANNELS, TIMES, Action, Case, Feedback, Notification, Resource, Rule, StudentProfile, User
from ..security import current_user
from ..serializers import case_summary, iso, notification_out, preferences_out
from ..services.notify import refresh_review_due
from ..services.workflow import audit, can_see_case

router = APIRouter(tags=["me"])

URGENCY_RANK = {"high": 0, "medium": 1, "low": 2}


# ---- Preferences -----------------------------------------------------------------------------

class PreferencesIn(BaseModel):
    language: str | None = None          # en | fr | null (follow the browser)
    text_size: str | None = None         # normal | large
    high_contrast: bool | None = None
    preferred_channel: str | None = None  # students only
    preferred_time: str | None = None     # students only


@router.get("/me/preferences")
def get_preferences(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return preferences_out(db, user)


@router.patch("/me/preferences")
def set_preferences(body: PreferencesIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    sent = body.model_fields_set  # lets a field be cleared by sending null
    if "language" in sent:
        if body.language not in (None, "en", "fr"):
            raise HTTPException(422, "invalid_value")
        user.language = body.language
    if "text_size" in sent:
        if body.text_size not in ("normal", "large"):
            raise HTTPException(422, "invalid_value")
        user.text_size = body.text_size
    if "high_contrast" in sent and body.high_contrast is not None:
        user.high_contrast = body.high_contrast
    if sent & {"preferred_channel", "preferred_time"}:
        if user.role != "student":
            raise HTTPException(403, "student_only")
        profile = db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id)).scalar_one_or_none()
        if profile is None:
            raise HTTPException(404, "no_student_profile")
        if "preferred_channel" in sent:
            if body.preferred_channel not in (None, *CHANNELS):
                raise HTTPException(422, "invalid_value")
            profile.preferred_channel = body.preferred_channel
        if "preferred_time" in sent:
            if body.preferred_time not in (None, *TIMES):
                raise HTTPException(422, "invalid_value")
            profile.preferred_time = body.preferred_time
    audit(db, user, "update_preferences", "user", user.id)
    db.commit()
    return preferences_out(db, user)


# ---- Notifications ---------------------------------------------------------------------------

@router.get("/notifications")
def list_notifications(user: User = Depends(current_user), db: Session = Depends(get_db)):
    refresh_review_due(db, user)
    db.commit()
    rows = db.execute(
        select(Notification).where(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc()).limit(30)
    ).scalars().all()
    unread = db.execute(
        select(Notification.id).where(Notification.user_id == user.id, Notification.read.is_(False))
    ).scalars().all()
    return {"unread": len(unread), "items": [notification_out(n) for n in rows]}


@router.post("/notifications/read")
def mark_all_read(user: User = Depends(current_user), db: Session = Depends(get_db)):
    for n in db.execute(
        select(Notification).where(Notification.user_id == user.id, Notification.read.is_(False))
    ).scalars():
        n.read = True
    db.commit()
    return {"unread": 0}


@router.post("/notifications/{notification_id}/read")
def mark_read(notification_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    n = db.get(Notification, notification_id)
    if n is None or n.user_id != user.id:
        raise HTTPException(404, "not_found")
    n.read = True
    db.commit()
    return notification_out(n)


# ---- Home page per role ----------------------------------------------------------------------

def student_home(db: Session, user: User) -> dict:
    profile = db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id)).scalar_one_or_none()
    if profile is None:
        raise HTTPException(404, "no_student_profile")
    cases = db.execute(
        select(Case).where(Case.student_id == profile.id, Case.source == "student").order_by(Case.created_at.desc())
    ).scalars().all()
    active = next((c for c in cases if c.status != "closed"), None)
    next_step = None
    if active is not None:
        kind = {"new": "received", "in_review": "being_reviewed", "assessed": "plan_in_progress",
                "referred": "plan_in_progress", "in_follow_up": "follow_up"}[active.status]
        next_step = {"kind": kind, "reference": active.reference,
                     "date": iso(active.next_review_date) if active.status == "in_follow_up" else None}
    else:
        rated = set(db.execute(select(Feedback.case_id).where(Feedback.user_id == user.id)).scalars())
        waiting = next((c for c in cases if c.status == "closed" and c.id not in rated), None)
        if waiting is not None:
            next_step = {"kind": "give_feedback", "reference": waiting.reference, "date": None}
    return {
        "role": "student",
        "next_step": next_step,
        "open_requests": sum(1 for c in cases if c.status != "closed"),
        "closed_requests": sum(1 for c in cases if c.status == "closed"),
        "contact_set": bool(profile.preferred_channel),
    }


def teacher_home(db: Session, user: User) -> dict:
    today = date.today()
    concerns = db.execute(select(Case).where(Case.created_by_id == user.id, Case.source == "staff")).scalars().all()
    actions = db.execute(
        select(Action).where(Action.owner_id == user.id, Action.status == "open").order_by(Action.due_date)
    ).scalars().all()
    nxt = actions[0] if actions else None
    return {
        "role": "teacher",
        "concerns_open": sum(1 for c in concerns if c.status != "closed"),
        "concerns_closed": sum(1 for c in concerns if c.status == "closed"),
        "actions_open": len(actions),
        "actions_overdue": sum(1 for a in actions if a.due_date < today),
        "next_action": None if nxt is None else {
            "description": nxt.description, "due_date": iso(nxt.due_date), "case_reference": nxt.case.reference,
            "overdue": nxt.due_date < today},
    }


def advisor_home(db: Session, user: User) -> dict:
    today = date.today()
    week = today + timedelta(days=7)
    visible = [c for c in db.execute(select(Case)).scalars().all() if can_see_case(user, c)]
    mine = [c for c in visible if c.owner_id == user.id and c.status != "closed"]
    items = {c.id: case_summary(db, c) for c in mine + [c for c in visible if c.status == "new"]}
    to_decide = [c for c in visible if c.status == "new"]
    # What needs attention first: overdue, then urgency, then oldest.
    focus = sorted(items.values(), key=lambda i: (not i["overdue"], URGENCY_RANK[i["urgency"]], i["created_at"]))[:5]
    open_actions = db.execute(
        select(Action).where(Action.owner_id == user.id, Action.status == "open")
    ).scalars().all()
    return {
        "role": "advisor",
        "to_decide": len(to_decide),
        "my_open_cases": len(mine),
        "my_overdue": sum(1 for c in mine if items[c.id]["overdue"]),
        "reviews_this_week": sum(
            1 for c in mine if c.status == "in_follow_up" and c.next_review_date and c.next_review_date <= week),
        "my_actions_open": len(open_actions),
        "focus": focus,
    }


def admin_home(db: Session, user: User) -> dict:
    return {
        "role": "admin",
        "cases_total": len(db.execute(select(Case.id)).scalars().all()),
        "rules": len(db.execute(select(Rule.code).distinct()).scalars().all()),
        "resources": len(db.execute(select(Resource.id).where(Resource.active.is_(True))).scalars().all()),
    }


@router.get("/home")
def home(user: User = Depends(current_user), db: Session = Depends(get_db)):
    refresh_review_due(db, user)
    db.commit()
    builder = {"student": student_home, "teacher": teacher_home, "advisor": advisor_home, "admin": admin_home}
    return builder[user.role](db, user)
