import random
import time
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor
from backend.simulation.state import SimulationState
from backend.news.news_generator import NewsGenerator

class SimulationLoop:
    def __init__(self, state: SimulationState):
        """
        Manages the round-by-round execution of the market simulation.
        
        :param state: An instance of SimulationState
        """
        self.state = state
        self.is_running = False
        self.news_generator = NewsGenerator(state.ticker)

    def step(self) -> Dict[str, Any]:
        """
        Executes a single simulation round.
        Shuffles the active agents, lets them trade, matches orders,
        updates agent portfolios, and records the new state.
        
        :return: A dictionary summarizing the state of the market after this round.
        """
        self.state.current_round += 1
        
        # 1. Gather all registered agents and shuffle them
        # Shuffling prevents the same agent from always getting execution priority.
        agent_ids = list(self.state.agents.keys())
        random.shuffle(agent_ids)
        
        round_trades = []
        orders_submitted = 0
        
        # 2. Get the history of executed trade prices as a list of floats
        price_history_list = self.state.price_history.get_price_series()
        current_price = self.state.price_history.current_price
        
        # Check if a news item is published this round (35% chance starting from round 2)
        round_news = None
        if self.state.current_round > 1 and random.random() < 0.35:
            news_item = self.news_generator.generate_news(current_price)
            self.state.news_history.append(news_item)
            round_news = news_item.to_dict()
            print(f"\n[BREAKING NEWS] {news_item}\n")

        # Get news items published in the last 2 rounds (including current round)
        recent_news = self.state.news_history[-2:] if self.state.news_history else []

        # 3. Request actions from all agents in parallel
        def get_agent_decision(agent):
            # Introduce a small random jitter to stagger API calls and avoid 429 spikes
            jitter = random.uniform(0.1, 1.5)
            time.sleep(jitter)
            
            try:
                orders = agent.act(
                    ticker=self.state.ticker,
                    current_price=current_price,
                    price_history_list=price_history_list,
                    order_book=self.state.order_book,
                    recent_news=recent_news
                )
                return agent.agent_id, orders
            except Exception as e:
                print(f"Error getting decision from {agent.name}: {e}")
                return agent.agent_id, []

        # Limit max_workers to 3 to manage API call concurrency politely
        with ThreadPoolExecutor(max_workers=3) as executor:
            agents_list = [self.state.agents[aid] for aid in agent_ids]
            results = list(executor.map(get_agent_decision, agents_list))
            
        # 4. Sequentially process the generated orders in the order book
        # This keeps order matching deterministic and thread-safe
        round_decisions = {}
        for agent_id, orders in results:
            if not orders:
                round_decisions[agent_id] = "hold"
            else:
                sides = [o.side.lower() for o in orders]
                if "buy" in sides and "sell" in sides:
                    round_decisions[agent_id] = "make"
                elif "buy" in sides:
                    round_decisions[agent_id] = "buy"
                elif "sell" in sides:
                    round_decisions[agent_id] = "sell"
                else:
                    round_decisions[agent_id] = "hold"

            for order in orders:
                orders_submitted += 1
                trades = self.state.order_book.add_order(order)
                if trades:
                    round_trades.extend(trades)
        
        # 5. Process all trades to update agent portfolios and main price history
        self.state.process_trades(round_trades)
        
        # 6. Gather summary of this round
        summary = self.state.get_market_summary()
        summary["round_trades_count"] = len(round_trades)
        summary["orders_submitted_count"] = orders_submitted
        summary["news"] = round_news
        summary["round_trades"] = [t.to_dict() for t in round_trades]
        summary["decisions"] = round_decisions
        
        self.state.logs.append(summary)
        return summary

    def run(self, num_rounds: int) -> List[Dict[str, Any]]:
        """
        Runs the simulation loop for a set number of rounds.
        """
        self.is_running = True
        summaries = []
        for _ in range(num_rounds):
            if not self.is_running:
                break
            summary = self.step()
            summaries.append(summary)
        self.is_running = False
        return summaries
