from backend.engine.order import Order

class BaseAgent:
    def __init__(self, agent_id: str, name: str, initial_cash: float = 10000.0, initial_holdings: int = 100):
        """
        Base class for all trading agents.
        
        :param agent_id: Unique string identifier for the agent
        :param name: Human-readable name of the agent
        :param initial_cash: Starting cash in USD
        :param initial_holdings: Starting stock holdings (shares)
        """
        self.agent_id = agent_id
        self.name = name
        self.cash = float(initial_cash)
        self.holdings = int(initial_holdings)
        self.starting_portfolio_value = self.cash + (self.holdings * 100.0) # initial stock price reference = $100
        self.trade_history = []

    def get_portfolio_value(self, current_price: float) -> float:
        """
        Calculates total portfolio value (cash + stock value).
        """
        return self.cash + (self.holdings * current_price)

    def act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        """
        Decides on actions for the round.
        Should be overridden by subclasses.
        
        :param ticker: Stock ticker being traded
        :param current_price: Current market price
        :param price_history_list: List of historical trade price floats
        :param order_book: The current OrderBook object
        :return: List of Order objects to submit to the matching engine
        """
        raise NotImplementedError("Each agent must implement the act method.")

    def update_holdings(self, side: str, price: float, quantity: int):
        """
        Updates agent's cash and holdings after a trade is executed.
        
        :param side: 'buy' if agent bought, 'sell' if agent sold
        :param price: Price at which the trade occurred
        :param quantity: Quantity traded
        """
        cost = price * quantity
        if side.lower() == 'buy':
            if self.cash < cost:
                pass
            self.cash -= cost
            self.holdings += quantity
        elif side.lower() == 'sell':
            if self.holdings < quantity:
                pass
            self.cash += cost
            self.holdings -= quantity
            
        self.trade_history.append({
            "side": side.lower(),
            "price": price,
            "quantity": quantity,
            "total_value": cost
        })

    def __repr__(self):
        return f"[{self.name}] Cash: ${self.cash:.2f} | Holdings: {self.holdings}"
