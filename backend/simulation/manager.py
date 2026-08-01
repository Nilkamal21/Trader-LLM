import asyncio
import time
from typing import Dict, Any, Optional, List
from backend.simulation.state import SimulationState
from backend.simulation.simulation_loop import SimulationLoop
from backend.agents.llm_agents.momentum_mike import MomentumMike
from backend.agents.llm_agents.contrarian_priya import ContrarianPriya
from backend.agents.llm_agents.panic_raj import PanicRaj
from backend.agents.llm_agents.influencer_bot import InfluencerBot
from backend.agents.llm_agents.market_maker_max import MarketMakerMax
from backend.agents.llm_agents.whale_fund import WhaleFund
from backend.agents.rule_based.noise_bot import NoiseBot

class SimulationManager:
    def __init__(self):
        """
        Orchestrates starting, pausing, resetting and running the market simulation
        in an asynchronous background task.
        """
        self.state: Optional[SimulationState] = None
        self.loop: Optional[SimulationLoop] = None
        self.is_running = False
        self.delay = 1.5  # Seconds between steps
        self.task: Optional[asyncio.Task] = None
        self.broadcast_callback = None
        
        # Replay fields
        self.is_replay = False
        self.replay_logs: List[Dict[str, Any]] = []
        self.replay_prices: List[float] = []
        self.replay_index = 0
        
        self.reset()

    def reset(self):
        """
        Resets the simulation state and all participating agents.
        """
        self.stop()
        self.is_replay = False
        self.replay_logs = []
        self.replay_prices = []
        self.replay_index = 0
        
        self.state = SimulationState("SIM", initial_price=100.0)
        
        # Add LLM agents
        self.state.add_agent(MomentumMike("llm_mike", "Momentum Mike", initial_cash=10000, initial_holdings=100))
        self.state.add_agent(ContrarianPriya("llm_priya", "Contrarian Priya", initial_cash=10000, initial_holdings=100))
        self.state.add_agent(PanicRaj("llm_raj", "Panic Raj", initial_cash=10000, initial_holdings=100))
        self.state.add_agent(InfluencerBot("llm_influencer", "Influencer Bot", initial_cash=10000, initial_holdings=100))
        self.state.add_agent(MarketMakerMax("llm_mm", "Market Maker Max", initial_cash=15000, initial_holdings=100))
        self.state.add_agent(WhaleFund("llm_whale", "Whale Fund", initial_cash=100000, initial_holdings=1000))
        
        # Add Rule-based bots to inject liquidity
        self.state.add_agent(NoiseBot("noise_1", "Noise Trader 1", initial_cash=10000, initial_holdings=100, max_trade_size=5))
        self.state.add_agent(NoiseBot("noise_2", "Noise Trader 2", initial_cash=10000, initial_holdings=100, max_trade_size=5))
        
        self.loop = SimulationLoop(self.state)

    def start(self, broadcast_callback):
        """
        Starts the simulation as a background loop.
        """
        self.broadcast_callback = broadcast_callback
        if not self.is_running:
            self.is_running = True
            if self.is_replay:
                self.task = asyncio.create_task(self._run_replay_loop())
            else:
                self.task = asyncio.create_task(self._run_loop())

    def stop(self):
        """
        Stops/Pauses the simulation task.
        """
        self.is_running = False
        if self.task:
            self.task.cancel()
            self.task = None

    async def _run_loop(self):
        try:
            while self.is_running:
                # step() runs blocking operations (sleeps, API requests),
                # so we execute it in a thread executor to keep FastAPI responsive
                loop_executor = asyncio.get_running_loop()
                summary = await loop_executor.run_in_executor(None, self.loop.step)
                
                # Format ws update payload
                ws_update = self.get_websocket_update(summary)
                
                if self.broadcast_callback:
                    await self.broadcast_callback(ws_update)
                
                await asyncio.sleep(self.delay)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"[Simulation Manager] Error in background task: {e}")
            self.is_running = False

    async def _run_replay_loop(self):
        try:
            while self.is_running and self.replay_index < len(self.replay_logs):
                summary = self.replay_logs[self.replay_index]
                
                # Update current state representation so REST history and analytics endpoints work
                self.state.current_round = summary["round"]
                price = summary["current_price"]
                self.state.price_history.prices.append(price)
                self.state.price_history.current_price = price
                
                # Append to logs
                self.state.logs.append(summary)
                
                # Format ws update payload
                ws_update = self.get_websocket_update(summary)
                
                if self.broadcast_callback:
                    await self.broadcast_callback(ws_update)
                
                self.replay_index += 1
                await asyncio.sleep(self.delay)
                
            if self.replay_index >= len(self.replay_logs):
                self.is_running = False
        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"[Simulation Manager] Error in replay task: {e}")
            self.is_running = False

    def save_current_run(self, name: str) -> bool:
        if not self.state or not self.state.logs:
            return False
        os.makedirs(os.path.join("backend", "data", "saved_runs"), exist_ok=True)
        filepath = os.path.join("backend", "data", "saved_runs", f"{name}.json")
        data = {
            "prices": self.state.price_history.get_price_series(),
            "logs": self.state.logs
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        return True

    def load_replay(self, name: str) -> bool:
        filepath = os.path.join("backend", "data", "saved_runs", f"{name}.json")
        if not os.path.exists(filepath):
            return False
            
        with open(filepath, "r") as f:
            data = json.load(f)
            
        self.stop()
        self.is_replay = True
        self.replay_logs = data["logs"]
        self.replay_prices = data["prices"]
        self.replay_index = 0
        
        # Reset state but keep logs and prices clear so we can stream them step-by-step
        self.state = SimulationState("SIM", initial_price=self.replay_prices[0])
        self.state.logs = []
        return True

    def list_saved_runs(self) -> List[str]:
        dirpath = os.path.join("backend", "data", "saved_runs")
        if not os.path.exists(dirpath):
            return []
        runs = []
        for filename in os.listdir(dirpath):
            if filename.endswith(".json"):
                runs.append(filename[:-5])
        return sorted(runs)

    def get_websocket_update(self, summary: dict) -> dict:
        if self.is_replay:
            return {
                "type": "market_update",
                "round": summary["round"],
                "current_price": summary["current_price"],
                "best_bid": summary["best_bid"],
                "best_ask": summary["best_ask"],
                "round_trades": summary.get("round_trades", []),
                "round_trades_count": summary.get("round_trades_count", 0),
                "orders_submitted_count": summary.get("orders_submitted_count", 0),
                "news": summary.get("news", []),
                "agents": summary.get("agents", {})
            }

        # Gather order book depth
        bids_depth, asks_depth = self.state.order_book.get_depth()

        agents_data = {}
        for agent_id, agent in self.state.agents.items():
            last_reasoning = ""
            if hasattr(agent, 'decision_memory') and agent.decision_memory:
                last_reasoning = agent.decision_memory[-1]['reasoning']
            elif hasattr(agent, 'name'):
                last_reasoning = "Trading according to predefined rule strategy."
                
            # Gather active orders for this agent in the book
            agent_bids = [{"price": o.price, "qty": o.remaining_quantity} for o in self.state.order_book.bids if o.agent_id == agent_id]
            agent_asks = [{"price": o.price, "qty": o.remaining_quantity} for o in self.state.order_book.asks if o.agent_id == agent_id]
            
            agents_data[agent_id] = {
                "name": agent.name,
                "cash": agent.cash,
                "holdings": agent.holdings,
                "portfolio_value": agent.get_portfolio_value(self.state.price_history.current_price),
                "pnl": agent.get_portfolio_value(self.state.price_history.current_price) - agent.starting_portfolio_value,
                "last_reasoning": last_reasoning,
                "bids": agent_bids,
                "asks": agent_asks
            }

        return {
            "type": "market_update",
            "round": summary["round"],
            "current_price": summary["current_price"],
            "best_bid": summary["best_bid"],
            "best_ask": summary["best_ask"],
            "bids_depth": bids_depth,
            "asks_depth": asks_depth,
            "round_trades": summary["round_trades"],
            "round_trades_count": summary["round_trades_count"],
            "orders_submitted_count": summary["orders_submitted_count"],
            "news": summary["news"],
            "agents": agents_data
        }
