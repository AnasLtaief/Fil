"""Admin: rules, resource directory, audit log, demo reset. Admin never sees individual cases."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Action, AuditLog, Case, PilotSnapshot, Resource, Rule, User
from ..security import require
from ..seed.data import reset_and_seed
from ..serializers import iso, resource_out, user_brief
from ..services.workflow import audit

router = APIRouter(prefix="/admin", tags=["admin"])
admin = require("admin")


class RuleToggle(BaseModel):
    active: bool


class ResourceUpdate(BaseModel):
    active: bool | None = None
    contact: str | None = Field(default=None, max_length=200)


class ResetIn(BaseModel):
    language: str = "en"


class PilotSnapshotIn(BaseModel):
    institutional_contacts: int = Field(ge=0)
    sponsor_meetings: int = Field(ge=0)
    approved_demos: int = Field(ge=0)
    staff_onboarded: int = Field(ge=0)
    students_invited: int = Field(ge=0)
    consenting_active_users: int = Field(ge=0)
    context_retrieval_seconds: float | None = Field(default=None, ge=0)
    staff_clarity_average: float | None = Field(default=None, ge=1, le=5)
    student_usefulness_average: float | None = Field(default=None, ge=1, le=5)
    privacy_access_incidents: int = Field(ge=0)


def latest_rules(db: Session) -> list[Rule]:
    latest = select(Rule.code, func.max(Rule.version).label("v")).group_by(Rule.code).subquery()
    return db.execute(
        select(Rule).join(latest, (Rule.code == latest.c.code) & (Rule.version == latest.c.v)).order_by(Rule.id)
    ).scalars().all()


def rule_out(r: Rule) -> dict:
    return {"code": r.code, "version": r.version, "active": r.active, "definition": r.definition,
            "created_at": iso(r.created_at)}


@router.get("/rules")
def rules(user: User = Depends(admin), db: Session = Depends(get_db)):
    return sorted((rule_out(r) for r in latest_rules(db)), key=lambda r: int(r["code"][1:]))


@router.patch("/rules/{code}")
def toggle_rule(code: str, body: RuleToggle, user: User = Depends(admin), db: Session = Depends(get_db)):
    """A change never overwrites a rule: it adds a new version, so past suggestions stay explainable."""
    current = next((r for r in latest_rules(db) if r.code == code), None)
    if current is None:
        raise HTTPException(404, "not_found")
    new = Rule(code=code, version=current.version + 1, active=body.active, definition=current.definition,
               changed_by_id=user.id)
    db.add(new)
    audit(db, user, "rule_enabled" if body.active else "rule_disabled", "rule", f"{code}v{new.version}")
    db.commit()
    return rule_out(new)


@router.get("/resources")
def all_resources(user: User = Depends(admin), db: Session = Depends(get_db)):
    return [resource_out(r) for r in db.execute(select(Resource).order_by(Resource.category)).scalars()]


@router.patch("/resources/{resource_id}")
def update_resource(resource_id: int, body: ResourceUpdate, user: User = Depends(admin),
                    db: Session = Depends(get_db)):
    r = db.get(Resource, resource_id)
    if r is None:
        raise HTTPException(404, "not_found")
    if body.active is not None:
        r.active = body.active
    if body.contact is not None:
        r.contact = body.contact.strip()
    audit(db, user, "update_resource", "resource", r.code)
    db.commit()
    return resource_out(r)


@router.get("/audit")
def audit_log(limit: int = 100, user: User = Depends(admin), db: Session = Depends(get_db)):
    rows = db.execute(select(AuditLog).order_by(AuditLog.id.desc()).limit(min(limit, 500))).scalars()
    return [
        {"id": a.id, "actor": user_brief(a.actor), "action": a.action, "entity": a.entity,
         "entity_id": a.entity_id, "created_at": iso(a.created_at)}
        for a in rows
    ]


@router.post("/reset-demo")
def reset_demo(body: ResetIn, user: User = Depends(admin), db: Session = Depends(get_db)):
    if body.language not in ("en", "fr"):
        raise HTTPException(422, "invalid_language")
    db.close()
    summary = reset_and_seed(language=body.language)
    return {"status": "reset", **summary}


def pilot_snapshot_out(snapshot: PilotSnapshot) -> dict:
    return {
        "recorded_at": iso(snapshot.recorded_at),
        "institutional_contacts": snapshot.institutional_contacts,
        "sponsor_meetings": snapshot.sponsor_meetings,
        "approved_demos": snapshot.approved_demos,
        "staff_onboarded": snapshot.staff_onboarded,
        "students_invited": snapshot.students_invited,
        "consenting_active_users": snapshot.consenting_active_users,
        "context_retrieval_seconds": snapshot.context_retrieval_seconds,
        "staff_clarity_average": snapshot.staff_clarity_average,
        "student_usefulness_average": snapshot.student_usefulness_average,
        "privacy_access_incidents": snapshot.privacy_access_incidents,
    }


@router.get("/pilot")
def pilot_evaluation(user: User = Depends(admin), db: Session = Depends(get_db)):
    snapshots = db.execute(
        select(PilotSnapshot).order_by(PilotSnapshot.recorded_at.desc(), PilotSnapshot.id.desc()).limit(20)
    ).scalars().all()
    cases = db.execute(select(Case)).scalars().all()
    active_cases = [case for case in cases if case.status not in ("new", "closed")]
    open_action_case_ids = set(db.execute(
        select(Action.case_id).where(Action.status == "open")
    ).scalars())
    with_next_step = [
        case for case in active_cases
        if case.id in open_action_case_ids or case.next_review_date is not None
    ]
    completed_actions = db.execute(
        select(Action).where(Action.status == "done", Action.completed_at.is_not(None))
    ).scalars().all()
    on_time_actions = [
        action for action in completed_actions if action.completed_at.date() <= action.due_date
    ]

    def rate(part: int, total: int) -> float | None:
        return round(part * 100 / total, 1) if total else None

    active_owned = sum(case.owner_id is not None for case in active_cases)
    on_time = len(on_time_actions)
    return {
        "latest": pilot_snapshot_out(snapshots[0]) if snapshots else None,
        "history": [pilot_snapshot_out(snapshot) for snapshot in snapshots],
        "operations": {
            "active_cases": len(active_cases),
            "cases_with_owner": active_owned,
            "owner_rate": rate(active_owned, len(active_cases)),
            "cases_with_next_step": len(with_next_step),
            "next_step_rate": rate(len(with_next_step), len(active_cases)),
            "completed_follow_ups": len(completed_actions),
            "follow_ups_on_time": on_time,
            "on_time_rate": rate(on_time, len(completed_actions)),
        },
    }


@router.post("/pilot/snapshots", status_code=201)
def record_pilot_snapshot(body: PilotSnapshotIn, user: User = Depends(admin), db: Session = Depends(get_db)):
    snapshot = PilotSnapshot(**body.model_dump())
    db.add(snapshot)
    db.flush()
    audit(db, user, "record_pilot_snapshot", "pilot_snapshot", snapshot.id)
    db.commit()
    db.refresh(snapshot)
    return pilot_snapshot_out(snapshot)
