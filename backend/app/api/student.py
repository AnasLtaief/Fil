"""Student side: submit a request, follow its status, read support resources."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import (
    CATEGORIES, URGENCIES, Case, Consent, Feedback, Outcome, Resource, StudentProfile, User,
)
from ..security import require
from ..serializers import iso, resource_out
from ..services.notify import notify
from ..services.workflow import add_event, audit, new_case

router = APIRouter(tags=["student"])


class RequestIn(BaseModel):
    category: str
    description: str = Field(min_length=10, max_length=2000)
    urgency: str = "low"
    consent: bool


class FeedbackIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=500)


def own_profile(db: Session, user: User) -> StudentProfile:
    profile = db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id)).scalar_one_or_none()
    if profile is None:
        raise HTTPException(404, "no_student_profile")
    return profile


@router.post("/requests", status_code=201)
def submit_request(body: RequestIn, user: User = Depends(require("student")), db: Session = Depends(get_db)):
    if body.category not in CATEGORIES or body.urgency not in URGENCIES:
        raise HTTPException(422, "invalid_value")
    if not body.consent:
        raise HTTPException(422, "consent_required")
    profile = own_profile(db, user)
    case = new_case(
        db, student_id=profile.id, source="student", creator=user, description=body.description.strip(),
        requested_category=body.category, self_urgency=body.urgency, tags=[],
        absences_30d=profile.absences_30d, grade_change=profile.grade_change,
        missed_deadlines=profile.missed_deadlines,
    )
    db.add(Consent(user_id=user.id, case_id=case.id, notice_version=get_settings().consent_notice_version))
    audit(db, user, "create_request", "case", case.reference)
    db.commit()
    return {"reference": case.reference, "status": case.status}


@router.get("/requests/mine")
def my_requests(user: User = Depends(require("student")), db: Session = Depends(get_db)):
    """Plain status for the student. Staff notes and suggestions are never included."""
    profile = own_profile(db, user)
    cases = db.execute(
        select(Case).where(Case.student_id == profile.id, Case.source == "student").order_by(Case.created_at.desc())
    ).scalars().all()
    rated = dict(db.execute(select(Feedback.case_id, Feedback.rating).where(Feedback.user_id == user.id)).all())
    out = []
    for c in cases:
        outcome = db.execute(
            select(Outcome).where(Outcome.case_id == c.id).order_by(Outcome.id.desc()).limit(1)
        ).scalar_one_or_none()
        out.append({
            "reference": c.reference,
            "category": c.requested_category,
            "status": c.status,
            "has_advisor": c.owner_id is not None,
            "next_review_date": iso(c.next_review_date) if c.status == "in_follow_up" else None,
            "outcome": outcome.result if (outcome and c.status == "closed") else None,
            "rating": rated.get(c.id),
            "created_at": iso(c.created_at),
        })
    return out


@router.post("/requests/{reference}/feedback", status_code=201)
def give_feedback(reference: str, body: FeedbackIn, user: User = Depends(require("student")),
                  db: Session = Depends(get_db)):
    """The student's own view of the support received. Only after closure, once per request."""
    profile = own_profile(db, user)
    case = db.execute(
        select(Case).where(Case.reference == reference, Case.student_id == profile.id, Case.source == "student")
    ).scalar_one_or_none()
    if case is None:
        raise HTTPException(404, "not_found")
    if case.status != "closed":
        raise HTTPException(409, "case_not_closed")
    if db.execute(select(Feedback.id).where(Feedback.case_id == case.id)).first() is not None:
        raise HTTPException(409, "feedback_already_given")
    comment = body.comment.strip() if body.comment and body.comment.strip() else None
    db.add(Feedback(case_id=case.id, user_id=user.id, rating=body.rating, comment=comment))
    # The timeline records that feedback arrived, with the rating only; the comment stays on the feedback record.
    add_event(db, case, "feedback_received", user, {"rating": body.rating})
    notify(db, [case.owner_id], "feedback_received", case, {"rating": body.rating})
    audit(db, user, "give_feedback", "case", case.reference)
    db.commit()
    return {"reference": case.reference, "rating": body.rating}


@router.get("/resources/public")
def public_resources(user: User = Depends(require("student")), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Resource).where(Resource.active.is_(True), Resource.student_visible.is_(True)).order_by(Resource.id)
    ).scalars().all()
    return [resource_out(r) for r in rows]
