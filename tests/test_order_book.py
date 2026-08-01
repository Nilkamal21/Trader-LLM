import os
import sys
import random
import time
import matplotlib.pyplot as plt

# Add the parent directory to the path so python can find backend/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.engine.order import Order
from backend.engine.order_book import OrderBook
from backend.engine.price_history import PriceHistory

def run_simulation(num_orders=1000, initial_price=100.0):
    print(f"Starting simulation with {num_orders} orders...")
    ticker = "SIM"
    book = OrderBook(ticker)
    history = PriceHistory(ticker, initial_price=initial_price)
    
    current_price = initial_price
    
    # Store prices over time to plot *all* updates (even when there are no trades,
    # we can track the mid-price of the book, but we'll plot the executed trade prices)
    for i in range(num_orders):
        side = random.choice(['buy', 'sell'])
        qty = random.randint(1, 15)
        
        best_bid, best_ask = book.get_spread()
        
        # Decide if this order is aggressive (crosses the spread to match)
        # or passive (adds liquidity to the book)
        is_aggressive = random.random() < 0.35
        
        if side == 'buy':
            if is_aggressive:
                # Buy aggressively: set price at or above best ask (or current price if book is empty)
                if best_ask is not None:
                    # Match cheapest ask, or slightly higher to sweep depth
                    price = best_ask + random.uniform(0.0, 1.0)
                else:
                    price = current_price + random.uniform(0.1, 2.0)
            else:
                # Buy passively: set price below best bid (or current price if empty)
                if best_bid is not None:
                    price = best_bid - random.uniform(0.1, 1.5)
                else:
                    price = current_price - random.uniform(0.5, 2.0)
        else: # sell
            if is_aggressive:
                # Sell aggressively: set price at or below best bid (or current price if empty)
                if best_bid is not None:
                    price = best_bid - random.uniform(0.0, 1.0)
                else:
                    price = current_price - random.uniform(0.1, 2.0)
            else:
                # Sell passively: set price above best ask (or current price if empty)
                if best_ask is not None:
                    price = best_ask + random.uniform(0.1, 1.5)
                else:
                    price = current_price + random.uniform(0.5, 2.0)
        
        # Keep prices positive
        price = max(0.01, round(price, 2))
        
        # Create and submit the order
        agent_id = f"Agent_{random.randint(1, 10)}"
        # Simulate sequential timestamps
        order_timestamp = time.time() + (i * 0.1)
        order = Order(agent_id, ticker, side, price, qty, timestamp=order_timestamp)
        
        # Process in the order book
        trades = book.add_order(order)
        
        if trades:
            history.record_trades(trades)
            current_price = history.current_price
            print(f"[{i}] Trade Executed: {trades[-1]} | New Price: {current_price:.2f}")

    print(f"Simulation completed. Total trades executed: {len(history.trades)}")
    return book, history

def plot_results(history, book, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Plot Trade Prices over time
    plt.figure(figsize=(12, 6))
    
    # Get series
    prices = history.get_price_series()
    timestamps = [i for i in range(len(prices))] # use transaction index as x-axis for clean step view
    
    plt.plot(timestamps, prices, color='#00ff88', linewidth=2, label="Executed Trade Price")
    plt.title("Synthetic Stock Price History (Phase 1 Matching Engine Test)", fontsize=14, fontweight='bold', color='white')
    plt.xlabel("Trade Number", fontsize=12, color='white')
    plt.ylabel("Price ($)", fontsize=12, color='white')
    plt.grid(True, linestyle='--', alpha=0.3)
    
    # Adjust style for dark/premium aesthetic
    fig = plt.gcf()
    fig.patch.set_facecolor('#1a1a1a')
    ax = plt.gca()
    ax.set_facecolor('#242424')
    ax.spines['bottom'].set_color('#444444')
    ax.spines['top'].set_color('#444444')
    ax.spines['left'].set_color('#444444')
    ax.spines['right'].set_color('#444444')
    ax.tick_params(colors='white')
    plt.legend(facecolor='#242424', labelcolor='white')
    
    plot_path = os.path.join(output_dir, "test_price_chart.png")
    plt.savefig(plot_path, dpi=300, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    
    print(f"Price chart saved to {plot_path}")
    
    # 2. Print Order Book state
    bids, asks = book.get_depth()
    print("\n--- Final Order Book Depth ---")
    print("ASKS (Sells):")
    for price, qty in reversed(asks[:5]):
        print(f"  Price: ${price:6.2f} | Qty: {qty:4d}")
    print("------------------------------")
    bid_p, ask_p = book.get_spread()
    print(f"  Spread: Bid ${bid_p or 0:.2f} - Ask ${ask_p or 0:.2f}")
    print("------------------------------")
    print("BIDS (Buys):")
    for price, qty in bids[:5]:
        print(f"  Price: ${price:6.2f} | Qty: {qty:4d}")
    print("------------------------------")

if __name__ == "__main__":
    # Create output directories
    workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(workspace_dir, "tests")
    
    book, history = run_simulation(num_orders=800, initial_price=100.0)
    plot_results(history, book, output_dir)
    
    # If artifact directory is known, save a copy there too
    artifact_dir = r"C:\Users\adhik\.gemini\antigravity-cli\brain\bcb8d3a7-90b7-4226-82a7-88e030331a8f"
    if os.path.exists(artifact_dir):
        plot_results(history, book, artifact_dir)
