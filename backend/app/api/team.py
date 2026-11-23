"""Advisor workload and case reassignment, so a case never depends on one person being present."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Action, Case, User
from ..security import require
from ..serializers import case_detail, case_summary, user_brief
from ..services.notify import notify
from ..services.workflow import add_event, audit, can_see_case

router = APIRouter(tags=["team"])
advisor = require("advisor")


class ReassignIn(BaseModel):
    owner_id: int


@router.get("/workload")
def workload(user: User = Depends(advisor), db: Session = Depends(get_db)):
    """Open cases per advisor. Each count covers only the cases the viewer is allowed to see."""
    today = date.today()
    week = today + timedelta(days=7)
    advisors = db.execute(
        select(User).where(User.role == "advisor", User.active.is_(True)).order_by(User.name)
    ).scalars().all()
    open_cases = [c for c in db.execute(select(Case).where(Case.status != "closed")).scalars().all()
                  if can_see_case(user, c)]
    open_actions = db.execute(select(Action).where(Action.status == "open")).scalars().all()
    rows = []
    for a in advisors:
        mine = [c for c in open_cases if c.owner_id == a.id]
        summaries = [case_summary(db, c) for c in mine]
        rows.append({
            "advisor": user_brief(a) | {"can_view_sensitive": a.can_view_sensitive},
            "is_me": a.id == user.id,
            "open_cases": len(mine),
            "high_urgency": sum(1 for c in mine if c.urgency == "high"),
            "overdue": sum(1 for s in summaries if s["overdue"]),
            "reviews_this_week": sum(
                1 for c in mine if c.status == "in_follow_up" and c.next_review_date and c.next_review_date <= week),
            "open_actions": sum(1 for x in open_actions if x.owner_id == a.id),
        })
    unassigned = [case_summary(db, c) for c in open_cases if c.owner_id is None]
    return {"advisors": rows, "unassigned": unassigned}


@router.post("/cases/{case_id}/reassign")
def reassign(case_id: int, body: ReassignIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = db.get(Case, case_id)
    if case is None or not can_see_case(user, case):
        raise HTTPException(404, "not_found")
    if case.status == "closed":
        raise HTTPException(409, "case_closed")
    target = db.get(User, body.owner_id)
    if target is None or target.role != "advisor" or not target.active:
        raise HTTPException(422, "invalid_owner")
    if case.sensitive and not target.can_view_sensitive:
        raise HTTPException(422, "advisor_cannot_view_sensitive")
    if case.owner_id == target.id:
        raise HTTPException(409, "already_owner")
    previous = case.owner
    case.owner_id = target.id
    add_event(db, case, "reassigned", user, {"from": previous.name if previous else None, "to": target.name})
    notify(db, [target.id], "case_assigned", case, exclude=user)
    audit(db, user, "reassign", "case", case.reference)
    db.commit()
    db.refresh(case)
    return case_detail(db, case)
