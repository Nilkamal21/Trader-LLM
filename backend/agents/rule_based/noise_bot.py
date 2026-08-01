import random
from backend.agents.base_agent import BaseAgent
from backend.engine.order import Order

class NoiseBot(BaseAgent):
    def __init__(self, agent_id: str, name: str, initial_cash: float = 10000.0, initial_holdings: int = 100, max_trade_size: int = 3):
        """
        Noise Bot: Trades randomly with small size. Provides liquidity and noise to the market.
        """
        super().__init__(agent_id, name, initial_cash, initial_holdings)
        self.max_trade_size = max_trade_size

    def act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        # Determine action (buy, sell, or hold/do nothing)
        action = random.choice(['buy', 'sell', 'hold'])
        if action == 'hold':
            return []

        qty = random.randint(1, self.max_trade_size)
        best_bid, best_ask = order_book.get_spread()
        orders = []

        # 50/50 chance of being passive (resting order) or aggressive (marketable order)
        is_aggressive = random.random() < 0.5

        if action == 'buy':
            # Check cash
            if self.cash < current_price * qty:
                return []
                
            if is_aggressive:
                order_price = best_ask + 0.02 if best_ask is not None else current_price * 1.002
            else:
                order_price = best_bid - 0.02 if best_bid is not None else current_price * 0.998
                
            order_price = max(0.01, round(order_price, 2))
            
            orders.append(Order(
                agent_id=self.agent_id,
                ticker=ticker,
                side='buy',
                price=order_price,
                quantity=qty
            ))

        elif action == 'sell':
            # Check holdings
            if self.holdings < qty:
                return []
                
            if is_aggressive:
                order_price = best_bid - 0.02 if best_bid is not None else current_price * 0.998
            else:
                order_price = best_ask + 0.02 if best_ask is not None else current_price * 1.002
                
            order_price = max(0.01, round(order_price, 2))
            
            orders.append(Order(
                agent_id=self.agent_id,
                ticker=ticker,
                side='sell',
                price=order_price,
                quantity=qty
            ))

        return orders
