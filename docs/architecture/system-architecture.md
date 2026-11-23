# System Architecture: GridPINN Platform

## 1. Architectural Philosophy: Modular Monolith
GridPINN is architected as a **Modular Monolith** for the core backend services, paired with an independently deployable Single-Page Application (SPA) frontend.

```text
+-------------------------------------------------------------------------------+
|                            BROWSER CLIENT (OPERATOR)                          |
+-------------------------------------------------------------------------------+
                                        | HTTPS / WSS
                                        v
+-------------------------------------------------------------------------------+
|                       EDGE DEPLOYMENT (VERCEL CDN)                            |
|                          React + TypeScript + Vite                            |
|    - Routing (React Router)           - State & Cache (TanStack Query)        |
|    - Visualizations (Recharts)         - UI Kit (Tailwind CSS + Lucide Icons)  |
+-------------------------------------------------------------------------------+
                                        | REST API (JSON)
                                        v
+-------------------------------------------------------------------------------+
|                      BACKEND SERVICE (RENDER / RAILWAY / DOCKER)              |
|                               FastAPI on Python 3.11                          |
|                                                                               |
|  +--------------------+   +-----------------------+   +--------------------+  |
|  |  Auth Controller   |   |   Dispatch Service    |   | Historical Service |  |
|  | (JWT, Bcrypt)      |   | (Predict, Compare)    |   | (Audits, Queries)  |  |
|  +--------------------+   +-----------------------+   +--------------------+  |
|            |                          |                          |            |
|            v                          v                          v            |
|  +-------------------------------------------------------------------------+  |
|  |                      DATA ACCESS & PERSISTENCE LAYER                    |  |
|  |                SQLAlchemy ORM + Alembic (PostgreSQL / SQLite)           |  |
|  +-------------------------------------------------------------------------+  |
|                                       |                                       |
|         +-----------------------------+-----------------------------+         |
|         |                                                           |         |
|         v                                                           v         |
|  +---------------------------------+             +-------------------------+  |
|  |          ML SERVICE ENGINE      |             |     SOLVER SERVICE      |  |
|  |  - PyTorch PINN Model           |             |  - pandapower AC-OPF    |  |
|  |  - Plain NN Baseline            |             |  - CVXPY DC-OPF (LP/QP) |  |
|  |  - Ybus Residual Engine         |             |  - Jabr SOCP Bound      |  |
|  +---------------------------------+             +-------------------------+  |
+-------------------------------------------------------------------------------+
                                        | SQL (TCP 5432)
                                        v
+-------------------------------------------------------------------------------+
|                             MANAGED DATABASE (POSTGRESQL)                     |
|            Users, Grid Cases, Dispatches, Results, Violation Audits            |
+-------------------------------------------------------------------------------+
```

## 2. Component Decoupling
1. **Frontend (`frontend/`):** Clean separation of UI views (`pages/`), reusable components (`components/`), API clients (`services/`), and TypeScript schemas (`types/`).
2. **Backend (`backend/`):** Implements Clean Architecture with API routes (`app/api/`), business services (`app/services/`), database models (`app/models/`), and data transfer schemas (`app/schemas/`).
3. **ML Engine (`ml/`):** PyTorch models, custom loss modules, training scripts, and preprocessing scalers that can run inside the backend service or stand alone in worker pipelines.
4. **Solver Layer (`solvers/`):** Standalone numerical wrappers for non-linear AC-OPF (`pandapower`), convex DC-OPF (`CVXPY`), and Jabr SOCP conic relaxation.
