from typing import Dict, List, Any
import time

from backend.engine.order import Trade
from backend.engine.order_book import OrderBook
from backend.engine.price_history import PriceHistory
from backend.agents.base_agent import BaseAgent

class SimulationState:
    def __init__(self, ticker: str, initial_price: float = 100.0):
        """
        Maintains the runtime state of the stock market simulation.
        
        :param ticker: Stock ticker being traded
        :param initial_price: Starting price of the stock
        """
        self.ticker = ticker
        self.current_round = 0
        self.order_book = OrderBook(ticker)
        self.price_history = PriceHistory(ticker, initial_price=initial_price)
        self.agents: Dict[str, BaseAgent] = {}
        self.logs: List[Dict[str, Any]] = []
        self.news_history: List[Any] = []

    def add_agent(self, agent: BaseAgent):
        """
        Registers an agent in the simulation.
        """
        if agent.agent_id in self.agents:
            raise ValueError(f"Agent with ID '{agent.agent_id}' already registered.")
        self.agents[agent.agent_id] = agent

    def process_trades(self, trades: List[Trade]):
        """
        Processes executed trades by updating agent portfolios and price history.
        """
        for trade in trades:
            # Record trade in price history
            self.price_history.record_trade(trade)
            
            # Update buyer portfolio
            buyer = self.agents.get(trade.buyer_id)
            if buyer:
                buyer.update_holdings(side='buy', price=trade.price, quantity=trade.quantity)
                
            # Update seller portfolio
            seller = self.agents.get(trade.seller_id)
            if seller:
                seller.update_holdings(side='sell', price=trade.price, quantity=trade.quantity)

    def get_market_summary(self) -> dict:
        """
        Returns a dictionary summarizing the current market state.
        """
        best_bid, best_ask = self.order_book.get_spread()
        
        agent_summaries = {}
        for agent_id, agent in self.agents.items():
            last_reasoning = ""
            if hasattr(agent, 'decision_memory') and agent.decision_memory:
                last_reasoning = agent.decision_memory[-1]['reasoning']
            else:
                last_reasoning = "Trading according to predefined rule strategy."
                
            pnl = agent.get_portfolio_value(self.price_history.current_price) - agent.starting_portfolio_value
            
            agent_summaries[agent_id] = {
                "name": agent.name,
                "cash": agent.cash,
                "holdings": agent.holdings,
                "portfolio_value": agent.get_portfolio_value(self.price_history.current_price),
                "pnl": pnl,
                "last_reasoning": last_reasoning
            }

        return {
            "round": self.current_round,
            "current_price": self.price_history.current_price,
            "best_bid": best_bid,
            "best_ask": best_ask,
            "total_trades": len(self.price_history.trades),
            "agents": agent_summaries
        }
