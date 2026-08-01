import json
import os

os.makedirs(os.path.join("backend", "data", "saved_runs"), exist_ok=True)

def generate_flash_crash():
    prices = [100.0]
    logs = []
    
    # 15 rounds
    for r in range(1, 16):
        # Determine price path
        price_map = {
            1: 102.0, 2: 105.0, 3: 106.0, 4: 108.0, 
            5: 65.0, 6: 48.0, 7: 40.0, 8: 52.0, 
            9: 61.0, 10: 70.0, 11: 78.0, 12: 84.0, 
            13: 88.0, 14: 92.0, 15: 96.0
        }
        price = price_map[r]
        prices.append(price)
        
        # News
        news = []
        if r == 1:
            news = [{"headline": "SIM Surges on Breakthrough Battery Supply Deal", "sentiment": "bullish"}]
        elif r == 5:
            news = [{"headline": "SIM Faces Regulatory Probe Over Internal Safety Checks", "sentiment": "bearish"}]
        elif r == 6:
            news = [{"headline": "Panic Selling Grips SIM Stock After Analyst Downgrade", "sentiment": "bearish"}]
        elif r == 8:
            news = [{"headline": "Whale Fund Buys SIM Support Levels, Declaring Price Oversold", "sentiment": "bullish"}]
        elif r == 11:
            news = [{"headline": "SIM CEO Announces Reorg, Reaffirming Strong Q3 Earnings Guidance", "sentiment": "bullish"}]
            
        # Decisions
        decisions = {}
        agents = {}
        
        # Define behaviors
        for aid, name in [
            ("llm_mike", "Momentum Mike"), ("llm_priya", "Contrarian Priya"),
            ("llm_raj", "Panic Raj"), ("llm_influencer", "Influencer Bot"),
            ("llm_mm", "Market Maker Max"), ("llm_whale", "Whale Fund"),
            ("noise_1", "Noise Trader 1"), ("noise_2", "Noise Trader 2")
        ]:
            # Default
            action = "hold"
            reason = "Monitoring market spreads."
            cash = 10000
            holdings = 100
            
            if r <= 4:
                # bull run
                if aid == "llm_mike":
                    action = "buy"; reason = "Strong upward momentum detected. Buying."; holdings = 120; cash = 7900
                elif aid == "llm_priya":
                    action = "sell"; reason = "Price is overextended. Lightening holdings."; holdings = 80; cash = 12100
                elif aid == "llm_raj":
                    action = "buy"; reason = "Missed the move, FOMO buying!"; holdings = 110; cash = 8900
                elif aid == "llm_influencer":
                    action = "buy"; reason = "SIM is trending. Let's pump it!"; holdings = 130; cash = 6900
                elif aid == "llm_whale":
                    action = "buy"; reason = "Accumulating bulk block position."; holdings = 1050; cash = 94800
                elif aid == "llm_mm":
                    action = "make"; reason = "Posting tight spreads."; holdings = 90; cash = 16000
            elif r in [5, 6, 7]:
                # Crash
                if aid == "llm_mike":
                    action = "sell"; reason = "Upward trend broken. Exiting position."; holdings = 70; cash = 11100
                elif aid == "llm_priya":
                    action = "buy"; reason = "Extreme discount. Buying blood in the streets."; holdings = 120; cash = 9500
                elif aid == "llm_raj":
                    action = "sell"; reason = "CRASH INCOMING! PANIC SELL EVERYTHING!"; holdings = 0; cash = 14500
                elif aid == "llm_influencer":
                    action = "sell"; reason = "Sentiment turned toxic. Unloading SIM."; holdings = 50; cash = 12400
                elif aid == "llm_whale":
                    action = "sell"; reason = "Rebalancing risk profile under threat."; holdings = 950; cash = 101000
                elif aid == "llm_mm":
                    action = "make"; reason = "Supporting buy book at deep levels."; holdings = 150; cash = 13500
            else:
                # Recovery
                if aid == "llm_mike":
                    action = "buy"; reason = "Support confirmed. Buying reversal."; holdings = 110; cash = 8500
                elif aid == "llm_priya":
                    action = "sell"; reason = "Taking profits on contrarian buys."; holdings = 90; cash = 11500
                elif aid == "llm_raj":
                    action = "hold"; reason = "Relieved the crash stopped. Standing aside."; holdings = 20; cash = 13100
                elif aid == "llm_influencer":
                    action = "buy"; reason = "Dip buyers are here. SIM is back!"; holdings = 90; cash = 9500
                elif aid == "llm_whale":
                    action = "buy"; reason = "Adding size to oversold levels."; holdings = 1100; cash = 88000
                elif aid == "llm_mm":
                    action = "make"; reason = "Capturing premium spread in recovery."; holdings = 100; cash = 17500
            
            pvalue = cash + holdings * price
            pnl = pvalue - (10000 + 100 * 100 if aid != "llm_mm" and aid != "llm_whale" else 15000 + 100 * 100 if aid == "llm_mm" else 100000 + 1000 * 100)
            
            agents[aid] = {
                "name": name,
                "cash": cash,
                "holdings": holdings,
                "portfolio_value": pvalue,
                "pnl": pnl,
                "last_reasoning": reason
            }
            decisions[aid] = action
            
        logs.append({
            "round": r,
            "current_price": price,
            "best_bid": price - 0.5,
            "best_ask": price + 0.5,
            "total_trades": r * 3,
            "round_trades_count": 3,
            "orders_submitted_count": 8,
            "news": news,
            "decisions": decisions,
            "agents": agents
        })
        
    with open(os.path.join("backend", "data", "saved_runs", "flash_crash_and_recovery.json"), "w") as f:
        json.dump({"prices": prices, "logs": logs}, f, indent=2)

