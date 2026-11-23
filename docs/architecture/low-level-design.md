# Low-Level Design (LLD)

## 1. Class & Module Architecture

```mermaid
classDiagram
    class DispatchService {
        +predict_pinn(load_dict: dict) RunResult
        +predict_nn(load_dict: dict) RunResult
        +solve_ac_opf(load_dict: dict) SolverResult
        +solve_dc_opf(load_dict: dict) SolverResult
        +compare_all(load_dict: dict) ComparisonResult
    }

    class PINNModel {
        -net: nn.Sequential
        -x_mu: Tensor
        -x_sd: Tensor
        -y_mu: Tensor
        -y_sd: Tensor
        +forward(x: Tensor) Tensor
        +denormalize(out: Tensor) Tensor
    }

    class PhysicsEngine {
        -Ybus: ComplexTensor
        -baseMVA: float
        -Mg: Tensor
        -Me: Tensor
        -Ml: Tensor
        +compute_residual(Yfull: Tensor, Xin: Tensor) Tuple[Tensor, Tensor]
        +check_limits(pg: Tensor, vm: Tensor) dict
    }

    class ACOPFRunner {
        -net: pandapowerNet
        +run_ac(pd: array, qd: array) dict
    }

    class DCOPFRunner {
        -net: pandapowerNet
        +run_dc(pd: array) dict
    }

    DispatchService --> PINNModel : queries
    DispatchService --> PhysicsEngine : validates
    DispatchService --> ACOPFRunner : benchmarks
    DispatchService --> DCOPFRunner : benchmarks
```

## 2. In-Memory ML Service Initialization
To guarantee sub-millisecond inference, models and grid structures are loaded into process memory during FastAPI startup lifespan:

```python
# Lifespan initialization pattern
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Load IEEE 14-bus base network and precompute Ybus
    app.state.grid = load_ieee14_network()
    # 2. Load PyTorch model weights and normalizers
    app.state.pinn_model = load_pinn_model("ml/artifacts/pinn_v2.pt")
    app.state.plain_nn_model = load_plain_nn("ml/artifacts/plain_nn.pt")
    app.state.physics_engine = PhysicsEngine(app.state.grid)
    yield
    # Cleanup resources on shutdown
```

## 3. Data Transfer Objects (Pydantic Schemas)
- `LoadInputSchema`: Validates active/reactive load vectors or single scaling factor.
- `DispatchResultSchema`: Encapsulates active generator power, slack power, bus voltages, fuel cost, and residual metrics.
- `ComparisonResponseSchema`: Aggregates PINN, Plain NN, DC-OPF, and AC-OPF outputs with speedup and optimality gap calculations.
