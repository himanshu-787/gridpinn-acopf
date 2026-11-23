# Codebase Audit: Current State, Assets, and Technical Debt

## 1. Executive Summary
An in-depth technical audit of the `gridpinn-acopf` workspace was conducted on November 23, 2026. The workspace contains rich, validated algorithmic research experiments in `src/`, a converged 3,000-scenario dataset in `data/`, and logged empirical benchmarks in `results/`. 

However, there is currently **no software platform layer**: the repository lacks a structured package layout, backend API, database schema, frontend dashboard, automated unit test suite, containerization, or CI/CD pipelines.

---

## 2. Inventory of Existing Assets

### 2.1 Datasets (`data/`)
- `data/opf_data.csv` ($3.41\text{ MB}$): Contains $3,000$ verified AC-OPF scenarios on the IEEE 14-bus network.
  - Inputs: $11 \times P_d$ (active loads), $11 \times Q_d$ (reactive loads) $= 22$ input features.
  - Outputs: $4 \times P_g, 4 \times Q_g$ (synchronous generators), $1 \times P_{\text{ext}}, 1 \times Q_{\text{ext}}$ (slack bus generator), $14 \times |V|$ (bus voltage magnitudes), $14 \times \theta$ (bus voltage angles), plus total economic generation cost (`cost`).
  - **Verdict:** Clean, converged, and reproducible. Retain and formalize into `ml/data/`.

### 2.2 Algorithmic Research Scripts (`src/`)
| Script | Status | Purpose & Quality | Action Required |
|---|---|---|---|
| `generate_data.py` | Functional | Generates 3,000 random load scenarios ($0.8\times$ to $1.2\times$) via pandapower OPF. | Modularize into `ml/dataset/generate.py`. |
| `train_nn.py` | Functional | Trains baseline MLP for 300 epochs. MAE $\approx 0.187\text{ MW}$. | Refactor into `ml/models/baseline_nn.py`. |
| `train_pinn.py` | Functional | Evaluates generator limit penalty $\lambda \in [0, 1000]$ and clipping. | Refactor into `ml/losses/limit_loss.py`. |
| `train_pinn_v2.py` | Functional | Core PINN implementation with $Y_{\text{bus}}$ complex power balance residual. | Refactor into clean module `ml/models/pinn.py`. |
| `train_scarce.py` | Functional | Data scarcity benchmark ($N \in \{50, 200, 2400\}$) across 3 seeds. | Integrate into `ml/experiments/`. |
| `train_pareto.py` | Functional | Generates accuracy vs residual Pareto trade-off curve (`results/pareto.png`). | Retain in experiments pipeline. |
| `train_gap.py` | Functional | Evaluates economic cost optimality gap using polynomial cost curves. | Refactor into `ml/evaluation/cost_gap.py`. |
| `train_dc.py` | Functional | Evaluates DC-OPF baseline: $5.38\%$ cost gap, $9.63\text{ MW}$ MAE. | Refactor into `solvers/dcopf/`. |
| `nonconvex_demo.py` | Functional | Multi-start convergence analysis (flat, pf, warm starts). | Refactor into `solvers/validation/`. |
| `feas_check.py` & `feas_check2.py` | Functional | Bisection feasibility diagnostics: reveals Q-limits bind at $1.96\times$. | Refactor into `solvers/validation/`. |
| `socp_relax.py` | Functional | Jabr SOCP convex relaxation in CVXPY: lower bound gap $0.05\text{--}0.13\%$. | Modularize into `solvers/socp/`. |
| `train_auglag.py` | Functional | Augmented Lagrangian experiment with per-sample multipliers. | Document negative result in research paper. |
| `timing.py` | Functional | Benchmarks wall-clock runtime: AC-OPF ($235\text{ ms}$) vs NN ($0.057\text{ ms}$). | Integrate into `tests/test_benchmarks.py`. |
| `run_all.py` | Functional | Test runner executing all 13 scripts and logging to `results/all_results.txt`. | Adapt into master CLI / pytest suite. |

### 2.3 Experimental Logs & Checkpoints (`results/`)
- `results/all_results.txt`: Comprehensive log confirming all scripts pass with clean outputs.
- `results/pareto.png`: Pareto frontier plot showing $\lambda_{\text{pb}} \approx 0.1$ sweet spot.
- `results/auglag.png`: Augmented Lagrangian empirical curve.
- `results/plain_nn.pt`: Serialized PyTorch baseline model weights.

---

## 3. Deficiencies, Gaps & Technical Debt

1. **No Software Layer (Missing Backend):**
   - No REST API or microservice architecture exists.
   - External clients cannot query predictions or execute solver benchmarks over HTTP.
2. **No Frontend / Visualization Dashboard:**
   - No user interface for grid operators to inspect bus voltages, generator dispatches, or topology state.
3. **No Database Schema or Persistence:**
   - Dispatch runs, operator inputs, user credentials, and benchmark logs are not persisted in a structured database (PostgreSQL / SQLite).
4. **Scattered Monolithic Python Scripts:**
   - Research scripts in `src/` duplicate data-loading and normalization routines rather than importing from a common core library.
5. **Lack of Automated Testing Suite:**
   - No `pytest` configurations or unit tests testing mathematical residual invariants, API status codes, or database queries.
6. **No Containerization or CI/CD:**
   - No `Dockerfile`, `docker-compose.yml`, or `.github/workflows/` automated test actions.

---

## 4. Remediation Plan
1. **Preserve & Modularize:** Keep all algorithmic scripts functional in `src/` while refactoring their clean, reusable core logic into `ml/` and `solvers/`.
2. **Implement Platform Core:** Construct `backend/` with FastAPI, SQLAlchemy, and Pydantic schemas.
3. **Build Modern UI:** Construct `frontend/` using React, TypeScript, Vite, Tailwind CSS, and Recharts.
4. **Establish Automated QA:** Build comprehensive unit and integration tests under `tests/`.
5. **Containerize & Deploy:** Provide production-ready Docker configurations and prepare for live deployment.
