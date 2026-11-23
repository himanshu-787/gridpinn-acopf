# GridPINN User Stories & Personas

## Personas

### 1. Ramesh (Transmission Grid Operations Engineer)
- **Role:** Real-time system operator at Regional Load Despatch Centre (RLDC).
- **Goal:** Respond to sudden load variations (e.g., cloud cover dropping solar generation) with immediate, physically safe generator setpoints without waiting 30 seconds for non-linear solver convergence.
- **Pain Point:** Traditional solvers are too slow for real-time dispatch, but unverified neural models can recommend unsafe generation schedules that trip lines.

### 2. Dr. Priya (Power Systems & Optimization Researcher)
- **Role:** University professor and grid modeling scientist.
- **Goal:** Analyze the mathematical trade-offs between convex relaxations (DC-OPF, Jabr SOCP) and deep learning surrogates (PINN vs Data-only NN).
- **Pain Point:** Lack of transparent platforms that benchmark computation time, physical power-balance residuals, and economic cost gaps simultaneously on standard test networks.

### 3. Hemant (DevOps & Full-Stack Platform Engineer)
- **Role:** Engineering co-lead maintaining the GridPINN production service.
- **Goal:** Ensure high API availability, low latency, clean Docker containerization, and automated CI/CD builds without manual deployment steps.

---

## User Stories

| Story ID | Persona | User Story | Priority |
|---|---|---|---|
| **US-01** | Ramesh | *As a* grid operator, *I want to* submit dynamic active and reactive load levels through a dashboard or API, *so that* I obtain optimal generator schedules in under 100 milliseconds. | P0 |
| **US-02** | Ramesh | *As a* grid operator, *I want to* see immediate visual alerts and metrics for any generator capacity or bus voltage violations, *so that* I never dispatch unsafe setpoints to physical plants. | P0 |
| **US-03** | Dr. Priya | *As a* researcher, *I want to* compare PINN predictions against exact AC-OPF, convex DC-OPF, and plain NN baselines side-by-side, *so that* I can evaluate the trade-off between speed, accuracy, and physical feasibility. | P0 |
| **US-04** | Dr. Priya | *As a* researcher, *I want to* inspect the active and reactive power balance residuals ($r_P, r_Q$) bus-by-bus, *so that* I can verify whether the neural network genuinely respects Kirchhoff's laws. | P0 |
| **US-05** | Dr. Priya | *As an* optimization researcher, *I want to* view the Jabr SOCP lower bound, *so that* I have a mathematical certificate bounding the distance to global optimality. | P1 |
| **US-06** | Ramesh | *As an* operator, *I want to* view historical dispatch logs and export results to CSV/JSON, *so that* I can generate shift reports and review past operational decisions. | P1 |
| **US-07** | Hemant | *As a* platform engineer, *I want* a containerized Docker Compose environment and GitHub Actions CI workflow, *so that* the system deploys reproducibly without manual configuration drift. | P1 |
