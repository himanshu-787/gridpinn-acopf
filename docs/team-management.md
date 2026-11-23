# GridPINN Team Responsibilities & RACI Matrix

## Team Members
- **Himanshu Yadav (CS23B1026):** ML, Physics-Informed Loss Formulations, Power Systems, Solvers & Optimization
- **Hemant Parte (AD23B1022):** Backend Architecture, Frontend Engineering, Database Design & DevOps
- **Antigravity (CTO / Tech Lead / Senior Architect):** System Architecture, Code Reviews, DevOps pipelines, Technical Oversight

---

## RACI Matrix
- **R (Responsible):** The person who performs the work to achieve the deliverable.
- **A (Accountable):** The sole decision maker with ultimate ownership of completion and quality.
- **C (Consulted):** Domain experts whose feedback and review must be incorporated.
- **I (Informed):** Team members kept updated on progress and results.

| Engineering Deliverable | Himanshu | Hemant | Tech Lead |
|---|:---:|:---:|:---:|
| Power Systems Modeling (IEEE 14-bus, Ybus) | **R / A** | I | C |
| Dataset Generation & Convergence Invariants | **R / A** | I | C |
| AC-OPF & DC-OPF Solver Implementations | **R / A** | C | C |
| SOCP Convex Relaxation & Bounding | **R / A** | I | C |
| Baseline NN & PINN Architectures & Training | **R / A** | I | C |
| Physics Loss Formulation ($r_P, r_Q$, limits) | **R / A** | I | C |
| Model Checkpointing & Scaler Serialization | **R** | C | **A** |
| Database Schema & Migrations (PostgreSQL) | C | **R / A** | C |
| FastAPI REST Backend Architecture | C | **R / A** | C |
| Prediction & Comparison API Endpoints | C | **R / A** | C |
| React + TypeScript + Tailwind UI Dashboard | I | **R / A** | C |
| Charting & Visualization Components | I | **R / A** | C |
| Docker & Docker Compose Orchestration | I | **R** | **A** |
| GitHub Actions CI/CD Pipeline | I | **R** | **A** |
| Automated Pytest Test Suite | **R** | **R** | **A** |
| Cloud Deployment (Vercel & Render/Railway) | I | **R** | **A** |
| IEEE Academic Research Paper Draft | **R / A** | C | C |

---

## Code Review & Branching Rules
1. **Branch Protection:** No direct pushes to `main`. All releases flow from `develop` through verified Pull Requests.
2. **Review Requirement:** Every pull request requires at least one peer review and all automated CI checks passing green before merging.
3. **Commit Standards:** Use Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `perf:`, `build:`, `ci:`, `chore:`).
