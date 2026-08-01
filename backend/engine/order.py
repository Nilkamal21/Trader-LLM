import time
from uuid import uuid4

class Order:
    def __init__(self, agent_id: str, ticker: str, side: str, price: float, quantity: int, timestamp: float = None):
        """
        Represents a limit order in the matching engine.
        
        :param agent_id: ID of the agent placing the order
        :param ticker: Stock ticker (e.g., 'AAPL')
        :param side: 'buy' or 'sell'
        :param price: Limit price
        :param quantity: Total quantity to trade
        :param timestamp: Unix timestamp of order creation (defaults to current time)
        """
        self.order_id = str(uuid4())
        self.agent_id = agent_id
        self.ticker = ticker
        self.side = side.lower()
        if self.side not in ('buy', 'sell'):
            raise ValueError("Order side must be 'buy' or 'sell'")
        self.price = float(price)
        self.quantity = int(quantity)
        self.remaining_quantity = int(quantity)
        self.timestamp = timestamp if timestamp is not None else time.time()

    def is_filled(self) -> bool:
        return self.remaining_quantity <= 0

    def fill(self, qty: int):
        if qty > self.remaining_quantity:
            raise ValueError(f"Cannot fill {qty} units; only {self.remaining_quantity} remaining.")
        self.remaining_quantity -= qty

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "agent_id": self.agent_id,
            "ticker": self.ticker,
            "side": self.side,
            "price": self.price,
            "quantity": self.quantity,
            "remaining_quantity": self.remaining_quantity,
            "timestamp": self.timestamp
        }

    def __repr__(self):
        return (f"Order(ID: {self.order_id[:8]}... | {self.side.upper()} | "
                f"Agent: {self.agent_id} | Price: {self.price:.2f} | "
                f"Qty: {self.remaining_quantity}/{self.quantity})")


class Trade:
    def __init__(self, buyer_id: str, seller_id: str, ticker: str, price: float, quantity: int, timestamp: float = None, trade_id: str = None):
        """
        Represents an executed trade.
        """
        self.trade_id = trade_id if trade_id is not None else str(uuid4())
        self.buyer_id = buyer_id
        self.seller_id = seller_id
        self.ticker = ticker
        self.price = float(price)
        self.quantity = int(quantity)
        self.timestamp = timestamp if timestamp is not None else time.time()

    def to_dict(self) -> dict:
        return {
            "trade_id": self.trade_id,
            "buyer_id": self.buyer_id,
            "seller_id": self.seller_id,
            "ticker": self.ticker,
            "price": self.price,
            "quantity": self.quantity,
            "timestamp": self.timestamp
        }

    def __repr__(self):
        return (f"Trade(Price: {self.price:.2f} | Qty: {self.quantity} | "
                f"Buyer: {self.buyer_id} | Seller: {self.seller_id} | "
                f"Time: {self.timestamp:.4f})")
