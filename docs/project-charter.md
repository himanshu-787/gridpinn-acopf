# Project Charter: GridPINN

## 1. Project Title & Identifiers
- **Official Name:** GridPINN
- **Full Formal Title:** Physics-Informed Neural Networks for Fast AC Optimal Power Flow Prediction and Constraint-Aware Grid Optimization
- **Repository:** `https://github.com/himanshu-787/gridpinn-acopf`
- **Institution:** Indian Institute of Information Technology (IIIT) Raichur
- **Academic Milestone:** B.Tech 4th Year CSE Mini-Project & Capstone

## 2. Executive Leadership & Stakeholders
- **Executive Sponsor / Project Lead:** Himanshu Yadav (CS23B1026) — ML, Physics-Informed Loss Formulations, Power Systems, Solvers & Optimization
- **Co-Lead / Systems Engineer:** Hemant Parte (AD23B1022) — Backend Architecture, Frontend Engineering, Database Design & DevOps
- **Academic Evaluator / Course Instructor:** Faculty Advisor (Non-Convex Optimization / Power Systems)
- **Target End-User:** Regional Load Despatch Centre (RLDC) & System Operations Grid Engineers

## 3. Mission Statement
To build an enterprise-ready, mathematically rigorous software platform that delivers sub-millisecond, physics-respecting AC Optimal Power Flow generator setpoints and voltage state estimates, resolving the computational latency of non-linear numerical solvers during high renewable penetration.

## 4. Business & Academic Objectives
1. **Accelerate Dispatch Decisions:** Reduce OPF decision latency from $200\text{--}500\text{ ms}$ (numerical interior-point solver) to $<1\text{ ms}$ (neural inference) on the IEEE 14-bus test system.
2. **Enforce Physical Trustworthiness:** Embed Kirchhoff's current/voltage laws and equipment operational boundaries directly into the neural training objective via bus admittance matrix ($Y_{\text{bus}}$) residuals.
3. **Establish Rigorous Optimization Baselines:** Quantify the trade-offs between exact non-convex AC-OPF, convex linearized DC-OPF, and convex Jabr Second-Order Cone Programming (SOCP) lower bounds.
4. **Deliver a Production-Ready Product:** Implement a full-stack platform featuring a modular FastAPI backend, PostgreSQL persistence, interactive React dashboard, containerized Docker infrastructure, and CI/CD pipelines.

## 5. Scope Definition
### In-Scope (Phase 1–25 Delivery):
- IEEE 14-bus standard test system with 11 dynamic load points.
- Generation of 3,000 converged AC-OPF operational scenarios ($0.8\times$ to $1.2\times$ base load).
- Implementation and benchmarking of:
  - Exact AC-OPF solver (pandapower / IPOPT).
  - Linearized DC-OPF baseline (pandapower / CVXPY).
  - Plain deep neural network baseline (MSE loss only).
  - Physics-Informed Neural Network (PINN with active/reactive power residuals and limit penalties).
  - Jabr SOCP convex relaxation for theoretical lower bound and global optimality certification.
- FastAPI REST backend with JWT authentication, calculation endpoints, and execution logging.
- React/TypeScript dashboard with interactive topology views, dispatch comparison charts, and residual metrics.
- Complete automated test suite (`pytest`), Docker containerization, and deployment configurations.
- IEEE-style academic research paper draft.

### Out-of-Scope (Deferred to Major Project / v2 Roadmap):
- Dynamic transmission topology switching and N-1 contingency redispatch.
- Scale-up to massive networks (IEEE 118-bus, 2848-bus).
- Graph Neural Networks (GNN) for arbitrary, unlearned grid topologies.
- Real-time hardware SCADA/PMU field telemetry integration.

## 6. Success Criteria
- **Latency:** Model inference $<2\text{ ms}$ on CPU; end-to-end API roundtrip $<100\text{ ms}$.
- **Accuracy:** Generator active power Mean Absolute Error (MAE) $<0.25\text{ MW}$.
- **Physics Fidelity:** Mean active power balance residual $r_P < 0.15\text{ MW}$ across all buses.
- **Economic Optimality:** Mean absolute generation cost gap $<0.30\%$ relative to AC-OPF ground truth.
- **Code Quality:** Passing automated CI test suite, zero committed secrets, 60+ meaningful Git commits.
