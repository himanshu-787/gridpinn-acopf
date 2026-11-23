# Project Overview: GridPINN Platform

## 1. Introduction
The modern electrical transmission grid is experiencing rapid transformation. As intermittent renewable generators (solar photovoltaics, wind turbines) replace centralized thermal generation, the system operating point changes continuously.

Transmission system operators face the **Optimal Power Flow (OPF)** problem every few minutes:
> *Given current active ($P_d$) and reactive ($Q_d$) power demand across all network substations, what is the least-cost active power schedule ($P_g$) and voltage profile ($|V|, \theta$) that satisfies Kirchhoff's laws and equipment safety constraints?*

## 2. Core Architectural Pillars

```text
+----------------------------------------------------------------------------------+
|                              GRIDPINN WEB PLATFORM                               |
+----------------------------------------------------------------------------------+
                                         |
                                         v
+----------------------------------------------------------------------------------+
|                       FRONTEND: React + TypeScript + Vite                        |
|  - Operator Load Input Form (11 IEEE 14-bus loads, scale factors 0.8x - 1.2x)    |
|  - Dispatch Comparison Bar Chart (PINN vs AC-OPF vs DC-OPF vs Plain NN)         |
|  - Bus Voltage Profile & Constraint Violation Badges                             |
|  - Historic Dispatch Run Audit Log & Export                                      |
+----------------------------------------------------------------------------------+
                                         | REST API (JSON)
                                         v
+----------------------------------------------------------------------------------+
|                          BACKEND: FastAPI Modular Monolith                       |
|  - Authentication & Authorization (JWT tokens, bcrypt password hashing)         |
|  - Dispatch Engine (/api/v1/predict, /api/v1/solve/acopf, /api/v1/compare)       |
|  - Independent Physics & Constraint Validation Engine                           |
|  - Run Persistence & Audit Service                                              |
+----------------------------------------------------------------------------------+
          |                              |                             |
          v                              v                             v
+---------------------+      +---------------------+      +------------------------+
|     ML SERVICE      |      |   SOLVER SERVICE    |      |       DATABASE         |
| - PyTorch PINN      |      | - pandapower AC-OPF |      | - PostgreSQL / SQLite  |
| - Plain NN Baseline |      | - CVXPY DC-OPF      |      | - Runs, Results, Logs  |
| - Residual Engine   |      | - Jabr SOCP Bound   |      | - SQLAlchemy ORM       |
+---------------------+      +---------------------+      +------------------------+
```

## 3. The 4 Comparative Optimization & Learning Formulations

### 3.1 AC-OPF (Non-Convex Ground Truth)
- Solved via non-linear interior point optimization in `pandapower`.
- Captures full physical reality: line losses, voltage drops, reactive power balance, and non-convex trigonometric interactions ($\cos(\theta_i - \theta_k)$, $\sin(\theta_i - \theta_k)$).
- **Strength:** Physically exact.
- **Weakness:** Slow ($200\text{--}400\text{ ms}$ on IEEE 14-bus), susceptible to numerical divergence under severe line stress.

### 3.2 DC-OPF (Linearized Convex Baseline)
- Linearizes power flow by assuming nominal voltage ($|V| \approx 1\text{ p.u.}$), negligible line resistance ($R \ll X$), and small angle differences ($\sin\theta \approx \theta$).
- Formulated as a Linear Program (LP) or Quadratic Program (QP).
- **Strength:** Convex, solves in $\approx 30\text{ ms}$, guaranteed unique global minimum.
- **Weakness:** Lossless approximation; underestimates required generation by $\approx 5.4\%$, creating dispatch plans that are not AC-feasible.

### 3.3 Plain Neural Network (Data-Driven Baseline)
- Multi-layer perceptron (MLP) trained purely on mean squared error (MSE) against solver labels:
  $$\mathcal{L}_{\text{data}} = \frac{1}{B}\sum_{b=1}^B \|\hat{y}_b - y_b^*\|_2^2$$
- **Strength:** Ultra-fast inference ($<0.06\text{ ms}$).
- **Weakness:** Oblivious to physical laws; frequently predicts generator outputs outside thermal/voltage boundaries ($2.7\%$ severe violations $>0.5\text{ MW}$).

### 3.4 Physics-Informed Neural Network (PINN)
- Augments the data loss with domain-specific physical residual penalties:
  $$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{data}} + \lambda_{\text{lim}} \mathcal{L}_{\text{limits}} + \lambda_{\text{pb}} \left(\mathcal{L}_{r_P} + \mathcal{L}_{r_Q}\right)$$
- Evaluates power-balance residuals directly against the complex bus admittance matrix $Y_{\text{bus}}$:
  $$S_i = V_i \left(\sum_k Y_{ik}^* V_k^*\right) = P_i + j Q_i$$
- **Strength:** Combines sub-millisecond inference with $35\%$ lower physical residual and strict equipment safety adherence.

## 4. Key Metrics and Academic Contributions
1. **Speedup:** $>4,000\times$ faster single-query execution than numerical AC-OPF.
2. **Economic Feasibility:** Generation cost optimality gap within $0.25\%$ of ground truth.
3. **Convex Bounding:** Jabr Second-Order Cone Programming (SOCP) bound proves AC solver output is within $0.13\%$ of global optimality on IEEE 14-bus.