def generate_earnings_surge():
    prices = [100.0]
    logs = []
    
    for r in range(1, 16):
        price = 100.0 + r * 4.0
        prices.append(price)
        
        news = []
        if r == 1:
            news = [{"headline": "SIM Announces Blockbuster Earnings Q2 Outlook", "sentiment": "bullish"}]
        elif r == 8:
            news = [{"headline": "SIM Upgraded to Strong Buy at Goldman Sachs", "sentiment": "bullish"}]
        elif r == 14:
            news = [{"headline": "SIM Secures Exclusive Patent for Superconducting Polymers", "sentiment": "bullish"}]
            
        decisions = {}
        agents = {}
        
        for aid, name in [
            ("llm_mike", "Momentum Mike"), ("llm_priya", "Contrarian Priya"),
            ("llm_raj", "Panic Raj"), ("llm_influencer", "Influencer Bot"),
            ("llm_mm", "Market Maker Max"), ("llm_whale", "Whale Fund"),
            ("noise_1", "Noise Trader 1"), ("noise_2", "Noise Trader 2")
        ]:
            action = "buy"
            reason = "Pumping on stellar growth prospects."
            cash = 5000
            holdings = 150
            
            if aid == "llm_priya":
                action = "sell"; reason = "Overvalued. Hard contrarian sell."; cash = 18000; holdings = 30
            elif aid == "llm_mm":
                action = "make"; reason = "Providing liquidity against buying tidal wave."; cash = 22000; holdings = 50
                
            pvalue = cash + holdings * price
            pnl = pvalue - (10000 + 100 * 100 if aid != "llm_mm" and aid != "llm_whale" else 15000 + 100 * 100 if aid == "llm_mm" else 100000 + 1000 * 100)
            
            agents[aid] = {
                "name": name,
                "cash": cash,
                "holdings": holdings,
                "portfolio_value": pvalue,
                "pnl": pnl,
                "last_reasoning": reason
            }
            decisions[aid] = action
            
        logs.append({
            "round": r,
            "current_price": price,
            "best_bid": price - 0.5,
            "best_ask": price + 0.5,
            "total_trades": r * 4,
            "round_trades_count": 4,
            "orders_submitted_count": 10,
            "news": news,
            "decisions": decisions,
            "agents": agents
        })
        
    with open(os.path.join("backend", "data", "saved_runs", "earnings_surge.json"), "w") as f:
        json.dump({"prices": prices, "logs": logs}, f, indent=2)

if __name__ == "__main__":
    generate_flash_crash()
    generate_earnings_surge()
    print("Mock runs created successfully!")
