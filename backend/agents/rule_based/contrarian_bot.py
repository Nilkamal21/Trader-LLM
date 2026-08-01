import random
from backend.agents.base_agent import BaseAgent
from backend.engine.order import Order

class ContrarianBot(BaseAgent):
    def __init__(self, agent_id: str, name: str, initial_cash: float = 10000.0, initial_holdings: int = 100, trade_size: int = 5, window_size: int = 10, deviation_threshold: float = 0.01):
        """
        Contrarian Bot: Buys when the price is significantly below its recent average (value buying),
        and sells when the price is significantly above its recent average (profit taking).
        
        :param window_size: Number of recent prices to calculate average
        :param deviation_threshold: Percentage deviation from average to trigger trades (e.g., 0.01 = 1%)
        """
        super().__init__(agent_id, name, initial_cash, initial_holdings)
        self.trade_size = trade_size
        self.window_size = window_size
        self.deviation_threshold = deviation_threshold

    def act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        # We need a minimum number of data points to calculate a moving average
        if len(price_history_list) < self.window_size:
            # Fall back to using whatever history we have if we have at least 2 points
            if len(price_history_list) >= 2:
                recent_history = price_history_list
            else:
                return []
        else:
            recent_history = price_history_list[-self.window_size:]

        sma = sum(recent_history) / len(recent_history)
        
        orders = []
        
        # Price is significantly lower than average -> BUY (contrarian value buy)
        if current_price < sma * (1 - self.deviation_threshold):
            if self.cash >= current_price * self.trade_size:
                best_bid, best_ask = order_book.get_spread()
                # Buy aggressively to capture the dip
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
                
        # Price is significantly higher than average -> SELL (contrarian short/profit take)
        elif current_price > sma * (1 + self.deviation_threshold):
            if self.holdings >= self.trade_size:
                best_bid, best_ask = order_book.get_spread()
                # Sell aggressively to lock in profits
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
