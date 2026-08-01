# Stock LLM Simulation v2.0 📈🤖

An agentic, multi-agent financial market sandbox. This application simulates a live stock market where a group of 8-10 Large Language Model (LLM)-driven and rule-based trading agents trade a synthetic stock (`SIM`) using a custom limit order book matching engine. The agents possess persistent trading memory and distinct psychological personalities, reacting dynamically to real-time, LLM-generated macro news events.

The interface is styled as a professional, high-contrast Stock Trading Terminal (Bloomberg/TradingView dark style) that keeps the simulation simple, visual, and highly transparent.

---

## 🛠️ Technology Stack

- **Backend Module**:
  - **FastAPI / Uvicorn**: Asynchronous Python web framework serving REST routers and WebSocket endpoints.
  - **Groq SDK**: Connects agents and news generators to Llama-3 completions on Groq's high-speed LPU inference engine.
  - **NumPy**: Performs high-performance mathematical operations on price series arrays for post-run analytics.
  - **Pydantic**: Validates request parameters and coordinates schema payloads.
- **Frontend Module**:
  - **React v18**: Implements hook-based states (`useState`, `useEffect`, `useRef`) for WebSocket updates and UI bindings.
  - **Vite**: Provides lightning-fast compilation and Hot Module Replacement (HMR).
  - **Vanilla CSS**: Clean, custom retro-terminal styling without heavy Tailwind configurations.
  - **Inline SVG**: Renders high-performance area charts, herding grids, and volatility comparison bars.

---

## 🏗️ System Architecture

```text
                 +---------------------------------------------+
                 |       VITE REACT TERMINAL DASHBOARD         |
                 |  - Live Price Chart   - Depth Book Lists    |
                 |  - Chronological Feed - Agent registry P&L  |
                 +-------+-----------------------------^-------+
                         |                             |
                 1. HTTP controls API             2. WS connection
                         |                             |
                         v                             |
                 +-------+-----------------------------+-------+
                 |            FASTAPI BACKEND SERVICE          |
                 |  - POST /api/start, /pause, /reset, /speed  |
                 |  - WebSocket Broadcasting Connection        |
                 +-------+-----------------------------^-------+
                         |                             |
                 3. Control Switches            4. Broadcast Packet
                         |                             |
                         v                             |
                 +-------+-----------------------------+-------+
                 |         SIMULATION ENGINE MANAGER           |
                 |                                             |
                 |   +-------------------------------------+   |
                 |   |           Simulation Loop           |   |
                 |   +--+-------------------------------+--+   |
                 |      |                               |      |
                 |   5. Parallel LLM Query      6. Match Orders|
                 |      v                               v      |
                 |   +------------------+       +-----------+  |
                 |   | 8-10 LLM Agents  |       | Limit Book|  |
                 |   | and Rule Bots    |       | Engine    |  |
                 |   +------------------+       +-----------+  |
                 +---------------------------------------------+
```

---

## 🧠 Engine Core Logic

### 1. Limit Order Book Matching Logic
The order book matching engine is written in pure Python. It processes limit buy and sell orders using price-time priority:
* **Bids Queue**: Sorted descending by price (highest bid first) and ascending by time (oldest order first).
* **Asks Queue**: Sorted ascending by price (lowest ask first) and ascending by time (oldest order first).
* **Execution**: When a buy order is submitted, the engine checks the top ask. If `buy.price >= best_ask.price`, a trade executes at the maker's price (the price of the order already sitting in the book). The quantity matched is the minimum of the two orders. The remaining quantity, if any, is queued back in the bids book. The inverse occurs for sell orders.

### 2. Multi-Agent Step Loop
In each simulation round:
1. The active agent array is shuffled to ensure randomized priority (no single agent always gets to trade first).
2. The engine checks if a macro news event should be generated (35% probability starting from round 2).
3. Spawns parallel workers using a `ThreadPoolExecutor` (max 3 workers) to retrieve agent decisions. Each worker introduces a small random jitter (0.1s to 1.5s) to stagger API calls and prevent Groq rate limits.
4. Generated orders are matching sequentially in the order book. Portfolios, balances, cash, holdings, and spreads are computed.
5. The round snapshot is compiled and broadcasted over WebSockets to all connected browsers.

### 3. LLM Reasoning Prompt Loop
LLM agents receive a system prompt outlining their trading personality (e.g. Trend-Following, Contrarian, or Panic-prone). In each round, they are provided with a clean context containing:
- Current market price and bid/ask spreads.
- Recent price history timeline.
- A list of recent macro news events.
- Their active cash balance and share holdings.

They reason on this context and output JSON commands: `{"action": "buy" | "sell" | "hold", "price": float, "quantity": int}`.

### 4. Post-Run Quantitative Analytics
Calculates three research-style metrics from price history and round summaries:
* **Herding Index ($H_t$)**: Measures agent consensus per round:
  $$H_t = \frac{|N_{\text{buy}} - N_{\text{sell}}|}{N_{\text{buy}} + N_{\text{sell}} + N_{\text{hold}}}$$
* **Volatility Shifts**: Computes the standard deviation of return series in a 4-round window before vs. after news releases.
* **Peak-to-Trough Drawdown**: Detects maximum price decline and counts the recovery timeline rounds back to peak price.

---

## 🛠️ Setup & Running

### 1. Prerequisites
- **Python**: v3.9 or higher
- **Node.js**: v16.0 or higher
- **Groq API Key**: Create one at the [Groq Console](https://console.groq.com/).

### 2. Environment Configuration
Create a `.env` file at the root of the project:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Run Backend Server
From the root directory:
```bash
# Create python virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run FastAPI module
python -m backend.main
```
The backend API server will start at **[http://127.0.0.1:8000](http://127.0.0.1:8000)**.

### 4. Run Frontend Server
In a new terminal window, navigate to the `frontend/` folder:
```bash
cd frontend

# Install node dependencies
npm install

# Run Vite dev server
npm run dev
```
The React dashboard application will open at **[http://localhost:5173](http://localhost:5173)**.
