"""Advisor case management: worklist, case page, decision, assessment, referral, follow-up, outcome."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import (
    CATEGORIES, OUTCOMES, URGENCIES, Action, Assessment, Case, Decision, Outcome, Referral, Resource,
    StudentProfile, Suggestion, User,
)
from ..security import require
from ..serializers import action_out, case_detail, case_summary, resource_out, student_full
from ..services.notify import notify
from ..services.workflow import add_event, audit, can_see_case, transition

router = APIRouter(tags=["cases"])
advisor = require("advisor")

URGENCY_RANK = {"high": 0, "medium": 1, "low": 2}


class DecisionIn(BaseModel):
    verdict: str  # accepted | modified | rejected
    category: str | None = None
    urgency: str | None = None
    reason: str | None = Field(default=None, max_length=1000)


class AssessmentIn(BaseModel):
    notes: str = Field(min_length=5, max_length=3000)
    category: str
    urgency: str


class ReferralIn(BaseModel):
    resource_id: int
    reason: str = Field(min_length=3, max_length=1000)


class ActionIn(BaseModel):
    description: str = Field(min_length=3, max_length=500)
    owner_id: int
    due_date: date


class FollowUpIn(BaseModel):
    next_review_date: date
    actions: list[ActionIn] = []


class ReviewIn(BaseModel):
    next_review_date: date


class OutcomeIn(BaseModel):
    result: str
    note: str = Field(min_length=3, max_length=1000)


class ReopenIn(BaseModel):
    reason: str = Field(min_length=3, max_length=1000)


def load_case(db: Session, case_id: int, user: User) -> Case:
    case = db.get(Case, case_id)
    # Sensitive cases the advisor may not see answer "not found", so their existence is not revealed.
    if case is None or not can_see_case(user, case):
        raise HTTPException(404, "not_found")
    return case


def check_values(category: str | None = None, urgency: str | None = None):
    if category is not None and category not in CATEGORIES:
        raise HTTPException(422, "invalid_category")
    if urgency is not None and urgency not in URGENCIES:
        raise HTTPException(422, "invalid_urgency")


def add_action(db: Session, case: Case, body: ActionIn, user: User) -> Action:
    owner = db.get(User, body.owner_id)
    if owner is None or owner.role not in ("teacher", "advisor") or not owner.active:
        raise HTTPException(422, "invalid_owner")
    action = Action(case_id=case.id, description=body.description.strip(), owner_id=owner.id, due_date=body.due_date)
    db.add(action)
    db.flush()
    add_event(db, case, "action_created", user, {
        "action_id": action.id, "description": action.description, "owner": owner.name,
        "due_date": body.due_date.isoformat(),
    })
    notify(db, [owner.id], "action_assigned", case, {"due_date": body.due_date.isoformat()}, exclude=user)
    return action


@router.get("/cases")
def worklist(status: str | None = None, overdue: bool = False, mine: bool = False,
             user: User = Depends(advisor), db: Session = Depends(get_db)):
    q = select(Case)
    if status:
        q = q.where(Case.status == status)
    if mine:
        q = q.where(Case.owner_id == user.id)
    cases = [c for c in db.execute(q).scalars().all() if can_see_case(user, c)]
    items = [case_summary(db, c) for c in cases]
    if overdue:
        items = [i for i in items if i["overdue"]]
    # Open cases first, then overdue, then by urgency, then oldest first.
    items.sort(key=lambda i: (i["status"] == "closed", not i["overdue"], URGENCY_RANK[i["urgency"]], i["created_at"]))
    return items


@router.get("/cases/{case_id}")
def get_case(case_id: int, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    audit(db, user, "view_case", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/decision")
def decide(case_id: int, body: DecisionIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status != "new":
        raise HTTPException(409, "decision_already_recorded")
    suggestion = db.execute(
        select(Suggestion).where(Suggestion.case_id == case.id).order_by(Suggestion.id.desc()).limit(1)
    ).scalar_one()
    check_values(body.category, body.urgency)

    if body.verdict == "accepted":
        if suggestion.manual_review:
            raise HTTPException(422, "nothing_to_accept")
        category, urgency = suggestion.category, suggestion.urgency
    elif body.verdict in ("modified", "rejected"):
        if not (body.reason and body.reason.strip()):
            raise HTTPException(422, "reason_required")
        if body.verdict == "modified" and not (body.category and body.urgency):
            raise HTTPException(422, "category_and_urgency_required")
        category = body.category or case.category
        urgency = body.urgency or case.urgency
    else:
        raise HTTPException(422, "invalid_verdict")

    db.add(Decision(case_id=case.id, suggestion_id=suggestion.id, advisor_id=user.id, verdict=body.verdict,
                    final_category=category, final_urgency=urgency,
                    reason=body.reason.strip() if body.reason else None))
    case.category, case.urgency = category, urgency
    if case.owner_id is None:
        case.owner_id = user.id
    add_event(db, case, "decision_recorded", user, {
        "verdict": body.verdict, "category": category, "urgency": urgency, "reason": body.reason,
    })
    transition(db, case, "in_review", user)
    audit(db, user, f"decision_{body.verdict}", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/assessment")
def assess(case_id: int, body: AssessmentIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status != "in_review":
        raise HTTPException(409, "case_not_in_review")
    check_values(body.category, body.urgency)
    db.add(Assessment(case_id=case.id, advisor_id=user.id, notes=body.notes.strip(), category=body.category,
                      urgency=body.urgency))
    case.category, case.urgency = body.category, body.urgency
    add_event(db, case, "assessed", user, {"category": body.category, "urgency": body.urgency})
    transition(db, case, "assessed", user)
    audit(db, user, "assess", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/referral")
def refer(case_id: int, body: ReferralIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status != "assessed":
        raise HTTPException(409, "case_not_assessed")
    resource = db.get(Resource, body.resource_id)
    if resource is None or not resource.active:
        raise HTTPException(422, "invalid_resource")
    db.add(Referral(case_id=case.id, resource_id=resource.id, reason=body.reason.strip(), referred_by_id=user.id))
    add_event(db, case, "referred", user, {
        "resource_en": resource.name_en, "resource_fr": resource.name_fr, "reason": body.reason,
    })
    transition(db, case, "referred", user)
    audit(db, user, "refer", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/follow-up")
def start_follow_up(case_id: int, body: FollowUpIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status not in ("assessed", "referred"):
        raise HTTPException(409, "case_not_ready_for_follow_up")
    for a in body.actions:
        add_action(db, case, a, user)
    db.flush()
    has_open = db.scalar(select(Action.id).where(Action.case_id == case.id, Action.status == "open").limit(1))
    if has_open is None:
        raise HTTPException(422, "at_least_one_action_required")
    case.next_review_date = body.next_review_date
    add_event(db, case, "review_scheduled", user, {"date": body.next_review_date.isoformat()})
    transition(db, case, "in_follow_up", user)
    audit(db, user, "start_follow_up", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/actions", status_code=201)
def create_action(case_id: int, body: ActionIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status in ("new", "in_review", "closed"):
        raise HTTPException(409, "actions_not_allowed_now")
    action = add_action(db, case, body, user)
    audit(db, user, "create_action", "case", case.reference)
    db.commit()
    return action_out(action)


@router.patch("/cases/{case_id}/review")
def reschedule(case_id: int, body: ReviewIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status != "in_follow_up":
        raise HTTPException(409, "case_not_in_follow_up")
    case.next_review_date = body.next_review_date
    add_event(db, case, "review_scheduled", user, {"date": body.next_review_date.isoformat()})
    audit(db, user, "reschedule_review", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/outcome")
def close(case_id: int, body: OutcomeIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status != "in_follow_up":
        raise HTTPException(409, "case_not_in_follow_up")
    if body.result not in OUTCOMES:
        raise HTTPException(422, "invalid_outcome")
    db.add(Outcome(case_id=case.id, result=body.result, note=body.note.strip(), recorded_by_id=user.id))
    add_event(db, case, "outcome_recorded", user, {"result": body.result, "note": body.note})
    transition(db, case, "closed", user)
    audit(db, user, "close", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.post("/cases/{case_id}/reopen")
def reopen(case_id: int, body: ReopenIn, user: User = Depends(advisor), db: Session = Depends(get_db)):
    case = load_case(db, case_id, user)
    if case.status != "closed":
        raise HTTPException(409, "case_not_closed")
    add_event(db, case, "reopened", user, {"reason": body.reason})
    transition(db, case, "in_review", user)
    audit(db, user, "reopen", "case", case.reference)
    db.commit()
    return case_detail(db, case)


@router.get("/students/{student_id}")
def student_file(student_id: int, user: User = Depends(advisor), db: Session = Depends(get_db)):
    student = db.get(StudentProfile, student_id)
    if student is None:
        raise HTTPException(404, "not_found")
    cases = db.execute(select(Case).where(Case.student_id == student.id).order_by(Case.created_at.desc())).scalars()
    visible = [case_summary(db, c) for c in cases if can_see_case(user, c)]
    audit(db, user, "view_student", "student", student.pseudonym)
    db.commit()
    return {"student": student_full(student), "cases": visible,
            "contact": {"channel": student.preferred_channel, "time": student.preferred_time}}


@router.get("/resources")
def resources(user: User = Depends(advisor), db: Session = Depends(get_db)):
    rows = db.execute(select(Resource).where(Resource.active.is_(True)).order_by(Resource.category)).scalars()
    return [resource_out(r) for r in rows]
