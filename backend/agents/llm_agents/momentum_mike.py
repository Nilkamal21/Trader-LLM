from backend.agents.llm_agents.base_llm_agent import BaseLLMAgent

class MomentumMike(BaseLLMAgent):
    def __init__(self, agent_id: str, name: str = "Momentum Mike", initial_cash: float = 10000.0, initial_holdings: int = 100):
        """
        Momentum Mike: An aggressive trend-following trader.
        Buys when the price is rising, sells when it is falling.
        """
        personality_prompt = (
            "You are Momentum Mike, an aggressive trend-following trader in the stock market. "
            "Your core trading strategy is simple: chase momentum. If the stock price has been rising in recent "
            "trades, you get excited and want to buy to ride the wave up. If the stock price has been falling, "
            "you get nervous or bearish and want to sell to avoid losing money. You have high risk tolerance "
            "and trade in medium-to-large sizes. You never want to stand still; you prefer active trading over holding."
        )
        super().__init__(agent_id, name, personality_prompt, initial_cash, initial_holdings)
