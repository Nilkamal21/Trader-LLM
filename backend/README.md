# Backend Package

This directory contains the Python backend services for the multi-agent stock market simulation. It runs the asynchronous FastAPI server, coordinates the background matching engine thread pool, handles LLM completions, and serves data payloads over WebSockets.

---

## 📂 Directory Structure

- **[agents/](agents/)**: Contains base class definitions and active trading agent implementations (both LLM-based and rule-based).
- **[analysis/](analysis/)**: Quantitative post-run analytics calculator (calculating herding indexes, drawdowns, news return volatilities).
- **[api/](api/)**: Defines REST routers, endpoints, WebSocket connection handlers, and keeps active server-wide references.
- **[engine/](engine/)**: Core limit order book matching engine structure (managing order prioritization and trade matching).
- **[news/](news/)**: Custom synthetic news generator utilizing LLM text generation based on asset prices.
- **[simulation/](simulation/)**: Core step loop orchestrator (`SimulationLoop`) and active runtime state manager (`SimulationState`).
- **[main.py](main.py)**: The FastAPI server entrypoint configuring routing, CORS middleware, and starting the Uvicorn web service.
