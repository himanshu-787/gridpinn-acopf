# GridPINN Version 2 Roadmap (Major Project Extensions)

## 1. Topological Scalability: Graph Neural Networks (GNN-PINN)
- **Current State:** The v1.0 PINN uses a Multi-Layer Perceptron (MLP) architecture tailored specifically to the IEEE 14-bus topology.
- **v2 Objective:** Implement Graph Neural Networks (Graph Convolutional Networks / Message Passing Neural Networks) where buses are nodes and transmission lines are edges:
  $$h_i^{(l+1)} = \sigma\left( W_0 h_i^{(l)} + \sum_{k \in \mathcal{N}(i)} W_1 h_k^{(l)} \cdot e_{ik} \right)$$
- **Impact:** Enables zero-shot generalization across varying transmission line outages and arbitrary grid topologies without retraining from scratch.

## 2. Scale-Up to Large Utility Benchmarks
- Expand evaluation to standard IEEE PES benchmark systems:
  - IEEE 30-bus system.
  - IEEE 57-bus system.
  - IEEE 118-bus transmission network.
  - PGLib-OPF realistic benchmarks (e.g., French and Polish grid test cases).

## 3. Stochastic & Robust OPF Under Renewable Intermittency
- Incorporate wind and solar photovoltaic stochastic generation profiles.
- Formulate chance-constrained OPF (CC-OPF) to guarantee that line thermal overloads occur with probability less than $\epsilon = 0.01$.

## 4. Hardware SCADA & PMU Telemetry Streaming
- Develop real-time WebSocket ingestion of Phasor Measurement Unit (PMU) telemetry ($60\text{ samples/sec}$) for sub-second dynamic grid state tracking.
