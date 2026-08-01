# Simulation Engine

This package manages the loop execution, thread mapping, and active memory state of the multi-agent sandbox.

---

## 📄 File Directory

- **[state.py](state.py)**: Defines `SimulationState`, which acts as the database of the current run, storing agent mappings, total price histories, transaction execution counts, and compiled step summaries.
- **[simulation_loop.py](simulation_loop.py)**: Defines `SimulationLoop`, which executes single steps by shuffling active agents, generating macro news, spawning parallel threads to retrieve agent orders, and sequentially matching submissions in the order book.
- **[manager.py](manager.py)**: Defines `SimulationManager`, which exposes control switches (start, stop, reset, load) to run step executors in a separate thread executor pool so FastAPI stays responsive.
