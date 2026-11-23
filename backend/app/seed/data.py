"""Synthetic demo data (cahier des charges, section 14).

20 students, 2 teachers, 2 advisors, 1 admin, 8 resources, the default rules,
and 30 cases spread over every stage of the journey. Dates are relative to
today, so overdue flags work whenever the data is loaded.
"""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import Base, SessionLocal, engine
from ..engine.default_rules import DEFAULT_RULES
from ..models import (
    Action, Assessment, AppMeta, Case, CaseEvent, Consent, Decision, Feedback, Notification, Outcome, Referral,
    Resource, Rule, StudentProfile, Suggestion, User, CHANNELS, TIMES, SCHEMA_VERSION,
)
from ..security import hash_password
from ..services.workflow import add_event, new_case, transition
from . import texts

DOMAIN = "fil.example"

DEMO_ACCOUNTS = [
    {"role": "student", "email": f"student@{DOMAIN}", "name": "Yasmine Trabelsi", "label": "student"},
    {"role": "teacher", "email": f"teacher@{DOMAIN}", "name": "Nour Belhaj", "label": "teacher"},
    {"role": "advisor", "email": f"advisor@{DOMAIN}", "name": "Sarra Mansouri", "label": "advisor_sensitive"},
    {"role": "advisor", "email": f"advisor2@{DOMAIN}", "name": "Hedi Triki", "label": "advisor_standard"},
    {"role": "admin", "email": f"admin@{DOMAIN}", "name": "Admin Office", "label": "admin"},
]

EXTRA_STAFF = [
    {"role": "teacher", "email": f"teacher2@{DOMAIN}", "name": "Karim Dhouib"},
]

# Invented students. S-07 (index 7) is the demo student who signs in.
STUDENT_NAMES = {
    1: "Amine Gharbi", 2: "Rania Jebali", 3: "Mohamed Aziz Hamdi", 4: "Ines Bouazizi", 5: "Walid Chaabane",
    6: "Salma Dridi", 7: "Yasmine Trabelsi", 8: "Karim Ben Youssef", 9: "Mariem Sassi", 10: "Oussama Khelifi",
    11: "Eya Mejri", 12: "Firas Ayari", 13: "Nadia Zouari", 14: "Bilel Hammami", 15: "Hiba Kefi",
    16: "Skander Ferchichi", 17: "Lina Baccouche", 18: "Yassine Mabrouk", 19: "Cyrine Ben Amor", 20: "Anis Lahmar",
}

PROGRAMS = ["software_eng", "networks", "data_science", "business", "civil_eng"]
LEVELS = ["L1", "L2", "L3", "ING1", "ING2", "ING3"]

# Scenario inputs. Staff concerns (A*) carry indicators and tags; student requests (B*) carry a category.
SCENARIOS = {
    "A1": {"source": "staff", "abs": 6, "grade": -1.0, "dl": 0, "tags": ["disengagement"]},
    "A2": {"source": "staff", "abs": 5, "grade": -4.0, "dl": 1, "tags": ["disengagement", "missed_exams"]},
    "A3": {"source": "staff", "abs": 1, "grade": -4.5, "dl": 0, "tags": ["missed_exams"]},
    "A4": {"source": "staff", "abs": 1, "grade": -1.0, "dl": 3, "tags": ["late_submissions"]},
    "A5": {"source": "staff", "abs": 2, "grade": -1.5, "dl": 1, "tags": ["personal_difficulty", "behaviour_change"]},
    "A6": {"source": "staff", "abs": 0, "grade": 0.5, "dl": 0, "tags": ["career_doubt"]},
    "A7": {"source": "staff", "abs": 1, "grade": -1.0, "dl": 0, "tags": []},
    "A8": {"source": "staff", "abs": 4, "grade": -0.5, "dl": 0, "tags": ["isolation"]},
    "B1": {"source": "student", "category": "academic", "urgency": "medium"},
    "B2": {"source": "student", "category": "wellbeing", "urgency": "high"},
    "B3": {"source": "student", "category": "administrative", "urgency": "low"},
    "B4": {"source": "student", "category": "orientation", "urgency": "low"},
    "B5": {"source": "student", "category": "study_methods", "urgency": "medium"},
    "B7": {"source": "student", "category": "wellbeing", "urgency": "medium"},
}

