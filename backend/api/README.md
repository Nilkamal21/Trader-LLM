# API & Communication Layer

This package handles client-server communications, defining REST route structures and managing real-time WebSocket broadcasting.

---

## 📄 File Directory

- **[routes.py](routes.py)**: Exposes the core REST routes of the application to control and query the simulation:
  - `POST /api/start` / `POST /api/pause`: Plays and pauses execution.
  - `POST /api/reset`: Wipes simulation state and re-instantiates default agents.
  - `POST /api/speed?delay=...`: Configures execution speed.
  - `GET /api/status` / `GET /api/history`: Returns current state snapshots.
  - `GET /api/analytics`: Hydrates quantitative metric charts.
- **[websocket.py](websocket.py)**: Implements the `ConnectionManager` to keep track of active browser clients, perform initial connection handshakes, and broadcast live JSON updates of each step.
