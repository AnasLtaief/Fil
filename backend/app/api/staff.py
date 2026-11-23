"""Teacher and shared staff endpoints: report a concern, see own concerns and actions."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import TAGS, Action, Case, StudentProfile, User
from ..security import require
from ..serializers import action_out, iso, student_full, user_brief
from ..services.notify import notify
from ..services.workflow import add_event, audit, new_case

router = APIRouter(tags=["staff"])


class ConcernIn(BaseModel):
    student_id: int
    description: str = Field(min_length=10, max_length=2000)
    tags: list[str] = []
    absences_30d: int = Field(ge=0, le=60)
    grade_change: float = Field(ge=-20, le=20)
    missed_deadlines: int = Field(ge=0, le=30)


class ActionUpdate(BaseModel):
    status: str
    comment: str | None = Field(default=None, max_length=1000)


@router.get("/students")
def list_students(user: User = Depends(require("teacher", "advisor")), db: Session = Depends(get_db)):
    rows = db.execute(select(StudentProfile).order_by(StudentProfile.pseudonym)).scalars().all()
    return [student_full(s) for s in rows]


@router.get("/staff")
def list_staff(user: User = Depends(require("teacher", "advisor")), db: Session = Depends(get_db)):
    rows = db.execute(
        select(User).where(User.role.in_(["teacher", "advisor"]), User.active.is_(True)).order_by(User.role, User.name)
    ).scalars().all()
    return [user_brief(u) for u in rows]


@router.post("/concerns", status_code=201)
def report_concern(body: ConcernIn, user: User = Depends(require("teacher", "advisor")),
                   db: Session = Depends(get_db)):
    if any(t not in TAGS for t in body.tags):
        raise HTTPException(422, "invalid_tag")
    student = db.get(StudentProfile, body.student_id)
    if student is None:
        raise HTTPException(404, "student_not_found")
    case = new_case(
        db, student_id=student.id, source="staff", creator=user, description=body.description.strip(),
        requested_category=None, self_urgency=None, tags=body.tags, absences_30d=body.absences_30d,
        grade_change=body.grade_change, missed_deadlines=body.missed_deadlines,
    )
    audit(db, user, "report_concern", "case", case.reference)
    db.commit()
    return {"reference": case.reference, "status": case.status, "id": case.id}


@router.get("/concerns/mine")
def my_concerns(user: User = Depends(require("teacher", "advisor")), db: Session = Depends(get_db)):
    """Status only: the reporter never sees assessment notes or the engine's suggestion."""
    rows = db.execute(
        select(Case).where(Case.created_by_id == user.id, Case.source == "staff").order_by(Case.created_at.desc())
    ).scalars().all()
    return [
        {"reference": c.reference, "student": c.student.full_name or c.student.pseudonym, "status": c.status,
         "created_at": iso(c.created_at)}
        for c in rows
    ]


@router.get("/actions/mine")
def my_actions(user: User = Depends(require("teacher", "advisor")), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Action).where(Action.owner_id == user.id).order_by(Action.status.desc(), Action.due_date)
    ).scalars().all()
    return [action_out(a) for a in rows]


@router.patch("/actions/{action_id}")
def update_action(action_id: int, body: ActionUpdate, user: User = Depends(require("teacher", "advisor")),
                  db: Session = Depends(get_db)):
    action = db.get(Action, action_id)
    if action is None:
        raise HTTPException(404, "not_found")
    if user.role == "teacher" and action.owner_id != user.id:
        raise HTTPException(403, "forbidden")
    if body.status not in ("open", "done"):
        raise HTTPException(422, "invalid_value")
    action.status = body.status
    action.comment = body.comment
    action.completed_at = datetime.now(timezone.utc) if body.status == "done" else None
    add_event(db, action.case, "action_completed" if body.status == "done" else "action_reopened", user,
              {"action_id": action.id, "description": action.description, "comment": body.comment})
    if body.status == "done":
        notify(db, [action.case.owner_id], "action_done", action.case, exclude=user)
    audit(db, user, "update_action", "action", action.id)
    db.commit()
    return action_out(action)
