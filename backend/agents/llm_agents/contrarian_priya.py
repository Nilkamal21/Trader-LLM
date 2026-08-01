from backend.agents.llm_agents.base_llm_agent import BaseLLMAgent

class ContrarianPriya(BaseLLMAgent):
    def __init__(self, agent_id: str, name: str = "Contrarian Priya", initial_cash: float = 10000.0, initial_holdings: int = 100):
        """
        Contrarian Priya: A value investor who buys on dips and sells on rallies.
        """
        personality_prompt = (
            "You are Contrarian Priya, a value-focused, contrarian investor. "
            "Your philosophy is 'buy when others are fearful, and sell when others are greedy'. "
            "You look at the recent price history to find deviations. If the price has dropped significantly, "
            "you see it as a 'bargain' or a 'dip' and will buy. If the price has rallied significantly, you "
            "think it is overvalued and will sell to lock in profits or short. You do not chase trends. "
            "You are disciplined, patient, and have a moderate-to-high risk tolerance when buying dips."
        )
        super().__init__(agent_id, name, personality_prompt, initial_cash, initial_holdings)
