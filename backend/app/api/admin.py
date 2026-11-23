"""Admin: rules, resource directory, audit log, demo reset. Admin never sees individual cases."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AuditLog, Resource, Rule, User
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
