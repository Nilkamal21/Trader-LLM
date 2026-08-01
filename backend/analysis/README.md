# Post-Run Analytics Module

This package contains the quantitative market analysis calculations performed at the end of each simulation round or when requested by the dashboard.

---

## 📄 File Directory

* **[analytics.py](analytics.py)**: Implements the core mathematical analytics calculations:
  - **`calculate_herding_index()`**: Determines decision correlation across agents per round.
  - **`calculate_news_volatility()`**: Measures price return standard deviations in a 4-round window before and after news announcements.
  - **`calculate_drawdown()`**: Computes the largest peak-to-trough price crash percentage, identify peak/trough round milestones, and counts recovery rounds.
  - **`calculate_analytics()`**: Compiles all quantitative results into a single payload for dashboard ingestion.