# (scenario, student number, days ago, final status, options)
# Options: reporter (teacher|teacher2), verdict, overdue_review, overdue_action, outcome, resource
PLAN = [
    # Closed (oldest first, so repeat requests are counted correctly)
    ("B5", 14, 105, "closed", {"outcome": "partly_resolved", "resource": "workshop"}),
    ("B3", 2, 100, "closed", {"outcome": "resolved", "resource": "student_affairs"}),
    ("B5", 12, 70, "closed", {"outcome": "resolved", "resource": "workshop"}),
    ("B4", 7, 60, "closed", {"outcome": "resolved", "resource": "pro_relations"}),
    ("B1", 9, 50, "closed", {"outcome": "partly_resolved", "resource": "tutoring"}),
    ("A1", 3, 40, "closed", {"reporter": "teacher", "outcome": "resolved"}),
    ("B2", 5, 35, "closed", {"outcome": "referred_onward", "resource": "counselling"}),
    # In follow-up
    ("A1", 13, 30, "in_follow_up", {"reporter": "teacher2", "overdue_review": True}),
    ("A4", 10, 26, "in_follow_up", {"reporter": "teacher2", "overdue_action": True, "resource": "workshop"}),
    ("B1", 1, 24, "in_follow_up", {"resource": "tutoring"}),
    ("A6", 16, 22, "in_follow_up", {"reporter": "teacher", "resource": "pro_relations"}),
    ("A3", 4, 20, "in_follow_up", {"reporter": "teacher", "resource": "tutoring", "done_action": True}),
    ("B1", 7, 18, "in_follow_up", {"resource": "tutoring", "teacher_action": True}),
    # Referred
    ("A2", 1, 16, "referred", {"reporter": "teacher", "resource": "tutoring"}),
    ("B7", 8, 14, "referred", {"resource": "counselling"}),
    ("A8", 17, 12, "referred", {"reporter": "teacher2", "resource": "advising"}),
    ("A3", 19, 11, "referred", {"reporter": "teacher", "resource": "tutoring"}),
    # Assessed
    ("A1", 6, 10, "assessed", {"reporter": "teacher2"}),
    ("B1", 10, 9, "assessed", {}),
    ("A4", 13, 8, "assessed", {"reporter": "teacher"}),
    ("B3", 15, 8, "assessed", {}),
    # In review
    ("A1", 2, 7, "in_review", {"reporter": "teacher"}),
    ("B1", 12, 6, "in_review", {}),
    ("A3", 18, 6, "in_review", {"reporter": "teacher2", "verdict": "rejected"}),
    ("B5", 4, 5, "in_review", {"verdict": "modified"}),
    ("A5", 20, 4, "in_review", {"reporter": "teacher"}),
    # New
    ("A4", 9, 3, "new", {"reporter": "teacher2"}),
    ("A7", 14, 2.5, "new", {"reporter": "teacher2"}),
    ("A8", 16, 2, "new", {"reporter": "teacher"}),
    ("B3", 5, 1.2, "new", {}),
    ("A2", 3, 1, "new", {"reporter": "teacher"}),  # main demo case: four rules combine
    ("B2", 11, 0.3, "new", {}),                    # urgent wellbeing request: sensitive
]

ORDER = ["new", "in_review", "assessed", "referred", "in_follow_up", "closed"]


