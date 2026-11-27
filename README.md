<div align="center">

# 🧵 Fil

### One thread, from the first signal to the outcome.

A student-support platform where **a transparent rules engine suggests, a human advisor decides**,<br>
and every referral, action and outcome is recorded until the case is closed.

<br>

![React](https://img.shields.io/badge/React_18-20232a?style=for-the-badge&logo=react&logoColor=61dafb)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ed?style=for-the-badge&logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/tests-44_passing-2e7d5b?style=for-the-badge)
![Languages](https://img.shields.io/badge/FR_%7C_EN-bilingual-173a2b?style=for-the-badge)

[Try it](#-try-it-in-two-minutes) · [Features](#-what-it-does) · [Run it](#-run-it) · [Architecture](#-architecture) · [Rules engine](#-the-rules-engine) · [Privacy](#-privacy-and-ethics-by-design) · [Deploy](#-deployment)

<br>

<img src="docs/screenshots/01-login.png" alt="Fil login screen" width="860">

</div>

> **All data is synthetic.** Student and staff names are invented, and no real student record is used.

---

## ✨ Why Fil

Students who struggle often fall between services: a teacher notices, an advisor never hears, nobody follows up. Fil keeps **one traceable case per concern**:

| | |
| --- | --- |
| 🔎 **Explainable** | Every suggestion shows the rules that matched, the values and the thresholds. |
| 🧑‍🏫 **Human-led** | The engine only suggests. No status change, referral or closure happens without a person. |
| 🔒 **Private by design** | Role-based access, restricted sensitive cases, small groups hidden, audit trail. |
| 🌍 **Open to all** | French and English, large text, high contrast, a home page adapted to each role. |
| 🌱 **Light to run** | No model training, no GPU: one small service and one database. |

---

## 🚀 Try it in two minutes

Open the app and click a demo account on the login screen. Every password is `demo1234`.

| Account | Email | What to try |
| --- | --- | --- |
| 🎓 Student · Yasmine T. | `student@fil.example` | See your next step, set how to be contacted, ask for support, rate a closed request |
| 👩‍🏫 Teacher · Nour B. | `teacher@fil.example` | Home with your actions, report a concern, complete an action assigned to you |
| 🧭 Advisor · Sarra M. | `advisor@fil.example` | What needs you first, full case journey, team workload, reassignment; **can see sensitive cases** |
| 🧭 Advisor · Hedi T. | `advisor2@fil.example` | Same role, **no** access to sensitive cases |
| 🏛️ Administration | `admin@fil.example` | Aggregated dashboard, rules, resources, audit log, demo reset |

**Suggested walkthrough (about 3 minutes)**

1. **Teacher** → *Report a concern*: pick a student, tick *Disengagement*, set absences to 5 and grade change to −4, add a sentence, send.
2. **Advisor Sarra** → *Worklist* → open the new case. Read the suggestion and the **Why this suggestion** panel: rules R1, R2 and R4 matched, with the values and thresholds that triggered them.
3. **Accept** (or **Modify** / **Reject** with a reason) → write the assessment → **Refer** to the tutoring programme → plan an action for Nour with a due date → **Start follow-up**.
4. **Teacher** → mark the action as done. **Advisor** → record the outcome and close. The **timeline** shows every step, who did it and when.
5. Switch **FR / EN** in the top bar at any point.
6. Sign in as **Hedi** – the sensitive cases are not in his worklist, and opening one by URL answers "not found".
7. **Administration** → *Dashboard*: any group under 5 cases shows as `<5`.
8. **Student** → *Settings*: choose phone, afternoon. **Advisor** → open one of Yasmine's cases: the contact preference is shown. As the student, rate the closed request; the advisor sees the rating on that case.

To start again from a clean data set, use **Administration → Demo data**, in French or English.

---

## 📸 Screens

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/02-student-home.png" alt="Student home"><br><sub><b>Student home</b>: the next step, in plain words</sub></td>
    <td width="50%"><img src="docs/screenshots/03-ask-for-support.png" alt="Ask for support"><br><sub><b>Ask for support</b>: choose a need, an urgency, give consent</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/04-report-a-concern.png" alt="Report a concern"><br><sub><b>Teacher</b>: report a concern for a student of a class</sub></td>
    <td width="50%"><img src="docs/screenshots/05-worklist.png" alt="Advisor worklist"><br><sub><b>Advisor worklist</b>: open and overdue cases first</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/06-case-suggestion.png" alt="Case with explained suggestion"><br><sub><b>Explained suggestion</b>: matched rules, values, thresholds; the advisor decides</sub></td>
    <td width="50%"><img src="docs/screenshots/07-dashboard.png" alt="Aggregated dashboard"><br><sub><b>Dashboard</b>: aggregated only, groups under 5 hidden</sub></td>
  </tr>
</table>

---

## 🧩 What it does

| Capability | In the prototype |
| --- | --- |
| **1. Identify support needs** | Student support requests (with a consent notice) and staff concern reports with observation tags and indicators |
| **2. Explainable guidance** | Rule-based suggestion of a support category, resource type and urgency, with a full explanation trace; the advisor accepts, modifies or rejects it, with a mandatory reason for the last two |
| **3. Coordinated support** | Assessment, referral to a resource directory, actions with an owner and a due date |
| **4. Continuous follow-up** | Next review dates, overdue flags, outcome recording, closing and reopening, an append-only timeline |
| **5. Institutional insights** | Aggregated dashboard with small groups hidden; no individual case reaches the admin |
| **6. Pilot evaluation** | Admin records aggregate adoption-funnel snapshots and manual pilot measures; case ownership, next-step and on-time follow-up indicators are derived from app data |

**Adapted to each person.** Every role has its own home page (next step for a student, actions for a teacher, priorities and counts for an advisor). Students choose how and when to be contacted; everyone can set language, text size and high contrast, saved to their profile. A bell shows in-app notifications (new case, action assigned, review due, status change). A student can rate a closed request; advisors see the team workload and can reassign a case, and the dashboard shows the average rating (hidden below 5 responses). Students belong to a class (study level, specialty and group), which teachers and advisors can browse.

Also included: a student view of their own requests in plain language, a *Need help now?* panel and a support resource library for students, sensitive-case restriction, an audit log, versioned rules, and a full French and English interface.

**Case lifecycle.** A case only moves when a person acts. The engine never changes a status.

```mermaid
stateDiagram-v2
    [*] --> New: request or concern
    New --> InReview: advisor decides on the suggestion
    InReview --> Assessed: assessment recorded
    Assessed --> Referred: referral
    Assessed --> InFollowUp: no referral needed
    Referred --> InFollowUp: actions + review date
    InFollowUp --> Closed: outcome recorded
    Closed --> InReview: reopened with a reason
```

---

## 🛠️ Run it

### Option A – Docker (recommended)

Requires Docker with Compose.

```bash
docker compose up --build
```

Open <http://localhost:8000>. PostgreSQL starts, the synthetic data loads on first run, and the API documentation is at <http://localhost:8000/api/docs>.

French demo text: `SEED_LANGUAGE=fr docker compose up --build` (on a fresh database), or reset from the admin screen.

### Option B – Without Docker (development)

Requires Python 3.11+ and Node.js 18+.

**Backend** (terminal 1):

```bash
cd backend
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
cp ../.env.example .env            # then edit DATABASE_URL, or delete that line to use SQLite
uvicorn app.main:app --reload --port 8000
```

**Frontend** (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite forwards `/api` calls to the backend.

No PostgreSQL at hand? Remove `DATABASE_URL` from `backend/.env`: the backend falls back to a local SQLite file, which is fine for a quick try. PostgreSQL remains the target database.

---

## ⚙️ Configuration

All settings are environment variables (see [`.env.example`](.env.example)).

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./fil.db` | PostgreSQL URL, e.g. `postgresql://user:pass@host:5432/fil` |
| `SECRET_KEY` | dev value | Signs session tokens. **Set a long random value in any shared deployment.** |
| `TOKEN_MINUTES` | `120` | Session length |
| `ALLOWED_ORIGINS` | `http://localhost:5173` | CORS origins, comma-separated |
| `DEMO_MODE` | `true` | Shows the one-click demo accounts on the login screen |
| `SEED_ON_START` | `true` | Loads synthetic data when the database is empty |
| `SEED_LANGUAGE` | `en` | Language of the synthetic case text: `en` or `fr` |
| `DEMO_PASSWORD` | `demo1234` | Password of every demo account |
| `MIN_GROUP_SIZE` | `5` | Dashboard hides any figure based on fewer cases |
| `RETENTION_DAYS` | `365` | Retention period shown to students; a placeholder until a university sets its policy |
| `STATIC_DIR` | `static` | Folder of the built React app served by FastAPI |

---

## 🏗️ Architecture

```mermaid
flowchart TB
    U[Browser<br/>student · teacher · advisor · admin] -->|HTTPS| F[React app<br/>one set of screens per role, FR/EN]
    F -->|REST / JSON| B
    subgraph B[FastAPI backend]
        A[Auth and roles] --- W[Cases and workflow] --- E[Rules engine<br/>pure function + trace] --- I[Insights and audit]
    end
    B -->|SQL| D[(PostgreSQL)]
```

| Layer | Technology |
| --- | --- |
| Frontend | React 18, React Router, Vite; hand-written CSS, no UI framework |
| Backend | Python, FastAPI, SQLAlchemy 2, Pydantic |
| Database | PostgreSQL 16 (SQLite accepted for local tries and tests) |
| Decision support | Explainable rule engine in Python; no machine learning, no model training, no GPU |
| Auth | Signed session tokens (JWT), bcrypt password hashes, role checks on every endpoint |
| Delivery | One Docker image (frontend built into it) + PostgreSQL, via Docker Compose |

```text
fil/
├── backend/
│   ├── app/
│   │   ├── api/          routes: auth, student, staff, cases, insights, admin
│   │   ├── engine/       rules.py (engine) and default_rules.py (initial rule set)
│   │   ├── services/     workflow.py: transitions, timeline, suggestions, audit
│   │   ├── seed/         synthetic data and its French/English text
│   │   ├── models.py     data model
│   │   └── main.py       app, routers, static file serving
│   └── tests/            engine, permissions, end-to-end journey
├── frontend/
│   └── src/
│       ├── i18n/         en.js, fr.js (identical keys) and the language provider
│       ├── pages/        one file per screen
│       └── components/   layout, Why panel, timeline, shared UI
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

**Main API endpoints** (full, interactive list at `/api/docs`)

| Endpoint | Role | Purpose |
| --- | --- | --- |
| `POST /api/auth/login` | all | Sign in |
| `POST /api/requests`, `GET /api/requests/mine` | student | Ask for support; follow own requests |
| `POST /api/concerns`, `GET /api/concerns/mine` | teacher, advisor | Report a concern; see its status |
| `GET /api/actions/mine`, `PATCH /api/actions/{id}` | teacher, advisor | Own actions; mark done |
| `GET /api/cases`, `GET /api/cases/{id}` | advisor | Worklist; case page |
| `POST /api/cases/{id}/decision` | advisor | Accept, modify or reject the suggestion |
| `GET/PATCH /api/me/preferences` | all | Language, text size, contrast; contact preference (students) |
| `GET /api/home` | all | Home page data for the signed-in role |
| `GET /api/notifications`, `POST /api/notifications/read` | all | In-app notifications |
| `POST /api/requests/{reference}/feedback` | student | Rate a closed request (once) |
| `GET /api/workload`, `POST /api/cases/{id}/reassign` | advisor | Team workload; move a case to another advisor |
| `POST /api/cases/{id}/assessment` · `/referral` · `/follow-up` · `/outcome` · `/reopen` | advisor | Move the case forward |
| `GET /api/dashboard` | advisor, admin | Aggregated indicators |
| `GET/PATCH /api/admin/rules`, `/admin/resources`, `GET /api/admin/audit`, `GET /api/admin/pilot`, `POST /api/admin/pilot/snapshots`, `POST /api/admin/reset-demo` | admin | Administration and aggregate pilot evaluation |

---

## 📏 The rules engine

The decision support is deliberately **transparent and rule-based**, with no machine learning. It is a pure function (`backend/app/engine/rules.py`): the same inputs always give the same suggestion, and every suggestion stores the rules that matched, the input values and the thresholds.

> ⚠️ **The thresholds are placeholders.** They must be confirmed with student-support professionals before any real use.

| Rule | Condition | Effect |
| --- | --- | --- |
| R1 | Absences in 30 days ≥ 4 | Attendance and engagement · medium |
| R2 | Change in average ≤ −3 points | Academic support (tutoring) · medium |
| R3 | Missed deadlines ≥ 3 | Study methods (coaching) · medium |
| R4 | R1 **and** R2 | Urgency high · priority review |
| R5 | Wellbeing category, or tag "personal difficulty" | Counselling · medium (high if the student marked it urgent) · **sensitive** |
| R6 | Administrative category, or tag "financial concern" | Administrative office · low |
| R7 | Orientation category, or tag "career doubt" | Professional relations · low |
| R8 | 2 or more cases for the student in 90 days | Raise urgency one level · repeat request |
| R9 | Student marked the request urgent | At least medium |
| R10 | Academic, attendance or study-methods category chosen by the student | That category · low |
| R0 | Nothing matched | Manual review: the advisor chooses |

When several categories match, the main suggestion follows this order: wellbeing, academic, attendance, study methods, administrative, orientation. Others appear as "also matched".

**Changing rules.** Rules are stored in the database as data. An admin can turn a rule on or off; each change adds a **new version** and never overwrites the old one, so every past suggestion stays explainable. The initial set lives in `backend/app/engine/default_rules.py`.

**Later, not now.** A learned model could be considered only with validated real data and continued human oversight.

---

## 🌍 French and English

- **Interface:** the `FR | EN` switch in the top bar (and on the login screen) changes every label, status, category, rule explanation and timeline sentence instantly. The choice is remembered in the browser and saved to the user's profile; the first visit follows the browser language.
- **Dictionaries:** `frontend/src/i18n/en.js` and `fr.js` hold the same keys. To add a language, copy one file, translate the values and register it in `i18n/index.jsx`.
- **Free text** (descriptions, notes) is user content and is not translated. The synthetic data set ships in both languages: choose with `SEED_LANGUAGE` or from **Administration → Demo data**.
- **Dates** are formatted for the selected language.

---

## 🔒 Privacy and ethics by design

| Principle | How it shows |
| --- | --- |
| Human decision | The engine only suggests. No status change, referral or closure happens without an advisor's action. Modifying or rejecting a suggestion requires a reason. |
| Explainability | Every suggestion displays the matched rules, input values and thresholds, plus "Suggestion only. You decide." |
| Least privilege | Students see only their own requests in plain language; teachers see only the status of concerns they raised; admins see only counts. Enforced by the API, not just the screens. |
| Sensitive cases | Wellbeing and personal-difficulty cases are restricted to designated advisors (and the owner). Others get "not found". |
| Small groups | Dashboard figures under `MIN_GROUP_SIZE` cases are hidden as `<5`. |
| Consent and minimization | Students see what is stored, who can see it and for how long, and must consent. Forms warn not to share unnecessary health details. No ID number, phone number or medical field exists in the data model. |
| Traceability | Append-only timeline per case, audit log of who opened or changed what, versioned rules. |
| Safety | Students always see a *Need help now?* panel. Its contacts are **placeholders** until an institution supplies real ones; the prototype invents no phone numbers. |
| Lean design | No model training or GPU; one small service and one database. |

Compliance with the data-protection rules that apply must be checked with the partner institution before any real data is used. This prototype is not legal advice.

---

## ✅ Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest -q
```

44 tests cover:

- **Rules engine:** every rule, thresholds, combinations, determinism, disabled rules.
- **Permissions:** the role matrix on every endpoint group, hidden sensitive cases, the student and teacher views carrying no staff notes, dashboard masking.
- **Personalisation:** preferences per role, home pages, notifications (no leak of sensitive cases, nobody notified of their own action), feedback rules, workload counts limited to visible cases, reassignment rules.
- **End-to-end journey:** concern → suggestion → decision → assessment → referral → follow-up → completed action → outcome → reopen, with the timeline checked; consent; rule versioning; demo reset in French.

The tests run on SQLite by default. To run them on PostgreSQL:

```bash
DATABASE_URL=postgresql://user:pass@localhost:5432/fil_test pytest -q
```

---

## 🚢 Deployment

The Docker image serves both the API and the built frontend, so one web service plus one PostgreSQL database is enough. Example on Render (Railway and similar hosts work the same way):

1. Push this repository to GitHub.
2. Create a **PostgreSQL** instance and copy its connection URL.
3. Create a **Web Service** from the repository, runtime **Docker**.
4. Set the environment variables: `DATABASE_URL` (from step 2), `SECRET_KEY` (a long random string), `ALLOWED_ORIGINS` (your service URL), `SEED_LANGUAGE` (`en` or `fr`).
5. Deploy, then open `https://<your-service>/api/health`. It should answer `{"status":"ok"}`.

On free tiers the service may sleep. The first visit can then take up to a minute, so open it a little before showing it.

---

## 🧭 Limits and next steps

**Limits of this prototype**

- Synthetic data only; rule thresholds and resources are placeholders.
- Demo authentication: no single sign-on, no password reset.
- No email or SMS reminders; overdue items are flagged in the app.
- No integration with student information systems or Moodle.
- No automatic escalation when an urgent case is left untouched.

**Before a real pilot**

1. Institutional authorization; agreed hosting, consent, retention and deletion; data-protection check.
2. Validate categories, thresholds and resources with student-support professionals.
3. Limited opt-in pilot in one department, measuring the share of cases with an owner and a next action, follow-ups done on time, and the time needed to retrieve a case's context.
4. Consider integrations and a learned model only after validation, with human oversight.
