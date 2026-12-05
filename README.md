<div align="center">

# BriefReady

### *From Ambiguity to Execution: Structuring Vague Project Requests*

[![React 18](https://img.shields.io/badge/React-18-0E5A54?style=for-the-badge&logo=react&logoColor=white)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-Frontend-0E5A54?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-Styled-0E5A54?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Gemini AI](https://img.shields.io/badge/Gemini-JSON_Mode-E77B5B?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Firebase Firestore](https://img.shields.io/badge/Firebase-Firestore_Sync-E77B5B?style=for-the-badge&logo=firebase&logoColor=white)](https://firebase.google.com/)

**AI-powered requirement auditing, evidence-grounded brief generation, and zero-login client clarification.**

Built by **Team GLITCH** — **BVS Sreehaas** & **P. Laasya Nidhi**

</div>

---

## Table of Contents

- [The Problem](#the-problem)
- [Target Audience](#target-audience)
- [Our Solution](#our-solution)
- [Why BriefReady Is Unique](#why-briefready-is-unique)
- [Key Features & End-to-End Workflow](#key-features--end-to-end-workflow)
- [AI Intelligence & Trust Guardrails](#ai-intelligence--trust-guardrails)
- [Technology Stack & Architecture](#technology-stack--architecture)
- [Quick Start](#quick-start)
- [Team GLITCH](#team-glitch)

---

## The Problem

Clients routinely approach developers, freelancers, and agencies with **vague, informal, or incomplete project ideas**—scattered across emails, chat threads, or brief call notes—without clear scope, technical constraints, or expected outcomes.

### Existing Challenges

| Challenge | What Happens in Practice |
| :--- | :--- |
| **Vague & Ambiguous Instructions** | Requests rely on open-ended phrasing (*"make it modern"*, *"fast"*, *"like Uber"*) with no measurable criteria. |
| **Missing Features & Details** | Critical specifications—auth, integrations, budgets, timelines, edge cases—are left unstated. |
| **Conflicting Requirements** | Clients accidentally contradict themselves across paragraphs (e.g., *"tight 3-week MVP"* vs. *"full custom ERP & multi-tenant portal"*). |
| **Repeated Clarification Cycles** | Teams spend days bouncing back and forth over email and calls just to agree on what is being built. |
| **Unstructured Documentation** | Raw notes are hard to turn into an actionable, traceable specification before coding starts. |

### Consequences

- **Development Delays** caused by late-stage discovery of missing requirements.
- **Scope Creep & Increased Costs** when unverified assumptions turn into unplanned work.
- **Incorrect Feature Implementation** from guessing what the client meant.
- **Rework & Maintenance Overhead** when misaligned expectations surface after delivery.
- **Client Dissatisfaction** driven by misunderstandings between business goals and engineering output.

---

## Target Audience

- **Freelancers** — Protect fixed-price scopes and eliminate endless discovery back-and-forth.
- **Development Teams** — Start sprints with verified requirements, clear deliverables, and flagged risks.
- **Software Agencies** — Standardize client onboarding and generate audit-ready project briefs in minutes.
- **Clients & Project Owners** — Answer focused, jargon-free clarification questions via a single shareable link—no account required.

---

## Our Solution

**BriefReady** bridges the communication gap between non-technical clients and engineering teams by converting unstructured natural-language requests into **verified, editable, evidence-grounded project documentation**.

Instead of hallucinating missing details or blindly summarizing raw text, BriefReady:

1. **Audits raw client input** and classifies every requirement into **`Confirmed`**, **`Unclear`**, or **`Missing`**.
2. **Locks confirmed claims to verbatim client quotes (`[Q-XX]`)** using a deterministic substring verification guard.
3. **Detects vague terminology and requirement contradictions** before a single line of code is written.
4. **Generates a zero-login Client Clarification Form** synced in real time so clients can resolve open questions directly.
5. **Re-audits client replies** in a closed feedback loop to recalculate the **Readiness Score** and produce a final **Editable Brief**, **Deliverables Checklist**, and **Developer Report**.

---

## Why BriefReady Is Unique

| Pillar | What It Means |
| :--- | :--- |
| **01 · Evidence-Grounded AI** | Every `Confirmed` requirement must link to an exact verbatim quote (`[Q-XX]`) from the client's original text. Clicking any quote or badge cross-highlights the exact source wording. |
| **02 · Human-in-the-Loop Intelligence** | Unconfirmed gaps are explicitly marked **`To be confirmed`**—never guessed—and resolved through a live, zero-login client clarification workflow. |
| **03 · Adaptive Intelligence** | Combines structured Gemini JSON-mode auditing (`temperature: 0`), deterministic verification guardrails, real-time Firestore reply syncing, and a silent local forensic fallback for uninterrupted operation. |

---

## Key Features & End-to-End Workflow

```mermaid
flowchart LR
    A["1. Client Input<br/>(Paste Text / .txt / .md)"] --> B["2. Analyze & Extract<br/>(Gemini JSON + Guard)"]
    B --> C["3. Classify & Validate<br/>(Confirmed / Unclear / Missing)"]
    C --> D["4. Gap & Conflict Analysis<br/>(Vague Terms & Contradictions)"]
    D --> E["5. Zero-Login Clarification<br/>(Shareable Client Form)"]
    E --> F["6. Real-Time Reply Sync<br/>(Firestore Live Update)"]
    F --> G["7. AI Re-Audit Loop<br/>(Updated Readiness Score)"]
    G --> H["8. Execution Ready<br/>(Editable Brief, Deliverables & Report)"]
```

### Workspace Capabilities

- **Dual-Layer Source Evidence Viewer**
  - Highlights verified verbatim quotes (`[Q-XX]`) in emerald/teal and vague/ambiguous phrases (`VAGUE`) in amber with dark tooltips.
  - Bidirectional scroll-and-pulse cross-highlighting between the source text and extracted brief items.
- **Structured 3-Column Audit Workspace**
  - **Panel 1 — Client Brief Input:** Paste raw emails/notes or drop `.txt` / `.md` files above a dedicated Dual-Layer Original Source Wording viewer.
  - **Panel 2 — Extracted Brief & Deliverables:** View `Confirmed`, `Unclear`, and `Missing` classifications, edit inline fields with `To be confirmed` safety locks, inspect detected contradictions, and manage the deliverables checklist.
  - **Panel 3 — Client Clarification Questions:** Prioritized questions tied to gaps and conflicts, with live status tracking (`Answered` indicators when client replies sync in) and 1-click copy/share formatting.
- **Zero-Login Client Clarification Page**
  - Clients open a dedicated view to answer only the open questions for their project—no sign-up or workspace access required.
  - Submitted answers sync back to the developer's workspace in real time via Firebase Firestore, triggering a highlighted **Re-Audit** prompt.
- **Developer Report Export**
  - Generates a clean, structured Developer Report summarizing scope, confirmed requirements, unresolved risks, deliverables, and readiness score.

---

## AI Intelligence & Trust Guardrails

BriefReady is engineered so the AI **cannot silently invent requirements**:

- **Structured JSON Schema Mode (`temperature: 0`)** — Powered by `gemini-3.5-flash-lite` via a server-side Node.js API proxy (`frontend/api/_lib/geminiBrief.js`), ensuring deterministic, schema-compliant responses while keeping API keys off the client.
- **Deterministic Quote-Lock Substring Verification (`verifyBriefPayload`)** — After the model responds, the server checks that every `[Q-XX]` quote attributed to a `Confirmed` requirement actually exists in the client's original input. Any unverified claim is automatically downgraded to `Unclear` / `"To be confirmed"`.
- **Contradiction & Risk Detection** — Automatically surfaces conflicting timeline, budget, or scope statements so teams address tradeoffs early.
- **Readiness Score Algorithm** — Quantifies specification completeness across confirmed scope, unresolved gaps, and active conflicts, updating dynamically after every **Re-Audit**.
- **Resilient Local Forensic Fallback (`frontend/src/lib/localAnalyzer.js`)** — Keeps extraction and clarification generation functional even without external API connectivity.

---

## Technology Stack & Architecture

| Layer | Technologies |
| :--- | :--- |
| **Frontend UI** | React 18, Vite, Tailwind CSS, shadcn/ui, `lucide-react` |
| **API Proxy & Serverless** | Node.js Serverless Proxy (`frontend/server.js`, `frontend/api/analyze.js`, `frontend/api/re-audit.js`) |
| **AI Pipeline** | Google Gemini (`gemini-3.5-flash-lite`, JSON mode at `temperature: 0`) + Deterministic Quote-Lock Guard |
| **Real-Time Sync & Storage** | Firebase Firestore (`onSnapshot` live client reply sync) + `localStorage` |
| **Testing** | Vitest (`tests/unit/briefReady.unit.test.js`) & Playwright (`tests/e2e/briefReady.e2e.spec.js`) |

### Project Structure

```text
BriefReady/
├── frontend/                  # React 18 + Vite + Tailwind + Node.js API Proxy
│   ├── api/                   # Serverless endpoints (analyze.js, re-audit.js, _lib/geminiBrief.js)
│   ├── src/
│   │   ├── components/        # Workspace panels, EvidenceViewer, ClientForm, DeveloperReportDialog
│   │   ├── hooks/             # useBriefWorkspace (state + Firestore live sync)
│   │   └── lib/               # firebase.js, localAnalyzer.js, brief utilities
│   ├── tests/                 # Vitest unit tests & Playwright E2E specs
│   ├── server.js              # Local Node.js API proxy server
│   └── package.json           # dev, api, dev:all, build, test:unit, test:e2e
├── backend/                   # Python FastAPI backend
└── README.md
```

---

## Quick Start

### Prerequisites

- **Node.js** (v18+ recommended) and **npm**
- A **Gemini API key** (configured in `frontend/.env` for live AI auditing; local fallback works without one)

### Run the Frontend & API Proxy

```bash
cd frontend
npm install
npm run dev:all
```

This starts:
- **Node.js API Proxy** on `http://127.0.0.1:3001`
- **Vite Dev Server** on `http://localhost:5173`

### Verification & Build

```bash
# Run unit tests (Vitest)
npm run test:unit

# Build production bundle
npm run build
```

---

## Team GLITCH

| Member | Focus & Contributions |
| :--- | :--- |
| **BVS Sreehaas** | **AI Pipeline & Backend Architecture** — Structured Gemini JSON prompt design (`temperature: 0`), Deterministic Quote-Lock substring verification engine, contradiction & risk detection, Readiness Score algorithm, Node.js API proxy, and Firebase Firestore real-time reply sync. |
| **P. Laasya Nidhi** | **Frontend UI/UX & Interactive Traceability** — Split-screen workspace and visual status system (`Confirmed` / `Unclear` / `Missing`), click-to-highlight Evidence-to-Brief source cross-highlighting, inline editable brief with `To be confirmed` locks, deliverables checklist, and zero-login Client Clarification Form UI. |

---

<div align="center">

*BriefReady — Turn vague client ideas into verified, execution-ready project briefs.*

</div>