def seed(db: Session, language: str = "en") -> dict:
    lang = language if language in ("en", "fr") else "en"
    rng = random.Random(42)
    settings = get_settings()
    now = datetime.now(timezone.utc)
    today = date.today()
    pw = hash_password(settings.demo_password)

    # Staff and admin
    users: dict[str, User] = {}
    for acc in DEMO_ACCOUNTS + EXTRA_STAFF:
        users_key = acc["email"].split("@")[0]
        u = User(email=acc["email"], name=acc["name"], role=acc["role"], password_hash=pw,
                 department="Engineering" if acc["role"] != "admin" else "Student affairs",
                 can_view_sensitive=acc["email"].startswith("advisor@"))
        db.add(u)
        users[users_key] = u
    db.flush()

    # Students (all synthetic). Mild default indicators; scenario values override below.
    students: dict[int, StudentProfile] = {}
    class_sizes: dict[tuple[str, str], int] = {}
    contact_rng = random.Random(7)  # separate generator, so the other demo data does not change
    for n in range(1, 21):
        s = StudentProfile(
            pseudonym=f"S-{n:02d}", full_name=STUDENT_NAMES[n],
            student_number=f"{21 + n % 4}-{1000 + (n * 7919) % 9000:04d}", program=rng.choice(PROGRAMS), level=rng.choice(LEVELS),
            absences_30d=rng.randint(0, 2), grade_change=round(rng.uniform(-1.5, 1.5), 1),
            missed_deadlines=rng.randint(0, 1),
        )
        # Class group: students of the same level and specialty are split into two groups in turn.
        key = (s.program, s.level)
        class_sizes[key] = class_sizes.get(key, 0) + 1
        s.class_group = str((class_sizes[key] - 1) % 2 + 1)
        if n == 7:
            account = users["student"]
        else:
            # Every synthetic student has an account so their requests have a real author.
            # Only S-07 is offered on the login screen.
            account = User(email=f"s{n:02d}@{DOMAIN}", name=STUDENT_NAMES[n], role="student",
                           password_hash=pw)
            db.add(account)
            db.flush()
        s.user_id = account.id
        if n != 7:
            s.preferred_channel = contact_rng.choice(CHANNELS)
            s.preferred_time = contact_rng.choice(TIMES)
        db.add(s)
        students[n] = s
        users[f"s{n:02d}"] = account
    db.flush()

    # Resources and rules
    resources: dict[str, Resource] = {}
    for code, type_, cat, en, fr, visible in texts.RESOURCES:
        r = Resource(code=code, type=type_, category=cat, name_en=en, name_fr=fr, student_visible=visible,
                     contact=f"{code.replace('_', '-')}@university.example (placeholder)")
        db.add(r)
        resources[code] = r
    for rule in DEFAULT_RULES:
        definition = {k: v for k, v in rule.items() if k != "code"}
        db.add(Rule(code=rule["code"], version=1, active=True, definition=definition))
    db.flush()

    advisor, advisor2 = users["advisor"], users["advisor2"]
    default_resource = {"academic": "tutoring", "attendance": "advising", "study_methods": "coaching",
                        "wellbeing": "counselling", "administrative": "student_affairs",
                        "orientation": "pro_relations"}

    for scenario, n, days_ago, final, opts in PLAN:
        sc = SCENARIOS[scenario]
        student = students[n]
        t0 = now - timedelta(days=days_ago)
        if sc["source"] == "staff":
            student.absences_30d, student.grade_change, student.missed_deadlines = sc["abs"], sc["grade"], sc["dl"]
            creator = users[opts.get("reporter", "teacher")]
            case = new_case(db, student_id=student.id, source="staff", creator=creator,
                            description=texts.DESCRIPTIONS[scenario][lang], requested_category=None,
                            self_urgency=None, tags=list(sc["tags"]), absences_30d=sc["abs"],
                            grade_change=sc["grade"], missed_deadlines=sc["dl"], at=t0)
        else:
            creator = users[f"s{n:02d}"]
            case = new_case(db, student_id=student.id, source="student", creator=creator,
                            description=texts.DESCRIPTIONS[scenario][lang], requested_category=sc["category"],
                            self_urgency=sc["urgency"], tags=[], absences_30d=student.absences_30d,
                            grade_change=student.grade_change, missed_deadlines=student.missed_deadlines, at=t0)
            db.add(Consent(user_id=creator.id, case_id=case.id, notice_version=settings.consent_notice_version,
                           accepted_at=t0))
        db.flush()

        steps = ORDER.index(final)
        if steps == 0:
            continue
        # Space the steps over the time since creation, always in the past.
        span = timedelta(days=days_ago) * 0.85
        gap = span / (steps + 2)

        def at(k: int) -> datetime:
            return t0 + gap * k

        suggestion = db.execute(select(Suggestion).where(Suggestion.case_id == case.id)).scalar_one()
        owner = advisor if (case.sensitive or n % 2 == 1) else advisor2

        # 1. Decision on the suggestion -> in_review
        verdict = opts.get("verdict", "accepted" if not suggestion.manual_review else "modified")
        category = suggestion.category or "academic"
        urgency = suggestion.urgency
        reason = None
        if verdict == "modified":
            urgency = "medium"
            reason = texts.DECISION_REASONS["modified"][lang]
        elif verdict == "rejected":
            reason = texts.DECISION_REASONS["rejected"][lang]
            urgency = "low"
        db.add(Decision(case_id=case.id, suggestion_id=suggestion.id, advisor_id=owner.id, verdict=verdict,
                        final_category=category, final_urgency=urgency, reason=reason, created_at=at(1)))
        case.category, case.urgency, case.owner_id = category, urgency, owner.id
        add_event(db, case, "decision_recorded", owner,
                  {"verdict": verdict, "category": category, "urgency": urgency, "reason": reason}, at=at(1))
        transition(db, case, "in_review", owner, at=at(1))
        if steps == 1:
            continue

        # 2. Assessment -> assessed
        db.add(Assessment(case_id=case.id, advisor_id=owner.id, notes=texts.ASSESSMENT_NOTES[category][lang],
                          category=category, urgency=urgency, created_at=at(2)))
        add_event(db, case, "assessed", owner, {"category": category, "urgency": urgency}, at=at(2))
        transition(db, case, "assessed", owner, at=at(2))
        if steps == 2:
            continue

        # 3. Referral -> referred
        res = resources[opts.get("resource", default_resource[category])]
        db.add(Referral(case_id=case.id, resource_id=res.id, reason=texts.REFERRAL_REASONS[category][lang],
                        referred_by_id=owner.id, created_at=at(3)))
        add_event(db, case, "referred", owner, {"resource_en": res.name_en, "resource_fr": res.name_fr,
                                                "reason": texts.REFERRAL_REASONS[category][lang]}, at=at(3))
        transition(db, case, "referred", owner, at=at(3))
        if steps == 3:
            continue

        # 4. Actions and review date -> in_follow_up
        action_owner = users["teacher"] if opts.get("teacher_action") else (
            users["teacher2"] if opts.get("overdue_action") else owner)
        for i, text in enumerate(texts.ACTIONS[category][:2]):
            due = today + timedelta(days=4 + 3 * i)
            if opts.get("overdue_action") and i == 0:
                due = today - timedelta(days=2)
            if final == "closed":
                due = (t0 + gap * 5).date()
            a = Action(case_id=case.id, description=text[lang], owner_id=action_owner.id if i == 0 else owner.id,
                       due_date=due, created_at=at(4))
            db.add(a)
            db.flush()
            add_event(db, case, "action_created", owner, {
                "action_id": a.id, "description": a.description,
                "owner": (action_owner if i == 0 else owner).name, "due_date": due.isoformat()}, at=at(4))
            if final == "closed" or (opts.get("done_action") and i == 0):
                a.status, a.comment, a.completed_at = "done", texts.ACTION_DONE_COMMENT[lang], at(5)
                add_event(db, case, "action_completed", a.owner if a.owner else owner, {
                    "action_id": a.id, "description": a.description, "comment": a.comment}, at=at(5))
        review = today - timedelta(days=3) if opts.get("overdue_review") else today + timedelta(days=5 + n % 4)
        case.next_review_date = review if final != "closed" else (t0 + gap * 5).date()
        add_event(db, case, "review_scheduled", owner, {"date": case.next_review_date.isoformat()}, at=at(4))
        transition(db, case, "in_follow_up", owner, at=at(4))
        if steps == 4:
            continue

        # 5. Outcome -> closed
        result = opts["outcome"]
        db.add(Outcome(case_id=case.id, result=result, note=texts.OUTCOME_NOTES[result][lang],
                       recorded_by_id=owner.id, created_at=at(6)))
        add_event(db, case, "outcome_recorded", owner,
                  {"result": result, "note": texts.OUTCOME_NOTES[result][lang]}, at=at(6))
        transition(db, case, "closed", owner, at=at(6))

    seed_feedback(db, users, lang)
    seed_notifications(db, users)
    db.add(AppMeta(key="schema_version", value=SCHEMA_VERSION))
    db.commit()
    return {
        "language": lang,
        "students": len(students),
        "cases": db.scalar(select(Case.id).order_by(Case.id.desc()).limit(1)) or 0,
        "accounts": [a["email"] for a in DEMO_ACCOUNTS],
    }


