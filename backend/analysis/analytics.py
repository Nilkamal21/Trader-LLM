import numpy as np
from typing import List, Dict, Any

def calculate_analytics(logs: List[Dict[str, Any]], price_series: List[float]) -> Dict[str, Any]:
    """
    Computes post-run analytics from simulation logs and price history.
    """
    if not logs or len(price_series) < 2:
        return {
            "avg_herding": 0.0,
            "herding_series": [],
            "news_volatility": {
                "before": 0.0,
                "after": 0.0,
                "ratio": 1.0,
                "events_count": 0
            },
            "drawdown": {
                "max_drawdown_pct": 0.0,
                "peak_price": 100.0,
                "trough_price": 100.0,
                "recovery_rounds": 0,
                "status": "No drawdown detected",
                "peak_round": 0,
                "trough_round": 0
            }
        }

    # 1. HERDING METRIC CALCULATION
    # H_t = |Buyers - Sellers| / (Buyers + Sellers)
    herding_series = []
    for log in logs:
        decisions = log.get("decisions", {})
        buyers = 0
        sellers = 0
        for agent_id, action in decisions.items():
            if action == "buy":
                buyers += 1
            elif action == "sell":
                sellers += 1
        
        total_active = buyers + sellers
        if total_active > 0:
            h_t = abs(buyers - sellers) / total_active
        else:
            h_t = 0.0
        herding_series.append(h_t)
        
    avg_herding = float(np.mean(herding_series)) if herding_series else 0.0

    # 2. VOLATILITY AROUND NEWS EVENTS
    # Find all rounds containing news
    news_rounds = []
    for i, log in enumerate(logs):
        news = log.get("news", [])
        if news and len(news) > 0:
            r = log.get("round", i)
            news_rounds.append(r)

    # Let's compute standard deviation of returns in a window of W = 4 rounds
    W = 4
    before_vols = []
    after_vols = []
    
    def get_window_return_vol(start_idx: int, end_idx: int) -> float:
        start_idx = max(0, start_idx)
        end_idx = min(len(price_series), end_idx)
        if end_idx - start_idx < 2:
            return 0.0
        prices = price_series[start_idx:end_idx]
        returns = []
        for j in range(1, len(prices)):
            if prices[j-1] != 0:
                returns.append((prices[j] - prices[j-1]) / prices[j-1])
            else:
                returns.append(0.0)
        if len(returns) < 2:
            return 0.0
        return float(np.std(returns))

    for r in news_rounds:
        idx = r
        if idx >= len(price_series):
            idx = len(price_series) - 1
            
        vol_before = get_window_return_vol(idx - W, idx)
        vol_after = get_window_return_vol(idx, idx + W + 1)
        
        before_vols.append(vol_before)
        after_vols.append(vol_after)

    avg_vol_before = float(np.mean(before_vols)) if before_vols else 0.0
    avg_vol_after = float(np.mean(after_vols)) if after_vols else 0.0
    ratio = avg_vol_after / avg_vol_before if avg_vol_before > 0 else 1.0

    # 3. CRASH / RECOVERY ANALYSIS
    max_dd = 0.0
    peak_val = price_series[0]
    peak_idx = 0
    trough_val = price_series[0]
    trough_idx = 0
    
    current_peak_val = price_series[0]
    current_peak_idx = 0
    
    for idx, price in enumerate(price_series):
        if price > current_peak_val:
            current_peak_val = price
            current_peak_idx = idx
        else:
            dd = (current_peak_val - price) / current_peak_val if current_peak_val > 0 else 0.0
            if dd > max_dd:
                max_dd = dd
                peak_val = current_peak_val
                peak_idx = current_peak_idx
                trough_val = price
                trough_idx = idx

    # Check recovery starting from trough_idx
    recovery_rounds = -1
    recovered = False
    for idx in range(trough_idx + 1, len(price_series)):
        if price_series[idx] >= peak_val:
            recovery_rounds = idx - peak_idx
            recovered = True
            break
            
    if max_dd > 0.0:
        if recovered:
            status = f"Recovered in {recovery_rounds} rounds"
        else:
            status = "Has not recovered yet"
            recovery_rounds = len(price_series) - 1 - peak_idx
    else:
        status = "No drawdown detected"
        recovery_rounds = 0

    return {
        "avg_herding": avg_herding,
        "herding_series": herding_series,
        "news_volatility": {
            "before": avg_vol_before,
            "after": avg_vol_after,
            "ratio": ratio,
            "events_count": len(news_rounds)
        },
        "drawdown": {
            "max_drawdown_pct": float(max_dd * 100.0),
            "peak_price": float(peak_val),
            "trough_price": float(trough_val),
            "recovery_rounds": recovery_rounds,
            "status": status,
            "peak_round": int(peak_idx),
            "trough_round": int(trough_idx)
        }
    }
