# Matching Engine

This package contains the core limit order book matching engine. It is written from scratch in pure Python with zero heavy dependencies to ensure clean, transparent order queuing and transaction executions.

---

## 📄 File Directory

- **[order.py](order.py)**: Establishes standard data structures:
  - `Order`: Dataclass capturing properties (`order_id`, `agent_id`, `side`, `price`, `quantity`, `remaining_quantity`).
  - `Trade`: Dataclass capturing transaction executions (`buyer_id`, `seller_id`, `price`, `quantity`, `timestamp`).
- **[order_book.py](order_book.py)**: Implements the central `OrderBook` logic:
  - Maintains separate queues for `bids` and `asks` sorted by price-time priority.
  - Matches buy and sell orders against current queues using Maker-pricing.
  - Generates trades and updates order depth tables (`get_depth()`).
