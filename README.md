# GridPINN

**Physics-Informed Neural Networks for Fast AC Optimal Power Flow (AC-OPF) Prediction and Constraint-Aware Grid Optimization**

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-green.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-teal.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-blue.svg)](https://react.dev)
[![PyTorch](https://img.shields.io/badge/ML-PyTorch-red.svg)](https://pytorch.org)
[![Vercel Deployment](https://img.shields.io/badge/Vercel-Live%20Production-black?logo=vercel)](https://gridpinn-acopf.vercel.app)

GridPINN is a production-grade machine learning platform designed to accelerate power grid dispatch decisions while respecting alternating current (AC) physical laws and equipment safety limits.

**Live Production Dashboard:** [https://gridpinn-acopf.vercel.app](https://gridpinn-acopf.vercel.app)

---

## Key Highlights

- **Sub-Millisecond Inference:** Delivers generator active/reactive setpoints in $<0.1\text{ ms}$, over $4,000\times$ faster than numerical non-linear solvers on the IEEE 14-bus system.
- **Physics-Informed Loss:** Directly penalizes complex power-balance violations through the grid bus admittance matrix ($Y_{\text{bus}}$).
- **Tri-Baseline Benchmarking:** Compares PINN against exact AC-OPF (pandapower / IPOPT), linearized convex DC-OPF (pandapower / CVXPY), and a pure data-driven neural network.
- **Convex Optimality Bounding:** Evaluates the Jabr Second-Order Cone Programming (SOCP) convex relaxation lower bound.
- **Production Architecture:** Modular FastAPI backend, relational PostgreSQL persistence, and interactive React/TypeScript operator dashboard.

---

## Architecture

```text
[ Grid Operator ] 
       |
       v
[ React Dashboard (Vercel) ]
       | (REST API / JSON)
       v
[ FastAPI Backend Engine ]
   ├── Authentication (JWT & Bcrypt)
   ├── ML Service (PyTorch PINN & Plain NN)
   ├── Solver Service (pandapower AC-OPF & CVXPY DC-OPF)
   ├── Physics Engine (Ybus Residual Evaluation)
   └── Persistence Layer (SQLAlchemy ORM + PostgreSQL)
```

---

## Project Structure

```text
gridpinn-acopf/
├── backend/            # FastAPI REST backend & services
├── frontend/           # React + TypeScript + Vite UI dashboard
├── ml/                 # PyTorch models, losses, training & scalers
├── solvers/            # Numerical AC-OPF, DC-OPF, and SOCP wrappers
├── tests/              # Automated unit and integration test suite
├── docs/               # Architecture, SRS, and research documentation
├── .github/            # GitHub Actions workflows & PR templates
├── docker-compose.yml  # Local multi-container development environment
└── pyproject.toml      # Project tooling configuration
```

---

## Quickstart

### 1. Clone Repository & Setup Environment
```bash
git clone https://github.com/himanshu-787/gridpinn-acopf.git
cd gridpinn-acopf
python -m venv venv
venv\Scripts\activate       # On Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Local Development Server
```bash
uvicorn backend.app.main:app --reload --port 8000
```
Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser for interactive OpenAPI Swagger documentation.

---

## Authors & Academic Context
- **Himanshu Yadav** (CS23B1026) — ML, Physics Losses, Solvers & Optimization
- **Hemant Parte** (AD23B1022) — Backend, Frontend, Database & DevOps
- **Institution:** Indian Institute of Information Technology (IIIT) Raichur
- **Academic Milestone:** B.Tech 4th Year CSE Capstone
