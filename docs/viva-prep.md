# GridPINN Viva Voce & Technical Defense Preparation Guide

## Core Concept Defense

### Q1: What makes AC-OPF mathematically non-convex?
**Answer:** The objective function is convex (quadratic generation cost $c_2 P_g^2 + c_1 P_g + c_0$). Non-convexity arises exclusively from the AC power-balance equality constraints:
$$P_{g,i} - P_{d,i} = \sum_{k} |V_i||V_k| (G_{ik}\cos\theta_{ik} + B_{ik}\sin\theta_{ik})$$
These equations involve products of voltage magnitudes ($|V_i||V_k|$) and non-linear trigonometric functions ($\cos\theta_{ik}, \sin\theta_{ik}$). Because equalities of non-linear functions define non-convex surfaces, the feasible region has multiple local optima.

### Q2: Why is DC-OPF convex, and why can't we just use it in production?
**Answer:** DC-OPF linearizes AC power flow by assuming nominal voltages ($|V| \approx 1\text{ p.u.}$), negligible line resistance ($R \ll X$), and small voltage angle differences ($\sin\theta \approx \theta, \cos\theta \approx 1$). This turns the non-linear equality constraints into linear equations ($P_g - P_d = B\theta$), making it a convex QP/LP.
However, DC-OPF ignores transmission line losses and reactive power ($Q$). On IEEE 14-bus, it underestimates generation by $5.4\%$ ($\approx 13.5\text{ MW}$ loss unaccounted for), making the dispatch physically infeasible on a real AC grid.

### Q3: What is the Jabr SOCP relaxation, and why is it important for this project?
**Answer:** To prove that our numerical AC-OPF reference solution is globally optimal, we use the Jabr Second-Order Cone Programming relaxation. By lifting variables to $W_{ik} = V_i V_k^*$, the non-linear power-flow equations become linear in $W$. The non-convex rank-1 constraint $\text{rank}(W) = 1$ is relaxed to a convex rotated cone:
$$|W_{ik}|^2 \le W_{ii} W_{kk}$$
Because it relaxes constraints, its optimal objective $f_{\text{SOCP}}$ is a guaranteed mathematical lower bound:
$$f_{\text{SOCP}} \le f^* \le f_{\text{AC}}$$
Our tests showed a gap of only $0.08\%$ ($8,075.1\text{ EUR/h}$ vs $8,081.5\text{ EUR/h}$), proving that the pandapower AC-OPF solution is within $0.13\%$ of global optimality on IEEE 14-bus.

### Q4: How does a PINN differ from a standard Neural Network?
**Answer:** A standard neural network only minimizes empirical Mean Squared Error on past solver labels ($\mathcal{L}_{\text{data}}$). It has no awareness of physical laws and can predict outputs that violate Kirchhoff's laws or line limits.
A PINN penalizes physical equation residuals directly in the loss function:
$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{data}} + \lambda_{\text{pb}} \left(\mathcal{L}_{r_P} + \mathcal{L}_{r_Q}\right) + \lambda_{\text{lim}} \mathcal{L}_{\text{limits}}$$
Our physics loss computes bus power injections using the complex bus admittance matrix $Y_{\text{bus}}$:
$$S_i = V_i (Y_{\text{bus}} V)^*_i = P_i + j Q_i$$
This forces the neural network weights to learn physically consistent representations.

### Q5: What is the Pareto trade-off between accuracy and feasibility?
**Answer:** Increasing the physics residual weight $\lambda_{\text{pb}}$ from $0$ to $0.1$ reduces the mean active power residual by $35\%$ ($0.176\text{ MW} \to 0.115\text{ MW}$) with minimal sacrifice in generation MAE ($0.156 \to 0.176\text{ MW}$). Beyond $\lambda_{\text{pb}} = 0.1$, the loss becomes ill-conditioned, residual improvements saturate, and prediction error grows sharply.

### Q6: What did you find regarding Augmented Lagrangian (AL)?
**Answer:** We tested an Augmented Lagrangian formulation with per-sample dual multipliers ($\mu \leftarrow \mu + \rho r$). We discovered that per-sample multipliers overfit on small datasets ($N=200$, train residual $0.11\text{ MW}$ vs test $0.23\text{ MW}$) and slow down optimization on large datasets ($N=2400$). The quadratic penalty method with $\lambda_{\text{pb}} = 0.1$ outperformed AL on both axes, which is an important empirical finding documented in our report.
