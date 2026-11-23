# Deployment Architecture

## 1. Production Topology

```mermaid
graph TD
    subgraph Public Internet
        Client[Operator Browser]
    end

    subgraph Vercel Cloud
        CDN[Vercel Edge Network / CDN]
        SPA[React + Vite Frontend SPA]
        CDN --> SPA
    end

    subgraph Backend Cloud [Render / Railway / Cloud VM]
        LB[HTTPS Reverse Proxy / Load Balancer]
        subgraph Docker Container
            FastAPI[FastAPI Application Server]
            TorchRuntime[PyTorch In-Memory Runtime]
            SolverRuntime[pandapower / IPOPT Runtime]
            FastAPI --- TorchRuntime
            FastAPI --- SolverRuntime
        end
        LB --> FastAPI
    end

    subgraph Managed Database Cloud
        Postgres[(Managed PostgreSQL 16)]
    end

    Client -->|HTTPS / WSS| CDN
    SPA -->|REST API HTTPS| LB
    FastAPI -->|TLS Port 5432| Postgres
```

## 2. Infrastructure Specifications
- **Frontend Hosting (Vercel):**
  - Edge network routing.
  - Automatic preview deployments on pull requests.
  - Single environment variable: `VITE_API_BASE_URL`.
- **Backend Service (Render / Railway / Docker):**
  - Containerized Python 3.11 environment with CPU numerical acceleration.
  - Multi-worker Uvicorn process manager.
  - Port binding: `8000`.
- **Database (PostgreSQL 16):**
  - Connection pooling with SQLAlchemy QueuePool.
  - Automated nightly logical backups.