# Student number -> rating for closed requests. S-07 is left without feedback so the demo can show the prompt.
FEEDBACK = {2: 5, 14: 4, 12: 5, 9: 3, 5: 4}


def seed_feedback(db: Session, users: dict, lang: str) -> None:
    for n, rating in FEEDBACK.items():
        case = db.execute(
            select(Case).where(Case.created_by_id == users[f"s{n:02d}"].id, Case.status == "closed")
        ).scalar_one()
        when = (case.closed_at or datetime.now(timezone.utc)) + timedelta(days=1)
        db.add(Feedback(case_id=case.id, user_id=users[f"s{n:02d}"].id, rating=rating,
                        comment=texts.FEEDBACK_COMMENTS[rating][lang] if rating in texts.FEEDBACK_COMMENTS else None,
                        created_at=when))
        add_event(db, case, "feedback_received", users[f"s{n:02d}"], {"rating": rating}, at=when)
    db.flush()


def seed_notifications(db: Session, users: dict) -> None:
    """A few realistic notices, so each demo account has something in the bell. Most are already read."""
    demo_unread = {users["student"].id, users["teacher"].id, users["advisor"].id, users["advisor2"].id}
    advisors = [users["advisor"], users["advisor2"]]

    def last_event_time(case: Case):
        return db.scalar(select(CaseEvent.created_at).where(CaseEvent.case_id == case.id)
                         .order_by(CaseEvent.created_at.desc()).limit(1))

    for case in db.execute(select(Case).order_by(Case.id)).scalars():
        when = last_event_time(case) or case.created_at
        if case.status == "new":
            for adv in advisors:
                if case.sensitive and not adv.can_view_sensitive:
                    continue
                db.add(Notification(user_id=adv.id, type="case_new", case_id=case.id, created_at=case.created_at,
                                    read=False, payload={"reference": case.reference,
                                                         "category": case.category, "urgency": case.urgency}))
            continue
        kind = "request_update" if case.source == "student" else "concern_update"
        waiting_feedback = case.status == "closed" and case.source == "student" and not db.execute(
            select(Feedback.id).where(Feedback.case_id == case.id)).first()
        if waiting_feedback:
            kind = "feedback_request"
        unread = case.created_by_id in demo_unread and (case.status != "closed" or waiting_feedback)
        db.add(Notification(user_id=case.created_by_id, type=kind, case_id=case.id, created_at=when,
                            read=not unread, payload={"reference": case.reference, "status": case.status}))
    for action in db.execute(select(Action).where(Action.status == "open")).scalars():
        db.add(Notification(user_id=action.owner_id, type="action_assigned", case_id=action.case_id,
                            created_at=action.created_at, read=action.owner_id not in demo_unread,
                            payload={"reference": action.case.reference, "due_date": action.due_date.isoformat()}))
    db.flush()


def reset_and_seed(language: str | None = None) -> dict:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        return seed(db, language or get_settings().seed_language)


def schema_is_current(db: Session) -> bool:
    try:
        row = db.get(AppMeta, "schema_version")
        if row is None or row.value != SCHEMA_VERSION:
            return False
        db.execute(select(User.language, StudentProfile.preferred_channel).limit(1))  # columns exist
        return True
    except Exception:
        db.rollback()
        return False


def seed_if_empty() -> None:
    settings = get_settings()
    with SessionLocal() as db:
        if settings.demo_mode and not schema_is_current(db):
            db.close()
            # Demo databases hold only synthetic data, so an older layout is simply rebuilt.
            reset_and_seed(settings.seed_language)
            return
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.execute(select(User.id).limit(1)).first() is None:
            seed(db, settings.seed_language)
