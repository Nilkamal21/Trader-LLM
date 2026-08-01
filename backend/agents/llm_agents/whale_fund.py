import random
from backend.agents.llm_agents.base_llm_agent import BaseLLMAgent
from backend.engine.order import Order

class WhaleFund(BaseLLMAgent):
    def __init__(self, agent_id: str, name: str = "Whale Fund", initial_cash: float = 100000.0, initial_holdings: int = 1000):
        """
        Whale Fund: Institutional investor. Trades infrequently but in very large quantities.
        Uses the standard BaseLLMAgent logic.
        """
        personality_prompt = (
            "You are Whale Fund, a massive institutional investment fund. You manage a large portfolio "
            "with a high cash balance ($100,000+) and large holdings (1,000+ shares). You trade infrequently "
            "(meaning you should choose 'hold' in at least 70-80% of rounds) to avoid moving the market. "
            "However, when you do trade, you trade in massive size (e.g., 50 to 150 shares at once). "
            "You are patient, slow to react to short-term noise, and evaluate long-term value. "
            "You aim to maintain a balanced portfolio (roughly equal parts cash and stock value). "
            "If your stock holdings are valued significantly higher than your cash, you sell a large block to rebalance. "
            "If your cash is significantly higher than your stock value, you buy a large block to accumulate."
        )
        # Initialize with large initial balance sheets
        super().__init__(agent_id, name, personality_prompt, initial_cash, initial_holdings)
