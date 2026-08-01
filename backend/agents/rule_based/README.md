# Rule-Based Trading Agents

This directory contains deterministic, rule-based agents. They do not invoke LLM API calls and are designed to inject baseline liquidity into the limit order book.

---

## 📄 File Directory

* **[noise_bot.py](noise_bot.py)**: The `NoiseBot` implementation.
  - **Purpose**: Generates random limit buy/sell orders around the current market price with randomized quantities. This simulates retail "noise traders", creating a continuous order flow buffer so that the order book has constant liquidity depth for LLM agents to cross against.
