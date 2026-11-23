# GridPINN Live Demonstration & Evaluator Walkthrough

## 1. Prerequisites & Startup
1. Ensure Docker Compose or local servers are running:
   ```bash
   # Terminal 1: Backend API
   uvicorn backend.app.main:app --port 8000 --reload

   # Terminal 2: React Dashboard
   cd frontend && npm run dev
   ```
2. Open browser at `http://localhost:5173` (Frontend Dashboard) and `http://localhost:8000/docs` (Swagger API Docs).

---

## 2. Walkthrough Steps

### Step 1: System Telemetry & Model Loading
- **Action:** Point out the green system status indicator `healthy` and model badge `PINN v2.0 (PyTorch)` in the top navigation bar.
- **Talking Point:** *"The backend loads the trained PINN model weights and pre-computes the IEEE 14-bus complex admittance matrix Ybus in-memory during server startup."*

### Step 2: Instant PINN Inference
- **Action:** Adjust the Load Factor slider to `1.05x` (Total Demand: $271.9\text{ MW}$). Click **Run PINN Inference**.
- **Observation:**
  - Inference Latency card shows $<0.1\text{ ms}$ (e.g., $0.057\text{ ms}$).
  - Generation Cost displays $\approx €8,613\text{ / h}$.
  - Feasibility status displays `FEASIBLE` in green with $0.00\text{ MW}$ capacity breach.
- **Talking Point:** *"In less than a millisecond, the PINN provides active generator setpoints and bus voltage magnitudes without running iterative numerical equations."*

### Step 3: Tri-Baseline Solver Comparison
- **Action:** Click **Benchmark All Solvers**.
- **Observation:**
  - Recharts Generator Dispatch bar chart renders 4 bars per generator: Green (PINN), Blue (AC-OPF), Yellow (DC-OPF), Purple (Plain NN).
  - Note that DC-OPF underestimates total generation cost by $\approx 5.4\%$ because it ignores line losses.
  - Note that Plain NN exhibits higher power-balance residuals than PINN.
  - Speedup indicator highlights $\approx 4,100\times$ faster execution relative to pandapower AC-OPF.

### Step 4: Voltage Profile & Constraint Invariants
- **Action:** Scroll to the Bus Voltage Profile line chart.
- **Observation:** All bus voltages remain smoothly bound within the green shaded safe operating band ($0.94\text{ p.u.}$ to $1.06\text{ p.u.}$).
- **Talking Point:** *"The independent physics engine verifies that Kirchhoff's Current Law is satisfied bus-by-bus before setpoints are approved."*

### Step 5: Database Persistence & Run Audit Log
- **Action:** Review the Historical Dispatch Run Log table at the bottom.
- **Observation:** The latest run appears at the top with its unique UUID, timestamp, and active load level.
- **Talking Point:** *"Every dispatch decision is persisted in PostgreSQL with full audit tracking for grid contingency reviews."*
