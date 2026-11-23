"""Aggregated indicators. No student name or reference ever leaves this endpoint."""
from datetime import date
from statistics import median

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import CATEGORIES, STATUSES, Action, Case, CaseEvent, Feedback, User
from ..security import require
from ..serializers import as_utc

router = APIRouter(tags=["insights"])


def masked(count: int, minimum: int) -> dict:
    """A count from 1 to minimum-1 could point at an individual student, so it is hidden."""
    hidden = 0 < count < minimum
    return {"count": None if hidden else count, "hidden": hidden}


def share(part: int, whole: int, minimum: int) -> dict:
    if whole < minimum:
        return {"value": None, "hidden": True, "base": None}
    return {"value": round(100 * part / whole), "hidden": False, "base": whole}


@router.get("/dashboard")
def dashboard(user: User = Depends(require("advisor", "admin")), db: Session = Depends(get_db)):
    minimum = get_settings().min_group_size
    today = date.today()
    cases = db.execute(select(Case)).scalars().all()

    by_category = {c: 0 for c in CATEGORIES}
    by_category["unassigned"] = 0
    by_status = {s: 0 for s in STATUSES}
    for c in cases:
        by_category[c.category or "unassigned"] += 1
        by_status[c.status] += 1

    # Cases past intake and not yet closed: do they have an owner and a next step?
    in_progress = [c for c in cases if c.status not in ("new", "closed")]
    open_actions = {
        a.case_id for a in db.execute(select(Action).where(Action.status == "open")).scalars().all()
    }
    late_actions = {
        a.case_id
        for a in db.execute(select(Action).where(Action.status == "open", Action.due_date < today)).scalars().all()
    }
    with_next_step = sum(
        1 for c in in_progress if c.owner_id and (c.id in open_actions or c.next_review_date or c.status != "in_follow_up")
    )
    follow_up = [c for c in cases if c.status == "in_follow_up"]
    overdue = sum(
        1 for c in follow_up if (c.next_review_date and c.next_review_date < today) or c.id in late_actions
    )

    # Time from intake to the first human decision, and to closure.
    decisions = db.execute(select(CaseEvent).where(CaseEvent.type == "decision_recorded")).scalars().all()
    first_decision: dict[int, object] = {}
    for e in sorted(decisions, key=lambda e: as_utc(e.created_at)):
        first_decision.setdefault(e.case_id, as_utc(e.created_at))
    created = {c.id: as_utc(c.created_at) for c in cases}
    to_decision = [(t - created[cid]).total_seconds() / 86400 for cid, t in first_decision.items() if cid in created]
    to_close = [
        (as_utc(c.closed_at) - as_utc(c.created_at)).total_seconds() / 86400
        for c in cases if c.status == "closed" and c.closed_at
    ]

    def med(values):
        return round(median(values), 1) if len(values) >= minimum else None

    ratings = list(db.execute(select(Feedback.rating)).scalars())
    feedback_hidden = len(ratings) < minimum

    return {
        "min_group_size": minimum,
        "feedback": {
            "hidden": feedback_hidden,
            "count": None if feedback_hidden else len(ratings),
            "average": None if feedback_hidden else round(sum(ratings) / len(ratings), 1),
        },
        "total_cases": len(cases),
        "open_cases": sum(1 for c in cases if c.status != "closed"),
        "by_category": {k: masked(v, minimum) for k, v in by_category.items()},
        "by_status": {k: masked(v, minimum) for k, v in by_status.items()},
        "with_owner_and_next_step": share(with_next_step, len(in_progress), minimum),
        "overdue_follow_up": share(overdue, len(follow_up), minimum),
        "median_days_to_decision": med(to_decision),
        "median_days_to_closure": med(to_close),
    }
