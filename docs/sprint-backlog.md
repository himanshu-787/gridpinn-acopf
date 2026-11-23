# GridPINN Agile Roadmap & Sprint Backlog

## 1. Epics & Milestone Overview

| Epic ID | Epic Title | Owner | Target Sprint | Status |
|---|---|:---:|:---:|:---:|
| **EPIC-01** | Repository & Engineering Infrastructure | Hemant / Tech Lead | Sprint 1 | Completed |
| **EPIC-02** | Power System Modeling & Solver Baselines | Himanshu | Sprint 1–2 | In Progress |
| **EPIC-03** | Dataset Pipeline & Data Invariants | Himanshu | Sprint 2 | Ready |
| **EPIC-04** | Plain NN Baseline & PINN Architecture | Himanshu | Sprint 2–3 | Ready |
| **EPIC-05** | Convex SOCP Relaxation & Academic Bounding | Himanshu | Sprint 3 | Ready |
| **EPIC-06** | Database Architecture & Migrations | Hemant | Sprint 3 | Ready |
| **EPIC-07** | Modular FastAPI Backend & Auth | Hemant | Sprint 4 | Ready |
| **EPIC-08** | React + TypeScript Operator Dashboard | Hemant | Sprint 4–5 | Ready |
| **EPIC-09** | Full-Stack Integration & Automated Testing | Both | Sprint 5 | Ready |
| **EPIC-10** | Containerization, CI/CD & Cloud Deployment | Hemant / Tech Lead | Sprint 5–6 | Ready |
| **EPIC-11** | Research Paper, Final Release & Presentation | Himanshu / Tech Lead | Sprint 6 | Ready |

---

## 2. 6-Sprint Execution Schedule (1-Week Sprints)

### Sprint 1: Discovery, Specifications & Mathematical Foundation
- **Sprint Goal:** Establish repository hygiene, formal SRS, IEEE 14-bus admittance matrix validation, and baseline AC-OPF solver.
- **Issues:**
  - `ISSUE-101`: Author project charter, overview, audit, and roadmap (Docs).
  - `ISSUE-102`: Formalize FR, NFR, user stories, and acceptance criteria (Docs).
  - `ISSUE-103`: Setup Git branch protection, PR template, issue templates (DevOps).
  - `ISSUE-104`: Modularize IEEE 14-bus loader and $Y_{\text{bus}}$ complex calculation (Power Systems).
  - `ISSUE-105`: Encapsulate pandapower AC-OPF solver with non-convergence safeguards (Solvers).
- **Definition of Done:** AC-OPF solves on IEEE 14-bus with $<0.001\text{ MW}$ power residual on ground truth.

### Sprint 2: Solvers, Dataset Pipeline & Plain NN Baseline
- **Sprint Goal:** Build the 3,000-scenario dataset pipeline, train the Plain NN baseline, and establish the DC-OPF baseline.
- **Issues:**
  - `ISSUE-201`: Implement repeatable $N=3000$ load scenario generator ($0.8\times\text{--}1.2\times$) with fixed seed.
  - `ISSUE-202`: Implement DC-OPF solver in CVXPY / pandapower.
  - `ISSUE-203`: Construct Plain MLP baseline model with train/val/test splits and standard scaling.
  - `ISSUE-204`: Measure baseline generator MAE, voltage MAE, and constraint violation rates.
- **Definition of Done:** Baseline NN achieves $\text{MAE} \approx 0.187\text{ MW}$; DC-OPF displays $5.38\%$ cost gap.

### Sprint 3: PINN Physics Losses & SOCP Convex Relaxation
- **Sprint Goal:** Integrate active/reactive power residuals ($r_P, r_Q$) and generator limit penalties into PINN training; implement Jabr SOCP lower bound.
- **Issues:**
  - `ISSUE-301`: Implement complex power balance residual loss layer via $S = V (Y_{\text{bus}} V)^*$.
  - `ISSUE-302`: Implement generator capacity penalty loss $\mathcal{L}_{\text{limits}}$.
  - `ISSUE-303`: Perform hyperparameter sweep over $\lambda_{\text{pb}} \in [0, 10]$ and generate Pareto curves.
  - `ISSUE-304`: Implement Jabr SOCP in CVXPY to prove AC-OPF global optimality gap is $\le 0.13\%$.
- **Definition of Done:** PINN achieves $35\%$ reduction in power-balance residual at $\lambda_{\text{pb}} = 0.1$ with $\text{MAE} < 0.20\text{ MW}$.

### Sprint 4: Database Schema & FastAPI Backend Implementation
- **Sprint Goal:** Implement production-grade backend with PostgreSQL persistence, JWT auth, and calculation endpoints.
- **Issues:**
  - `ISSUE-401`: Design SQLAlchemy models: `User`, `GridCase`, `PredictionRun`, `RunResult`, `ConstraintViolation`.
  - `ISSUE-402`: Setup Alembic migration environment.
  - `ISSUE-403`: Implement JWT authentication (`/api/v1/auth/register`, `/api/v1/auth/login`).
  - `ISSUE-404`: Implement dispatch endpoints (`/api/v1/predict`, `/api/v1/solve/acopf`, `/api/v1/compare`).
  - `ISSUE-405`: Implement prediction history queries (`/api/v1/runs`, `/api/v1/runs/{id}`).
- **Definition of Done:** Backend responds with OpenAPI Swagger docs at `/docs`; integration tests pass.

### Sprint 5: React Dashboard & Full-Stack Integration
- **Sprint Goal:** Build the React + TypeScript frontend, integrate with FastAPI, and establish automated tests.
- **Issues:**
  - `ISSUE-501`: Scaffold Vite + React + TypeScript + Tailwind CSS project in `frontend/`.
  - `ISSUE-502`: Build load configuration form for the 11 IEEE 14-bus loads with preset sliders.
  - `ISSUE-503`: Implement Recharts generator dispatch comparison and voltage profile charts.
  - `ISSUE-504`: Implement real-time constraint violation status badges.
  - `ISSUE-505`: Connect frontend to backend API using Axios client.
  - `ISSUE-506`: Build automated `pytest` suite covering physics residuals, API routes, and solvers.
- **Definition of Done:** End-to-end flow from load input to dashboard visualization works seamlessly.

### Sprint 6: Dockerization, CI/CD, Research Paper & Cloud Release
- **Sprint Goal:** Containerize multi-service application, deploy frontend to Vercel and backend to cloud, and author IEEE research paper.
- **Issues:**
  - `ISSUE-601`: Author production Dockerfiles for backend and frontend with multi-stage builds.
  - `ISSUE-602`: Construct `docker-compose.yml` for local and staging orchestration.
  - `ISSUE-603`: Configure GitHub Actions workflow running linting, tests, and build checks.
  - `ISSUE-604`: Deploy frontend to Vercel and verify live environment variable integration.
  - `ISSUE-605`: Author IEEE-format academic paper draft in `docs/research/paper.md`.
  - `ISSUE-606`: Prepare live demo script, viva defense questions, and tag release `v1.0.0`.
- **Definition of Done:** Live deployed application functioning at production URL; full IEEE paper draft finalized.
