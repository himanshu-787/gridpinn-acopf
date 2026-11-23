# GridPINN Non-Functional Requirements (NFR)

## Overview
This document specifies non-functional requirements covering performance, reliability, security, maintainability, and portability.

---

### NFR-01: Latency & Computational Throughput
- **Single Inference Time:** Neural forward pass (PINN / Plain NN) on standard x86 CPU must execute in $< 2.0\text{ ms}$ (empirical target: $< 0.1\text{ ms}$).
- **API Turnaround Time:** Complete REST API turnaround for `POST /api/v1/predict` (including payload validation, tensor transformation, inference, and serialization) must execute in $< 50\text{ ms}$.
- **Comparative Solver Execution:** Multi-solver comparison requests (`POST /api/v1/compare`) must complete in $< 1,000\text{ ms}$.

### NFR-02: Prediction Accuracy & Economic Optimality
- **Generator Dispatch MAE:** The Mean Absolute Error for active generation on unseen test scenarios must satisfy:
  $$\text{MAE}(P_g) < 0.25\text{ MW}$$
- **Voltage Profile MAE:** The Mean Absolute Error for bus voltage magnitude must satisfy:
  $$\text{MAE}(|V|) < 0.001\text{ p.u.}$$
- **Cost Optimality Gap:** The absolute cost gap relative to exact AC-OPF must satisfy:
  $$|\text{Cost Gap}| < 0.35\%$$

### NFR-03: Physical Feasibility & Constraint Adherence
- **Active Power Balance Residual:** Mean active residual across all grid buses must satisfy:
  $$\text{Mean } |r_P| < 0.15\text{ MW}$$
- **Severe Generator Violations:** Predictions exceeding physical generator capacity by $> 0.5\text{ MW}$ must occur in $< 0.5\%$ of test scenarios.
- **Fail-Safe Mechanism:** Infeasible neural predictions must explicitly report violation magnitudes and provide an optional AC-OPF numerical fallback.

### NFR-04: Portability & Containerization
- **Containerized Environment:** The entire platform (FastAPI backend, PostgreSQL database, React frontend) must spin up with a single command:
  ```bash
  docker compose up -d
  ```
- **Platform Agnostic:** The software must run identically on Linux, Windows 11 (WSL2 / PowerShell), and macOS.

### NFR-05: Security & Access Control
- **Authentication:** All protected endpoints require a valid Bearer JSON Web Token (JWT) signed with HMAC-SHA256 (`HS256`).
- **Credential Storage:** User passwords must be salted and hashed using `bcrypt` (work factor $\ge 12$).
- **Zero Secret Leakage:** No database connection strings, secret keys, or API tokens shall be committed to Git. All secrets must be injected via `.env` or CI environment variables.

### NFR-06: Code Quality, Test Coverage & CI/CD
- **Automated Test Coverage:** Core mathematical residual calculations, solver wrappers, and API route handlers must maintain $\ge 85\%$ line coverage under `pytest`.
- **CI Pipeline:** Every pull request into `develop` or `main` must automatically trigger GitHub Actions running:
  1. Python code linting (`ruff`, `black`).
  2. Automated unit and integration tests (`pytest`).
  3. Frontend TypeScript compilation and production build (`npm run build`).
