import random
from backend.agents.base_agent import BaseAgent
from backend.engine.order import Order

class MomentumBot(BaseAgent):
    def __init__(self, agent_id: str, name: str, initial_cash: float = 10000.0, initial_holdings: int = 100, trade_size: int = 5):
        """
        Momentum Bot: Buys when the price is rising, sells when it is falling.
        """
        super().__init__(agent_id, name, initial_cash, initial_holdings)
        self.trade_size = trade_size

    def act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        # Need at least two prices in history to compute trend
        if len(price_history_list) < 2:
            return []

        last_price = price_history_list[-1]
        prev_price = price_history_list[-2]
        price_change = last_price - prev_price
        
        orders = []
        
        # Trend is up -> BUY
        if price_change > 0:
            # Check if we have enough cash to buy
            if self.cash >= current_price * self.trade_size:
                best_bid, best_ask = order_book.get_spread()
                # Set price slightly above the best ask (or current price) to ensure fill
                order_price = best_ask + 0.05 if best_ask is not None else current_price * 1.005
                order_price = max(0.01, round(order_price, 2))
                
                order = Order(
                    agent_id=self.agent_id,
                    ticker=ticker,
                    side='buy',
                    price=order_price,
                    quantity=self.trade_size
                )
                orders.append(order)
                
        # Trend is down -> SELL
        elif price_change < 0:
            # Check if we have enough shares to sell
            if self.holdings >= self.trade_size:
                best_bid, best_ask = order_book.get_spread()
                # Set price slightly below the best bid (or current price) to ensure fill
                order_price = best_bid - 0.05 if best_bid is not None else current_price * 0.995
                order_price = max(0.01, round(order_price, 2))
                
                order = Order(
                    agent_id=self.agent_id,
                    ticker=ticker,
                    side='sell',
                    price=order_price,
                    quantity=self.trade_size
                )
                orders.append(order)
                
        return orders
