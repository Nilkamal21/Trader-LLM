import os
import sys
import matplotlib.pyplot as plt

# Add the parent directory to the path so python can find backend/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.simulation.state import SimulationState
from backend.simulation.simulation_loop import SimulationLoop
from backend.agents.rule_based.momentum_bot import MomentumBot
from backend.agents.rule_based.contrarian_bot import ContrarianBot
from backend.agents.rule_based.noise_bot import NoiseBot

def test_simulation():
    ticker = "SIM"
    initial_price = 100.0
    
    # 1. Initialize simulation state
    state = SimulationState(ticker=ticker, initial_price=initial_price)
    
    # 2. Add rule-based agents with distinct profiles
    # Add Momentum Bots
    state.add_agent(MomentumBot("agent_m1", "Momentum_Mike", initial_cash=10000, initial_holdings=100, trade_size=10))
    state.add_agent(MomentumBot("agent_m2", "Momentum_Molly", initial_cash=10000, initial_holdings=100, trade_size=5))
    
    # Add Contrarian Bots
    state.add_agent(ContrarianBot("agent_c1", "Contrarian_Chris", initial_cash=10000, initial_holdings=100, trade_size=8, window_size=10, deviation_threshold=0.01))
    state.add_agent(ContrarianBot("agent_c2", "Contrarian_Clara", initial_cash=10000, initial_holdings=100, trade_size=4, window_size=5, deviation_threshold=0.005))
    
    # Add Noise Bots
    for i in range(1, 7):
        state.add_agent(NoiseBot(f"agent_n{i}", f"Noise_Trader_{i}", initial_cash=10000, initial_holdings=100, max_trade_size=3))
        
    print("Registered Agents:")
    for agent_id, agent in state.agents.items():
        print(f" - {agent}")
        
    # 3. Create Simulation Loop
    loop = SimulationLoop(state)
    
    # 4. Run for 200 rounds
    num_rounds = 200
    print(f"\nRunning simulation for {num_rounds} rounds...")
    
    for r in range(1, num_rounds + 1):
        summary = loop.step()
        if r % 20 == 0 or r == 1:
            print(f"Round {r:03d} | Price: ${summary['current_price']:.2f} | Bids/Asks: {summary['best_bid'] or 0:.2f}/{summary['best_ask'] or 0:.2f} | Total Trades: {summary['total_trades']}")

    # 5. Output Final Agent Performance
    print("\n--- Final Agent Leaderboard ---")
    final_price = state.price_history.current_price
    leaderboard = []
    for agent_id, agent in state.agents.items():
        port_val = agent.get_portfolio_value(final_price)
        leaderboard.append((agent.name, agent.cash, agent.holdings, port_val))
        
    leaderboard.sort(key=lambda x: -x[3])
    for rank, (name, cash, holdings, val) in enumerate(leaderboard, 1):
        profit = val - 20000.0  # starting cash=10k, stock=100 shares @ $100 = 10k -> total=20k
        print(f"{rank}. {name:18s} | Cash: ${cash:8.2f} | Shares: {holdings:3d} | Portfolio: ${val:9.2f} | PnL: ${profit:+.2f}")

    return state

def plot_simulation_results(state, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate Price Chart
    prices = state.price_history.get_price_series()
    rounds = [i for i in range(len(prices))]
    
    plt.figure(figsize=(12, 6))
    plt.plot(rounds, prices, color='#00a6ff', linewidth=2.5, label=f"{state.ticker} Stock Price")
    
    # Highlight trade executions
    trade_rounds = [t.timestamp for t in state.price_history.trades]
    trade_prices = [t.price for t in state.price_history.trades]
    
    plt.title("Phase 2 Rule-Based Market Simulation Price History", fontsize=14, fontweight='bold', color='white')
    plt.xlabel("Simulation Steps / Trades", fontsize=12, color='white')
    plt.ylabel("Price ($)", fontsize=12, color='white')
    plt.grid(True, linestyle='--', alpha=0.3)
    
    # Premium Dark Style
    fig = plt.gcf()
    fig.patch.set_facecolor('#1e1e24')
    ax = plt.gca()
    ax.set_facecolor('#121216')
    ax.spines['bottom'].set_color('#33333b')
    ax.spines['top'].set_color('#33333b')
    ax.spines['left'].set_color('#33333b')
    ax.spines['right'].set_color('#33333b')
    ax.tick_params(colors='white')
    plt.legend(facecolor='#121216', labelcolor='white')
    
    plot_path = os.path.join(output_dir, "test_rule_based_price_chart.png")
    plt.savefig(plot_path, dpi=300, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"\nPrice history chart saved to: {plot_path}")

if __name__ == "__main__":
    state = test_simulation()
    
    # Save chart in tests directory
    tests_dir = os.path.dirname(os.path.abspath(__file__))
    plot_simulation_results(state, tests_dir)
    
    # Also save chart in artifacts folder
    artifact_dir = r"C:\Users\adhik\.gemini\antigravity-cli\brain\bcb8d3a7-90b7-4226-82a7-88e030331a8f"
    if os.path.exists(artifact_dir):
        plot_simulation_results(state, artifact_dir)
