import os
import json
import requests
from backend.agents.llm_agents.base_llm_agent import BaseLLMAgent
from backend.engine.order import Order

class MarketMakerMax(BaseLLMAgent):
    def __init__(self, agent_id: str, name: str = "Market Maker Max", initial_cash: float = 10000.0, initial_holdings: int = 100):
        """
        Market Maker Max: Liquidity provider.
        Places both Buy and Sell orders near the current price to profit off the spread.
        """
        personality_prompt = (
            "You are Market Maker Max, a liquidity provider on the stock exchange. Your objective "
            "is to profit from the bid-ask spread by quoting both buy and sell prices simultaneously. "
            "You want to remain market-neutral, meaning your stock holdings should remain close to your starting "
            "holdings (100 shares). "
            "Rules: "
            "1. You should normally quote BOTH a buy order and a sell order in the same round. "
            "2. Place your buy price slightly below the current stock price, and your sell price slightly above. "
            "3. If volatility is high (recent prices moving fast), widen your spread (increase the gap between buy and sell prices) to protect yourself. "
            "4. If you have too many shares (>120), lower your buy and sell prices to discourage buying and encourage selling. "
            "5. If you have too few shares (<80), raise your buy and sell prices to encourage buying and discourage selling."
        )
        super().__init__(agent_id, name, personality_prompt, initial_cash, initial_holdings)

    def act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key or self.api_key.startswith("YOUR_") or self.api_key.strip() == "":
            return self._mock_act(ticker, current_price, price_history_list, order_book, recent_news)

        best_bid, best_ask = order_book.get_spread()
        recent_history = price_history_list[-10:] if len(price_history_list) >= 10 else price_history_list

        past_decisions_str = ""
        if self.decision_memory:
            past_decisions_str = "Your recent decisions and thinking (last 5 rounds):\n"
            for dec in self.decision_memory[-5:]:
                past_decisions_str += f"- Round {dec['round']}: Reasoning: {dec['reasoning']}\n"
        else:
            past_decisions_str = "No recent decisions recorded yet.\n"

        pnl = self.get_portfolio_value(current_price) - self.starting_portfolio_value

        user_prompt = f"""
Current Market State:
- Stock Ticker: {ticker}
- Last Trade Price (Current Price): ${current_price:.2f}
- Best Bid (Highest Buyer Offer): {f"${best_bid:.2f}" if best_bid is not None else 'None (Empty Book)'}
- Best Ask (Cheapest Seller Offer): {f"${best_ask:.2f}" if best_ask is not None else 'None (Empty Book)'}
- Recent Price History (Oldest to Newest): {recent_history}

Your Portfolio State:
- Cash Balance: ${self.cash:.2f}
- Stock Holdings: {self.holdings} shares
- Total Portfolio Value: ${self.get_portfolio_value(current_price):.2f}
- Running Net Profit/Loss (PnL): ${pnl:+.2f}

Your Memory:
{past_decisions_str}

As a market maker, formulate your quotes (usually placing one BUY and one SELL order).
You must respect the following capital rules:
1. Total value of buy order (qty * price) MUST NOT exceed your cash balance (${self.cash:.2f}).
2. Total quantity of sell order MUST NOT exceed your stock holdings ({self.holdings} shares).

Respond ONLY with a JSON object in this exact schema. Do not add any text before or after the JSON:
{{
    "orders": [
        {{"action": "buy" | "sell" | "hold", "quantity": integer, "price": float}},
        {{"action": "buy" | "sell" | "hold", "quantity": integer, "price": float}}
    ],
    "reasoning": "A concise explanation of your quoting strategy (e.g. inventory control, widening spread due to volatility)."
}}
"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.personality_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2
        }

        max_retries = 3
        backoff_factor = 2.0
        response = None

        for attempt in range(max_retries):
            try:
                response = requests.post(self.api_url, headers=headers, json=payload, timeout=15)
                if response.status_code == 200:
                    break
                elif response.status_code == 429:
                    import time
                    import random
                    sleep_time = (backoff_factor ** attempt) + random.uniform(0.1, 0.5)
                    print(f"[{self.name}] Rate limit (429) hit. Retrying in {sleep_time:.2f}s (Attempt {attempt+1}/{max_retries})...")
                    time.sleep(sleep_time)
                else:
                    print(f"[{self.name}] Groq API Error: HTTP {response.status_code} - {response.text}")
                    break
            except Exception as e:
                print(f"[{self.name}] Network connection error during API call: {e}")
                import time
                time.sleep(1.0)

        if response is None or response.status_code != 200:
            print(f"[{self.name}] Groq API unavailable or rate-limited. Falling back to MOCK decision.")
            return self._mock_act(ticker, current_price, price_history_list, order_book)

        try:
            response_data = response.json()
            content_str = response_data['choices'][0]['message']['content'].strip()
            decision = json.loads(content_str)
            
            orders_list = decision.get("orders", [])
            reasoning = decision.get("reasoning", "")
            
            print(f"[{self.name}] Reasoning: {reasoning}")
            
            # Record in decision memory
            self.decision_memory.append({
                "round": len(self.decision_memory) + 1,
                "action": "market_making",
                "qty": len(orders_list),
                "price": current_price,
                "reasoning": reasoning
            })

            submitted_orders = []
            for order_item in orders_list:
                action = order_item.get("action", "hold").lower()
                qty = int(order_item.get("quantity", 0))
                price = float(order_item.get("price", 0.0))
                
                if action not in ('buy', 'sell') or qty <= 0 or price <= 0:
                    continue
                    
                price = round(price, 2)
                
                if action == 'buy':
                    cost = price * qty
                    if cost > self.cash:
                        qty = int(self.cash // price)
                    if qty > 0:
                        submitted_orders.append(Order(self.agent_id, ticker, 'buy', price, qty))
                        print(f"[{self.name}] Quote BUY: {qty} @ ${price:.2f}")
                elif action == 'sell':
                    if qty > self.holdings:
                        qty = self.holdings
                    if qty > 0:
                        submitted_orders.append(Order(self.agent_id, ticker, 'sell', price, qty))
                        print(f"[{self.name}] Quote SELL: {qty} @ ${price:.2f}")
                        
            return submitted_orders

        except json.JSONDecodeError:
            print(f"[{self.name}] Error: Failed to decode LLM response as JSON. Content: {content_str}")
        except Exception as e:
            print(f"[{self.name}] Error processing decision: {e}")

        return []
