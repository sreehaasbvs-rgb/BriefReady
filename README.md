<div align="center">

# BriefReady

### *From Ambiguity to Execution: Deterministic Requirement Intelligence & Client Clarification*

[![React 19](https://img.shields.io/badge/React-19-0E5A54?style=for-the-badge&logo=react&logoColor=white)](https://react.dev/)
[![Vite 6](https://img.shields.io/badge/Vite-6-0E5A54?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-0E5A54?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy 2](https://img.shields.io/badge/SQLAlchemy-2-E77B5B?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![23 Languages](https://img.shields.io/badge/Localization-23_Languages-E77B5B?style=for-the-badge)](#core-features)

**AI-assisted deterministic requirement intelligence, evidence-locked brief auditing, zero-login client clarification in 23 languages, and execution report generation.**

Built by **Team GLITCH** — **Sreehaas BVS** & **Laasya Nidhi P**

</div>

---

## Table of Contents

- [1. Overview & Judge Demo Access](#1-overview--judge-demo-access)
- [2. Core Features](#2-core-features)
- [3. Post-Round 2 Improvements](#3-post-round-2-improvements)
- [4. Architecture & Tech Stack](#4-architecture--tech-stack)
- [5. Local Setup & Running Instructions](#5-local-setup--running-instructions)
- [6. Running Automated Tests](#6-running-automated-tests)
- [7. Product Roadmap](#7-product-roadmap)
- [8. Team Contributions](#8-team-contributions)

---

## 1. Overview & Judge Demo Access

**BriefReady** helps freelancers, software agencies, and engineering teams turn unstructured, multi-speaker client briefs (WhatsApp/Slack chat threads, call notes, or mixed-language messages) into **verified, quote-grounded requirements**, **prioritized clarification workflows**, and **execution-ready project reports**—without hallucinating unstated scope.

### Judge / Demo Access

The FastAPI backend automatically seeds the demo account on startup (`ensure_demo_user`), and the Login page includes a dedicated **Judge / Demo Access** card with one-click credential filling (`Fill Demo Credentials`) and instant demo sign-in (`Continue with Live Demo Account`):

| Credential | Value |
| :--- | :--- |
| **Email** | `demo@briefready.ai` |
| **Password** | `Demo@1234` |

- **Live Frontend:** [https://brief-ready-web-one.vercel.app](https://brief-ready-web-one.vercel.app)
- **Live Backend API:** [https://brief-ready-ten.vercel.app](https://brief-ready-ten.vercel.app)

---

## 2. Core Features

- **7-Step Guided Workspace (`Overview` → `Requirements` → `Questions` → `Client Form` → `Responses` → `Reanalysis` → `Execution Report`):**
  1. **Overview:** Submit raw project briefs with independent input-language auto-detection and output-language selection.
  2. **Requirements:** Review extracted requirements categorized into `Functional`, `Non-functional`, `UI/UX`, `Technical`, `Infrastructure`, `Business`, `Constraint`, and `Unclear`, with validation statuses (`Supported`, `Needs Review`, `Confirmed`, `Unsupported`), source quotes, and **post-approval impact tracking**.
  3. **Questions:** Curate prioritized (`High` / `Medium` / `Low`) clarification questions with approve/reject controls, inline editing, priority reordering, and custom question creation.
  4. **Client Form:** Generate a dynamic clarification form and public zero-login shareable link (`/client-form/:token`).
  5. **Responses:** Review submitted client answers, selected choices, and additional notes.
  6. **Reanalysis:** Run semantic post-clarification reanalysis comparing initial requirements against confirmed client replies while separating resolved decisions from unresolved gaps.
  7. **Execution Report:** Generate a structured blueprint covering Project Overview, Confirmed Features, Functional Specs, UI/UX Specs, Technical & Infrastructure Requirements, Deliverables, Grouped Development Tasks (`T-01`+), Dependencies & Constraints, Pending Client Decisions, and Advisory Recommendations.
- **Quote-Locked Requirement Extraction:** Preserves verbatim `source_sentence` evidence on every requirement and blocks ungrounded assertions from entering confirmed scope.
- **Automated Contradiction & Conditional Dependency Detection:** Surfaces inter-speaker contradictions (`skip offline storage` vs. `zero cellular signal`, `skip RFID... use facial-recognition` vs. `use RFID instead of face scans`, `skip NFC... scan QR` vs. `use NFC instead of paper QR`) and conditional vendor branches (`if ...; otherwise ...`) as Priority-1 `High` clarification questions citing both sides.
- **Zero-Login Client Form with 23-Language Localization:** Supports English + all 22 constitutionally scheduled Indian languages (`hi`, `te`, `ta`, `kn`, `ml`, `bn`, `mr`, `gu`, `pa`, `ur`, `as`, `or`, `ne`, `kok`, `mai`, `doi`, `brx`, `sa`, `mni`, `sat`, `ks`, `sd`), script-aware line-height, and automatic RTL layout (`ur`, `ks`, `sd`) while submitting canonical English option values cleanly to FastAPI.

---

## 3. Post-Round 2 Improvements

- **Mixed-Chat & Multi-Speaker Thread Intelligence (`preprocessing.py`, `extractor.py`, `conflicts.py`):**
  - Strips bracketed chat timestamps (`[10:14 AM, 12/11/2026] Speaker (Role):`), conversational greetings (`Morning team!`, `Good catch Meera`), acknowledgments (`Fair point Ananya`, `Agreed`, `Makes sense`), sign-offs (`Let's get started ASAP!`), lead-ins (`Also add `, `We also need `), and pre-em-dash meta-intro clauses (`Sharing quick notes from our depot sync for VoltPulse—...`).
  - Honors mid-thread scope retractions (`scratch ...`, `drop ... from v1`, `actually no ...`), including token-overlap matching and **partial branch removal on coordinated `X and Y` sentences** (dropping retracted `X` while keeping surviving `Y`).
  - Detects polarity and replacement reversals (`skip/avoid <A> ... use <B>` vs. `must/use <A'> instead of <B'>`) ignoring descriptive modifiers (`rugged`, `waterproof`, `industrial`, `printed paper`).
- **Post-Approval Impact Tracking (`impact_service.py`, `RequirementReviewPage.jsx`, `ExecutionReportPage.jsx`):**
  - Tracks structured before/after diffs (`added`, `modified`, `removed`) after baseline sign-off and maps affected scope deterministically to roadmap tasks (`T-01`–`T-05`) with visual diff badges and highlighted roadmap tasks.
- **Reanalysis & Execution Report Cleanup (`response_service.py`, `reply_analysis.py`, `reanalysis_service.py`, `report_service.py`):**
  - Replaces rejected contradiction headlines (`skip ...`) with the confirmed client resolution instead of appending parenthetical notes.
  - Resolves explicit conditional baseline answers (`Ship fallback in v1 and add live toggle in Phase 2`, `Lock ... as the v1 baseline`), supersedes raw unconfirmed `if ...; otherwise ...` clauses, maps `Yes`/`No` replies semantically, and deduplicates Section 7 (`Pending Client Decisions`) cleanly while excluding rejected questions.
- **Domain/Role Gating & 23-Language UI/Question Coverage (`missing_info.py`, `question_generator.py`, `frontend/src/i18n/`):**
  - Gates consumer `UPI` / `Cash on delivery` and storefront `update content, items, or prices` prompts away from B2B billing/operations portals, scaffolds B2B billing workflow prompts, scopes `faculty`/`student` templates strictly to academic contexts, expands operational role detection, and delivers 100% 23-language key parity verified by `verifyI18n.mjs`.

---

## 4. Architecture & Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend UI** | React 19, Vite 6, React Router 7, Framer Motion 12, GSAP 3, `lucide-react`, custom editorial CSS design tokens (`tokens.css` / `global.css`) |
| **Backend API** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| **Database & ORM** | SQLAlchemy 2 + SQLite (`briefready.db` locally; `/tmp/briefready.db` or `DATABASE_URL` on serverless) |
| **NLP & Intelligence Engine** | Deterministic multi-stage pipeline: preprocessing & 23-language normalization (`app/nlp/`), extraction & conflict/conditional detection (`app/extraction/`), context classifier (`app/classification/`), quote validator (`app/validation/`), priority question generator (`app/generation/`), reply analyzer & post-clarification reanalysis (`app/services/`) |
| **Testing & Verification** | Pytest (`backend/tests/`), i18n parity check (`frontend/scripts/verifyI18n.mjs`), Vite production build |

### Repository Layout

```text
BriefReady/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # Auth, projects, questions, forms, public_forms endpoints
│   │   ├── classification/      # Requirement category classifier
│   │   ├── core/                # Password scrypt hashing, bearer session auth, ownership checks
│   │   ├── database/            # SQLAlchemy engine, schema migrations, repository queries
│   │   ├── extraction/          # Extractor, conflicts/conditionals, missing-info rules
│   │   ├── forms/               # Form generation, shareable token links, clause-level reply splitter
│   │   ├── generation/          # Priority-ordered clarification question generator
│   │   ├── models/              # ORM models (User, Project, Requirement, Questions, Forms, Report)
│   │   ├── nlp/                 # Chat preprocessing, 22-language normalization, localization, reply analysis
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # Initial analysis, post-clarification reanalysis, impact tracking, report builder
│   │   ├── validation/          # Source-quote & contradiction validation
│   │   └── main.py              # FastAPI app, CORS, startup init_db + ensure_demo_user
│   ├── tests/                   # Unit, regression, multilingual, and end-to-end API pytest suite
│   └── requirements.txt
├── frontend/
│   ├── scripts/verifyI18n.mjs   # 23-language parity & no-English-fallback verification script
│   ├── src/
│   │   ├── api/client.js        # REST API client
│   │   ├── components/          # Shared auth/common/motion components
│   │   ├── context/             # AuthContext & LanguageContext (RTL + script line-height handling)
│   │   ├── i18n/                # 23-language dictionaries & question card localizer
│   │   ├── layouts/             # WorkspaceLayout (rail, mobile stage strip, breadcrumb, language switcher)
│   │   ├── pages/               # 7 workspace stages, login/signup, projects dashboard, public client form
│   │   └── styles/              # tokens.css & global.css
│   ├── package.json
│   └── vercel.json
└── README.md
```

---

## 5. Local Setup & Running Instructions

### Prerequisites

- **Python** 3.11+
- **Node.js** 18+ and **npm**

### 1) Start the FastAPI Backend (`http://127.0.0.1:8000`)

**Windows PowerShell:**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 2) Start the React + Vite Frontend (`http://localhost:5173`)

Open a second terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

Once both servers are running:
- **Frontend Workspace:** `http://localhost:5173`
- **Backend API & Docs:** `http://127.0.0.1:8000` (`http://127.0.0.1:8000/docs`)
- Sign in immediately using **Judge / Demo Access** (`demo@briefready.ai` / `Demo@1234`) or click **Fill Demo Credentials** / **Continue with Live Demo Account**.

---

## 6. Running Automated Tests

### Backend Test Suite (Pytest)

From the repository root:

```powershell
backend\.venv\Scripts\pytest.exe backend\tests -q
```

*(On macOS/Linux with `backend/.venv` active: `pytest backend/tests -q`)*

### Frontend i18n Parity & Production Build

```bash
npm --prefix frontend run verify:i18n
npm --prefix frontend run build
```

---

## 7. Product Roadmap

- **Phase 1 (Current v1 Release):**
  - 7-stage guided project workspace, mixed-chat preprocessing, quote-locked requirement validation, contradiction & conditional dependency detection, curation queue, zero-login shareable client form, semantic reanalysis, post-approval impact tracking, Execution Report generation, and 23-language localization.
- **Phase 2 (Team Workflow & Issue Sync):**
  - One-click Markdown/PDF Execution Report export, Jira / Linear / GitHub Issues task synchronization, and multi-stakeholder review links with role-attributed sign-off.
- **Phase 3 (Enterprise Document Ingestion & Versioning):**
  - Direct PDF/DOCX RFP document ingestion alongside multi-thread chat imports, versioned requirement baseline diffing across multiple clarification rounds, and organization-level Postgres persistence.

---

## 8. Team Contributions

| Team Member | Ownership | Key Areas |
| :--- | :--- | :--- |
| **Sreehaas BVS** | **UI / UX & Frontend** | React 19 + Vite 6 application, 7-step guided workspace UI (`Overview`, `Requirements`, `Questions`, `Client Form`, `Responses`, `Reanalysis`, `Execution Report`), editorial design system (`tokens.css`, `global.css`), motion & responsive layouts, Judge / Demo Access login UX, post-approval diff badges & roadmap UI highlighting, zero-login client form experience, and 23-language frontend localization (including RTL & script-aware typography). |
| **Laasya Nidhi P** | **Backend, NLP & Data** | FastAPI REST API, authentication & startup demo seeding (`ensure_demo_user`), SQLAlchemy 2 ORM & SQLite persistence, deterministic NLP pipeline (mixed-chat preprocessing, multilingual normalization, requirement extraction, contradiction & conditional dependency detection, retraction handling, quote validation, domain/role-gated question generation), semantic reply analysis & reanalysis, post-approval scope impact engine (`T-01`–`T-05`), Execution Report builder, and the `pytest` test suite. |

---

<div align="center">

*BriefReady — Turn messy client conversations into verified, execution-ready plans.*

</div>
