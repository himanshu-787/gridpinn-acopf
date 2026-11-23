# Data Flow & Execution Sequence

## 1. Real-Time Dispatch Prediction Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Grid Operator
    participant UI as React Dashboard
    participant API as FastAPI Backend
    participant Auth as JWT Auth Guard
    participant ML as PINN Inference Engine
    participant Phys as Physics Validation Engine
    participant DB as PostgreSQL DB

    Operator->>UI: Enter active & reactive loads (or scale slider 1.05x)
    UI->>API: POST /api/v1/predict (Bearer Token + Loads)
    API->>Auth: Validate JWT & check operator role
    Auth-->>API: Authorized (user_id=1)
    API->>ML: Vectorized forward pass [Pd, Qd]
    ML-->>API: Raw predictions (Pg, Qg, Vm, Va, Slack)
    API->>Phys: Check Ybus residuals & equipment limits
    Phys-->>API: Residual metrics (rP=0.11MW, rQ=0.04MVAr, Violations=0)
    API->>DB: Persist RunRecord & RunResult
    DB-->>API: run_id = "run_a83f9"
    API-->>UI: 200 OK (Dispatch, Voltages, Metrics, RunID)
    UI->>Operator: Render generator bars, voltage profiles, green badge
```

## 2. Multi-Solver Benchmark Sequence (`/api/v1/compare`)

```mermaid
sequenceDiagram
    autonumber
    actor Researcher as Research User
    participant API as FastAPI Backend
    participant ML as PINN & Plain NN
    participant Solver as AC-OPF & DC-OPF
    participant Phys as Physics Engine

    Researcher->>API: POST /api/v1/compare (Load scenario)
    par Parallel Computation
        API->>ML: Run PINN & Plain NN (<0.2 ms)
    and
        API->>Solver: Run DC-OPF (30 ms)
    and
        API->>Solver: Run AC-OPF (235 ms)
    end
    API->>Phys: Evaluate all 4 solutions for residuals & limit violations
    API-->>Researcher: Unified Benchmark JSON (Costs, Gaps, Times, Violations)
```
