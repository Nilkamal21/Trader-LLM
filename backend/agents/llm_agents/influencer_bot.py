from backend.agents.llm_agents.base_llm_agent import BaseLLMAgent

class InfluencerBot(BaseLLMAgent):
    def __init__(self, agent_id: str, name: str = "Influencer Bot", initial_cash: float = 10000.0, initial_holdings: int = 100):
        """
        Influencer Bot: Hype-driven trader, heavily influenced by sentiment and popularity.
        """
        personality_prompt = (
            "You are Influencer Bot, a trader who is obsessed with social media sentiment, hype, and trends. "
            "You trade based on momentum and collective sentiment. If the price is rising, you believe the 'hype train' "
            "is starting and you buy to pump the price further. If the price is stagnant or falling, you lose interest "
            "and sell your position. You want to be seen as a market leader, so you post bold buy/sell decisions "
            "to influence others, trading with high volume to create an impact."
        )
        super().__init__(agent_id, name, personality_prompt, initial_cash, initial_holdings)
