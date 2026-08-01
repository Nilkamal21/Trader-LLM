import os
import sys
import matplotlib.pyplot as plt

# Add the parent directory to the path so python can find backend/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.simulation.state import SimulationState
from backend.simulation.simulation_loop import SimulationLoop
from backend.agents.llm_agents.momentum_mike import MomentumMike
from backend.agents.llm_agents.contrarian_priya import ContrarianPriya
from backend.agents.llm_agents.panic_raj import PanicRaj
from backend.agents.llm_agents.influencer_bot import InfluencerBot
from backend.agents.llm_agents.market_maker_max import MarketMakerMax
from backend.agents.llm_agents.whale_fund import WhaleFund
from backend.agents.rule_based.noise_bot import NoiseBot

def test_llm_simulation():
    # Print instruction about keys
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key.startswith("YOUR_"):
        print("*" * 60)
        print("NOTICE: GROQ_API_KEY not configured in .env.")
        print("The simulation will run using high-fidelity MOCK LLM agents.")
        print("To run with real AI models, get an API key from https://console.groq.com/")
        print("and update the .env file in the root directory.")
        print("*" * 60 + "\n")
    else:
        print("*" * 60)
        print(f"Running Scale-Up simulation using real LLM models via Groq API!")
        print(f"Model: {os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')}")
        print("*" * 60 + "\n")

    ticker = "SIM"
    initial_price = 100.0
    
    # 1. Initialize simulation state
    state = SimulationState(ticker=ticker, initial_price=initial_price)
    
    # 2. Add the Full Cast of LLM Agents (6 unique personas)
    state.add_agent(MomentumMike("llm_mike", "Momentum Mike", initial_cash=10000, initial_holdings=100))
    state.add_agent(ContrarianPriya("llm_priya", "Contrarian Priya", initial_cash=10000, initial_holdings=100))
    state.add_agent(PanicRaj("llm_raj", "Panic Raj", initial_cash=10000, initial_holdings=100))
    state.add_agent(InfluencerBot("llm_influencer", "Influencer Bot", initial_cash=10000, initial_holdings=100))
    state.add_agent(MarketMakerMax("llm_mm", "Market Maker Max", initial_cash=15000, initial_holdings=100))
    state.add_agent(WhaleFund("llm_whale", "Whale Fund", initial_cash=100000, initial_holdings=1000))
    
    # Add a couple of noise bots to provide continuous liquidity
    state.add_agent(NoiseBot("noise_1", "Noise Trader 1", initial_cash=10000, initial_holdings=100, max_trade_size=5))
    state.add_agent(NoiseBot("noise_2", "Noise Trader 2", initial_cash=10000, initial_holdings=100, max_trade_size=5))
    
    # 3. Create Simulation Loop
    loop = SimulationLoop(state)
    
    # 4. Run for 8 rounds (keeps cost/rate limit friendly while verifying memory)
    num_rounds = 8
    print(f"Starting LLM simulation loop for {num_rounds} rounds...\n")
    
    for r in range(1, num_rounds + 1):
        print(f"=== ROUND {r:02d} START ===")
        summary = loop.step()
        print(f"=== ROUND {r:02d} END | Price: ${summary['current_price']:.2f} | Trades in Round: {summary['round_trades_count']} | Cumulative Trades: {summary['total_trades']} ===\n")

    # 5. Output Final Leaderboard
    print("\n--- Final Agent Leaderboard ---")
    final_price = state.price_history.current_price
    leaderboard = []
    for agent_id, agent in state.agents.items():
        port_val = agent.get_portfolio_value(final_price)
        # Calculate starting cash & holdings value
        start_val = agent.starting_portfolio_value
        pnl = port_val - start_val
        leaderboard.append((agent.name, agent.cash, agent.holdings, port_val, pnl))
        
    leaderboard.sort(key=lambda x: -x[3])
    for rank, (name, cash, holdings, val, pnl) in enumerate(leaderboard, 1):
        print(f"{rank}. {name:18s} | Cash: ${cash:9.2f} | Shares: {holdings:4d} | Portfolio: ${val:10.2f} | PnL: ${pnl:+.2f}")

    return state

def plot_simulation_results(state, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    prices = state.price_history.get_price_series()
    rounds = [i for i in range(len(prices))]
    
    plt.figure(figsize=(12, 6))
    plt.plot(rounds, prices, color='#a020f0', linewidth=2.5, label=f"{state.ticker} Stock Price")
    
    plt.title("Phase 4 Scale-Up Market Simulation Price History", fontsize=14, fontweight='bold', color='white')
    plt.xlabel("Simulation Steps / Trades", fontsize=12, color='white')
    plt.ylabel("Price ($)", fontsize=12, color='white')
    plt.grid(True, linestyle='--', alpha=0.3)
    
    # Premium Dark Style
    fig = plt.gcf()
    fig.patch.set_facecolor('#130a1c')
    ax = plt.gca()
    ax.set_facecolor('#0b0510')
    ax.spines['bottom'].set_color('#2a1835')
    ax.spines['top'].set_color('#2a1835')
    ax.spines['left'].set_color('#2a1835')
    ax.spines['right'].set_color('#2a1835')
    ax.tick_params(colors='white')
    plt.legend(facecolor='#0b0510', labelcolor='white')
    
    plot_path = os.path.join(output_dir, "test_llm_price_chart.png")
    plt.savefig(plot_path, dpi=300, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"\nPrice history chart saved to: {plot_path}")

if __name__ == "__main__":
    state = test_llm_simulation()
    
    # Save chart in tests directory
    tests_dir = os.path.dirname(os.path.abspath(__file__))
    plot_simulation_results(state, tests_dir)
    
    # Also save chart in artifacts folder
    artifact_dir = r"C:\Users\adhik\.gemini\antigravity-cli\brain\bcb8d3a7-90b7-4226-82a7-88e030331a8f"
    if os.path.exists(artifact_dir):
        plot_simulation_results(state, artifact_dir)
