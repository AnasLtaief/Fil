"""In-app notifications. Each one is a short pointer to a case; the frontend turns it into a sentence.

A notification never carries a student's name or any case content, only the case reference and a code.
"""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Case, Notification, User


def notify(db: Session, user_ids, type_: str, case: Case | None = None, payload: dict | None = None,
           exclude: User | None = None) -> None:
    for uid in {u for u in user_ids if u}:
        if exclude is not None and uid == exclude.id:
            continue  # nobody is notified about their own action
        db.add(Notification(user_id=uid, type=type_, case_id=case.id if case else None,
                            payload={"reference": case.reference if case else None, **(payload or {})}))


def advisors_who_can_see(db: Session, case: Case) -> list[int]:
    q = select(User.id).where(User.role == "advisor", User.active.is_(True))
    if case.sensitive:
        q = q.where(User.can_view_sensitive.is_(True))
    return list(db.execute(q).scalars())


def refresh_review_due(db: Session, user: User) -> None:
    """Create a 'review due' notice for each case the advisor owns whose next review is due within 2 days.

    Done when the advisor opens the app, so it needs no background job. One notice per case and review date.
    """
    if user.role != "advisor":
        return
    horizon = date.today() + timedelta(days=2)
    cases = db.execute(
        select(Case).where(Case.owner_id == user.id, Case.status == "in_follow_up",
                           Case.next_review_date.is_not(None), Case.next_review_date <= horizon)
    ).scalars().all()
    if not cases:
        return
    known = {
        (n.case_id, (n.payload or {}).get("date"))
        for n in db.execute(
            select(Notification).where(Notification.user_id == user.id, Notification.type == "review_due")
        ).scalars()
    }
    for c in cases:
        day = c.next_review_date.isoformat()
        if (c.id, day) not in known:
            db.add(Notification(user_id=user.id, type="review_due", case_id=c.id,
                                payload={"reference": c.reference, "date": day}))
