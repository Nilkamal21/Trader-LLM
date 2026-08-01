# Agents Registry

This package holds the definition and strategies of all active traders participating in the Stock LLM simulation loop. 

---

## 📂 Subdirectories

- **[llm_agents/](llm_agents/)**: Large Language Model-driven agents that utilize Groq API chat completions to formulate complex, sentiment-aware trading decisions and detailed reasoning logs.
- **[rule_based/](rule_based/)**: Quick, deterministic bots that execute rule-based policies (e.g. noise traders) to inject baseline liquidity into the limit order book.

---

## 📄 Core Base Agent File

* **[agent.py](agent.py)**: Defines the abstract `TradingAgent` base class. 
  - **Purpose**: Establishes standard properties (`agent_id`, `name`, `cash`, `holdings`, and `portfolio_value`) and forces child implementations to expose an `act()` method that returns standard order packages to ensure interface compatibility.
