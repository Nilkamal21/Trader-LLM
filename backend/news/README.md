# News Generation Layer

This package contains the news generation engine that publishes macro market developments to affect agent psychology and direction.

---

## 📄 File Directory

* **[news_generator.py](news_generator.py)**: Implements `NewsGenerator`.
  - **Purpose**: Generates custom financial headlines by feeding current stock prices and historical returns into the Groq LLM. It prompts the model to generate realistic, sentiment-labeled headlines (e.g. bullish, bearish, or neutral) that model the current market conditions.
