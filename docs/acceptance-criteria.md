# GridPINN Acceptance Criteria (Given-When-Then)

## AC-01: Real-Time PINN Dispatch Prediction (for US-01)
- **Scenario:** Valid load input submitted via API or Web UI
  - **Given:** A valid 11-load vector $(P_d, Q_d)$ on the IEEE 14-bus system within operational bounds ($0.8\times$ to $1.2\times$).
  - **When:** The user clicks "Run Prediction" or sends `POST /api/v1/predict`.
  - **Then:** The system returns predicted generator active power ($P_g$), reactive power ($Q_g$), slack generator output, and bus voltages within $50\text{ ms}$ total API turnaround.

## AC-02: Safety & Physical Constraint Alerting (for US-02)
- **Scenario:** Predicted dispatch causes generator limit violation
  - **Given:** A predicted generator active power output exceeding maximum capacity ($P_{g,i} > P_{g,i}^{\max}$).
  - **When:** The validation engine processes the dispatch.
  - **Then:** The dashboard highlights the offending generator in red with the exact violation amount in MW, displays a warning badge `CONSTRAINT_VIOLATION`, and logs the event.

## AC-03: Multi-Model Benchmark Comparison (for US-03)
- **Scenario:** Operator requests complete solver comparison
  - **Given:** A specific load scenario.
  - **When:** The user selects "Benchmark All Models" (`POST /api/v1/compare`).
  - **Then:** The system presents a structured table and grouped bar charts comparing:
    1. PINN
    2. Plain NN (data-driven baseline)
    3. DC-OPF (convex baseline)
    4. AC-OPF (ground truth reference)
    reporting: Fuel Cost (EUR/h), Optimality Gap (%), Generator MAE (MW), Max Residual (MW), and Execution Time (ms).

## AC-04: Power-Balance Residual Invariant (for US-04)
- **Scenario:** Verification of Kirchhoff's Current Law
  - **Given:** Model output voltages $V = |V|e^{j\theta}$ and generator outputs.
  - **When:** The active and reactive power residuals are computed via $Y_{\text{bus}}$:
    $$r_{P,i} = P_{g,i} - P_{d,i} - \text{Re}(V_i (Y_{\text{bus}} V)^*_i)$$
  - **Then:** Ground-truth solutions have $|r_P| < 0.001\text{ MW}$, PINN predictions have mean $|r_P| < 0.15\text{ MW}$, and per-bus residuals are exposed via the API and UI.

## AC-05: SOCP Optimality Lower Bounding (for US-05)
- **Scenario:** Mathematical lower bound computation
  - **Given:** An operating load scenario.
  - **When:** The Jabr Second-Order Cone Program is solved using CVXPY.
  - **Then:** The returned cost satisfies $f_{\text{SOCP}} \le f_{\text{AC}}$ and the optimality gap $(f_{\text{AC}} - f_{\text{SOCP}})/f_{\text{AC}}$ is documented (typically $\le 0.13\%$ on IEEE 14-bus).

## AC-06: Historical Run Persistence & Retrieval (for US-06)
- **Scenario:** Operator reviews historical dispatches
  - **Given:** At least one dispatch has been executed.
  - **When:** The user navigates to the History tab or queries `GET /api/v1/runs`.
  - **Then:** The system returns paginated historical runs ordered by timestamp descending, with full details viewable upon selecting a specific run ID.

## AC-07: Dockerized Reproducibility (for US-07)
- **Scenario:** Developer starts platform via Docker Compose
  - **Given:** Docker and Docker Compose installed.
  - **When:** `docker compose up --build` is executed.
  - **Then:** The backend exposes healthy endpoints at port `8000`, the frontend serves UI at port `3000`/`5173`, PostgreSQL is healthy at `5432`, and all automated healthchecks pass.
