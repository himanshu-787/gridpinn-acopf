# GridPINN Functional Requirements (FR)

## Overview
This document specifies all functional requirements for the GridPINN physics-informed AC Optimal Power Flow (AC-OPF) platform on the IEEE 14-bus system.

---

### FR-01: Network Topology & Case Loading
- **Description:** The system must load and validate standard IEEE power flow network cases, starting with the IEEE 14-bus benchmark (`pandapower.networks.case14`).
- **Inputs:** Grid case identifier (e.g., `case14`).
- **Outputs:** Verified network graph, bus count ($14$), generator count ($5$), load count ($11$), branch count ($20$), and the computed complex bus admittance matrix ($Y_{\text{bus}}$).
- **Validation Rule:** The admittance matrix must satisfy $Y_{\text{bus}} = G + jB$ with symmetry $Y_{ik} = Y_{ki}$ for non-transformer lines.

### FR-02: Dynamic Load Scenario Input
- **Description:** The system must allow users to input or generate operating load conditions.
- **Inputs:** Active load vector $P_d \in \mathbb{R}^{11}$ (in MW) and reactive load vector $Q_d \in \mathbb{R}^{11}$ (in MVAr), or a scalar scaling multiplier $s \in [0.8, 1.2]$.
- **Outputs:** Synchronized full-system demand representation.
- **Validation Rule:** Individual bus active demand must be positive ($P_d \ge 0$). Load scaling factors outside $[0.5, 2.0]$ must trigger warnings for potential grid voltage instability.

### FR-03: PINN Fast Inference
- **Description:** The system must execute neural inference using a Physics-Informed Neural Network to predict optimal operating points within milliseconds.
- **Inputs:** Normalized active and reactive load vectors $[P_d, Q_d] \in \mathbb{R}^{22}$.
- **Outputs:**
  - Active generator power $P_g \in \mathbb{R}^4$ (MW).
  - Reactive generator power $Q_g \in \mathbb{R}^4$ (MVAr).
  - External slack generator active and reactive power $P_{\text{ext}}, Q_{\text{ext}}$ (MW, MVAr).
  - Bus voltage magnitudes $|V| \in \mathbb{R}^{14}$ (p.u.).
  - Bus voltage angles $\theta \in \mathbb{R}^{14}$ (degrees).
- **Performance Rule:** Single-sample inference latency on CPU must be $< 2.0\text{ ms}$.

### FR-04: Baseline Numerical AC-OPF Solver
- **Description:** The system must invoke a numerical non-linear AC-OPF solver (via pandapower / IPOPT) to obtain the exact reference solution for comparison.
- **Inputs:** Current network case and load conditions.
- **Outputs:** Reference dispatch $(P_g^*, Q_g^*, P_{\text{ext}}^*, Q_{\text{ext}}^*, |V|^*, \theta^*)$, total generation fuel cost, solver iteration count, and solve duration.
- **Fallback Rule:** If the numerical solver diverges (e.g., during extreme line stress), the system must flag non-convergence with code `SOLVER_DIVERGED` and prevent corrupt data persistence.

### FR-05: Baseline Linearized DC-OPF Solver
- **Description:** The system must compute the convex DC-OPF approximation for the given load.
- **Inputs:** Active load vector $P_d$.
- **Outputs:** DC active generator dispatch $P_{g,\text{DC}}$, bus voltage angles $\theta_{\text{DC}}$, generation cost, and solve time.
- **Assumption:** DC-OPF assumes nominal voltages ($|V| = 1.0\text{ p.u.}$), lossless lines, and zero reactive power.

### FR-06: Baseline Pure Data-Driven Neural Network
- **Description:** The system must maintain an identical MLP architecture trained exclusively with MSE loss (no physics or limit penalties) as a baseline to isolate the effect of physics-informed terms.
- **Inputs:** Normalized load vector $[P_d, Q_d]$.
- **Outputs:** Predicted dispatch and states without physics correction.

### FR-07: Independent Constraint Validation Engine
- **Description:** All predictions (PINN, Plain NN, DC-OPF) must be evaluated by an independent validation module that computes:
  1. Active power balance residual:
     $$r_{P,i} = P_{g,i} - P_{d,i} - \sum_{k=1}^{14} |V_i||V_k|(G_{ik}\cos\theta_{ik} + B_{ik}\sin\theta_{ik})$$
  2. Reactive power balance residual $r_{Q,i}$.
  3. Generator limit violations: $\max(0, P_g - P_g^{\max}) + \max(0, P_g^{\min} - P_g)$.
  4. Bus voltage band violations: $\max(0, |V_i| - V^{\max}) + \max(0, V^{\min} - |V_i|)$.
  5. Thermal line loading violations.

### FR-08: Economic Evaluation & Optimality Gap
- **Description:** The system must compute generation costs using IEEE 14-bus polynomial cost curves:
  $$C(P_g) = \sum_{g} (c_{2,g} P_g^2 + c_{1,g} P_g + c_{0,g})$$
  and report the signed and absolute optimality gap against ground truth:
  $$\text{Gap} = \frac{C_{\text{pred}} - C_{\text{true}}}{C_{\text{true}}} \times 100\%$$

### FR-09: Dispatch Run Persistence & Audit
- **Description:** Every executed dispatch analysis must be saved to a relational database with run ID, timestamp, user ID, input loads, predictions, solver comparisons, constraint violation statistics, and execution latencies.

### FR-10: Operator Web Dashboard
- **Description:** The web dashboard must visualize:
  - Generation allocation bar chart comparing PINN, Plain NN, DC-OPF, and AC-OPF.
  - Bus voltage profile across all 14 buses with safe band indicators ($[0.94, 1.06]\text{ p.u.}$).
  - Real-time constraint violation badges (Feasible: Green, Minor Warning: Yellow, Critical Violation: Red).
  - Comparative execution time cards demonstrating neural speedup.
  - Historical query logs with filterable search and CSV/JSON export.
