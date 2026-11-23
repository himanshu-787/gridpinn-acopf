# High-Level Design (HLD)

## 1. System Context & External Actors

```mermaid
C4Context
    title System Context Diagram - GridPINN Platform
    Person(operator, "Grid Dispatch Operator", "Monitors power grid and commands generator setpoints.")
    Person(researcher, "Power Systems Researcher", "Analyzes physical constraint satisfaction and optimization gaps.")
    System(gridpinn, "GridPINN Platform", "Physics-Informed neural dispatch and multi-solver benchmarking engine.")
    System_Ext(pandapower, "pandapower Engine", "Exact non-linear AC-OPF numerical reference.")
    System_Ext(cvxpy, "CVXPY / Clarabel", "Convex DC-OPF and SOCP optimization engine.")
    SystemDb(postgres, "PostgreSQL Database", "Persistent storage for runs, dispatches, users, and audit logs.")

    Rel(operator, gridpinn, "Submits load conditions, views real-time dispatch advice", "HTTPS")
    Rel(researcher, gridpinn, "Benchmarks PINN vs AC-OPF vs DC-OPF, inspects residuals", "HTTPS")
    Rel(gridpinn, pandapower, "Invokes exact AC-OPF solve", "Python IPC")
    Rel(gridpinn, cvxpy, "Invokes convex DC-OPF & SOCP", "Python IPC")
    Rel(gridpinn, postgres, "Reads/writes runs, dispatches, metrics", "SQLAlchemy / TCP")
```

## 2. Subsystem Descriptions

### 2.1 Web Presentation Subsystem (Client)
- Built on Vite, React 18, and TypeScript.
- Provides a fast, accessible, interactive single-page application.
- Uses Recharts for real-time visualization of active generator dispatches, bus voltage curves, and constraint violation status badges.

### 2.2 Application Server Subsystem (Backend API)
- Built on FastAPI (Python 3.11) with asynchronous request handling via Uvicorn.
- Exposes OpenAPI 3.0 documentation natively at `/docs`.
- Coordinates authentication, dispatch orchestration, and independent physics validation.

### 2.3 Computational Subsystems
- **PyTorch ML Core:** Loads trained PINN and Plain NN weights into memory at startup. Performs vectorized batch or single-scenario forward passes in $<0.1\text{ ms}$.
- **Optimization Solver Core:** Encapsulates `pandapower` (using the MIPS / IPOPT non-linear solver) and `CVXPY` (using Clarabel / OSQP convex conic solvers).
- **Physics & Validation Subsystem:** Calculates complex power-balance residuals via pre-computed sparse $Y_{\text{bus}}$ matrices and checks equipment boundaries.

### 2.4 Data Persistence Subsystem
- PostgreSQL (with SQLite support for lightweight testing and local development).
- Managed through SQLAlchemy 2.0 ORM with Alembic schema migrations.
