import os
import json
import requests
from dotenv import load_dotenv
from backend.agents.base_agent import BaseAgent
from backend.engine.order import Order

load_dotenv()

class BaseLLMAgent(BaseAgent):
    def __init__(self, agent_id: str, name: str, personality_prompt: str, initial_cash: float = 10000.0, initial_holdings: int = 100):
        """
        Extends BaseAgent to handle API calls to Groq, constructing prompts,
        and parsing structured JSON responses.
        
        :param personality_prompt: The system prompt defining the agent's behavior and risk profile.
        """
        super().__init__(agent_id, name, initial_cash, initial_holdings)
        self.personality_prompt = personality_prompt
        
        # Load credentials
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.decision_memory = []

    def act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        # Reload key dynamically in case it was written to .env during the session
        self.api_key = os.getenv("GROQ_API_KEY")
        
        # If API key is missing or is the placeholder, trigger mock fallback
        if not self.api_key or self.api_key.startswith("YOUR_") or self.api_key.strip() == "":
            return self._mock_act(ticker, current_price, price_history_list, order_book, recent_news)

        # Get order book spread
        best_bid, best_ask = order_book.get_spread()
        
        # We only pass a rolling window of recent prices to save tokens and prevent overload
        recent_history = price_history_list[-10:] if len(price_history_list) >= 10 else price_history_list

        # Format memory strings
        past_decisions_str = ""
        if self.decision_memory:
            past_decisions_str = "Your recent decisions and reasoning (last 5 rounds):\n"
            for dec in self.decision_memory[-5:]:
                past_decisions_str += f"- Round {dec['round']}: Action={dec['action'].upper()}, Qty={dec['qty']}, Price=${dec['price']:.2f}. Reasoning: {dec['reasoning']}\n"
        else:
            past_decisions_str = "No recent decisions recorded yet.\n"

        past_trades_str = ""
        if self.trade_history:
            past_trades_str = "Your actual executed trades (last 5):\n"
            for t in self.trade_history[-5:]:
                past_trades_str += f"- Executed: {t['side'].upper()} {t['quantity']} shares at ${t['price']:.2f} (Total Value: ${t['total_value']:.2f})\n"
        else:
            past_trades_str = "No actual trades executed yet.\n"

        pnl = self.get_portfolio_value(current_price) - self.starting_portfolio_value

        # Format recent news strings
        recent_news_str = ""
        if recent_news:
            recent_news_str = "Recent Breaking News Events:\n"
            for news in recent_news:
                recent_news_str += f"- [{news.sentiment.upper()}] {news.headline}\n"
        else:
            recent_news_str = "No recent breaking news events.\n"

        # Construct the user prompt with the market, portfolio, memory, and news states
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
{past_trades_str}

Market News:
{recent_news_str}

Based on your unique trading personality, market news, and current portfolio, formulate a decision.
Maintain consistency with your previous reasoning and strategy!
You must respect the following capital rules:
1. If you choose to 'buy', the total transaction value (quantity * price) MUST NOT exceed your available cash (${self.cash:.2f}).
2. If you choose to 'sell', the quantity MUST NOT exceed your current stock holdings ({self.holdings} shares).
3. If you decide to 'hold', set price = 0.0 and quantity = 0.

You must respond ONLY with a JSON object in this exact schema. Do not add any text before or after the JSON:
{{
    "action": "buy" | "sell" | "hold",
    "quantity": integer,
    "price": float,
    "reasoning": "A concise explanation of your decision according to your trading persona, the latest news, and your memory."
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
            "temperature": 0.3  # relatively low temperature for consistent JSON and behavior
        }

        # Call API with exponential backoff for 429 errors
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

        # Process the response if successful, otherwise fallback to mock
        if response is None or response.status_code != 200:
            print(f"[{self.name}] Groq API unavailable or rate-limited. Falling back to MOCK decision.")
            return self._mock_act(ticker, current_price, price_history_list, order_book, recent_news)

        try:
            response_data = response.json()
            content_str = response_data['choices'][0]['message']['content'].strip()
            
            # Parse response
            decision = json.loads(content_str)
            
            action = decision.get("action", "hold").lower()
            qty = int(decision.get("quantity", 0))
            price = float(decision.get("price", 0.0))
            reasoning = decision.get("reasoning", "")
            
            print(f"[{self.name}] Action: {action.upper()} | Qty: {qty} | Price: ${price:.2f}")
            print(f"[{self.name}] Reasoning: {reasoning}")
            
            # Record in decision memory
            self.decision_memory.append({
                "round": len(self.decision_memory) + 1,
                "action": action,
                "qty": qty,
                "price": price,
                "reasoning": reasoning
            })
            
            # Sanity and safety checks
            if action not in ('buy', 'sell') or qty <= 0 or price <= 0:
                return []
                
            price = round(price, 2)
            
            if action == 'buy':
                cost = price * qty
                if cost > self.cash:
                    qty = int(self.cash // price)
                    if qty <= 0:
                        print(f"[{self.name}] Buy scaled down to 0 due to insufficient cash.")
                        return []
                    print(f"[{self.name}] Cash limit hit. Scaling down buy to {qty} shares.")
                return [Order(self.agent_id, ticker, 'buy', price, qty)]
                
            elif action == 'sell':
                if qty > self.holdings:
                    qty = self.holdings
                    if qty <= 0:
                        print(f"[{self.name}] Sell scaled down to 0 due to empty holdings.")
                        return []
                    print(f"[{self.name}] Holdings limit hit. Scaling down sell to {qty} shares.")
                return [Order(self.agent_id, ticker, 'sell', price, qty)]

        except json.JSONDecodeError:
            print(f"[{self.name}] Error: Failed to decode LLM response as JSON. Content: {content_str}")
        except Exception as e:
            print(f"[{self.name}] Error processing decision: {e}")
            
        return []

    def _mock_act(self, ticker: str, current_price: float, price_history_list: list, order_book, recent_news: list = None) -> list:
        import random
        best_bid, best_ask = order_book.get_spread()
        action = "hold"
        qty = 0
        price = current_price
        reasoning = ""
        
        # Check if there is any active news
        latest_news = recent_news[-1] if recent_news else None
        
        name_lower = self.name.lower()
        if "mike" in name_lower or "momentum" in name_lower:
            # Momentum Mike follows the trend, but news can reinforce it
            if latest_news and latest_news.sentiment == 'bullish':
                action = "buy"
                qty = 6
                price = best_ask + 0.10 if best_ask is not None else current_price * 1.01
                reasoning = f"Bullish news released: '{latest_news.headline}'. Buying to catch the positive drift."
            elif latest_news and latest_news.sentiment == 'bearish':
                action = "sell"
                qty = 6
                price = best_bid - 0.10 if best_bid is not None else current_price * 0.99
                reasoning = f"Bearish news released: '{latest_news.headline}'. Selling immediately to minimize losses."
            elif len(price_history_list) >= 2 and price_history_list[-1] > price_history_list[-2]:
                action = "buy"
                qty = 5
                price = best_ask + 0.10 if best_ask is not None else current_price * 1.01
                reasoning = "I see the price went up. Momentum is bullish! Buying."
            elif len(price_history_list) >= 2 and price_history_list[-1] < price_history_list[-2]:
                action = "sell"
                qty = 5
                price = best_bid - 0.10 if best_bid is not None else current_price * 0.99
                reasoning = "The price is dropping, trend is downwards. Selling to cut losses."
                
        elif "priya" in name_lower or "contrarian" in name_lower:
            # Contrarian Priya trades opposite to news or price surges
            if latest_news and latest_news.sentiment == 'bearish':
                action = "buy"
                qty = 8
                price = best_ask + 0.10 if best_ask is not None else current_price * 1.01
                reasoning = f"Bad news published: '{latest_news.headline}'. This is a temporary overreaction; buying the bargain dip."
            elif latest_news and latest_news.sentiment == 'bullish':
                action = "sell"
                qty = 8
                price = best_bid - 0.10 if best_bid is not None else current_price * 0.99
                reasoning = f"Good news published: '{latest_news.headline}'. Market is overly hyped; selling at a premium."
            elif len(price_history_list) >= 5:
                sma = sum(price_history_list[-5:]) / 5
                if current_price < sma * 0.99:
                    action = "buy"
                    qty = 5
                    price = best_ask + 0.10 if best_ask is not None else current_price * 1.01
                    reasoning = f"Price is ${current_price:.2f}, below average of ${sma:.2f}. Dip buying!"
                elif current_price > sma * 1.01:
                    action = "sell"
                    qty = 5
                    price = best_bid - 0.10 if best_bid is not None else current_price * 0.99
                    reasoning = f"Price is ${current_price:.2f}, above average of ${sma:.2f}. Profit taking!"
                    
        elif "raj" in name_lower or "panic" in name_lower:
            # Panic Raj overreacts to price moves and news
            if latest_news and latest_news.sentiment == 'bearish':
                action = "sell"
                qty = 15
                price = best_bid - 0.25 if best_bid is not None else current_price * 0.975
                reasoning = f"CRITICAL: Negative news '{latest_news.headline}'! The stock is doomed, panic selling everything!"
            elif latest_news and latest_news.sentiment == 'bullish':
                action = "buy"
                qty = 10
                price = best_ask + 0.20 if best_ask is not None else current_price * 1.02
                reasoning = f"HYPE: Positive news '{latest_news.headline}'! Massive FOMO buying!"
            elif len(price_history_list) >= 2 and price_history_list[-1] < price_history_list[-2]:
                action = "sell"
                qty = 10
                price = best_bid - 0.20 if best_bid is not None else current_price * 0.98
                reasoning = "Price is dropping! Oh no, it's going to zero! Panic selling everything!"
            elif len(price_history_list) >= 2 and price_history_list[-1] > price_history_list[-2]:
                action = "buy"
                qty = 8
                price = best_ask + 0.20 if best_ask is not None else current_price * 1.02
                reasoning = "Price is surging! FOMO! I must buy before I miss out!"
                
        else: # influencer or fallback
            if latest_news and latest_news.sentiment in ('bullish', 'bearish'):
                action = "buy" if latest_news.sentiment == 'bullish' else "sell"
                qty = random.randint(3, 8)
                price = best_ask + 0.05 if action == 'buy' else best_bid - 0.05
                reasoning = f"Pumping/dumping the stock based on social media hype for news: '{latest_news.headline}'."
            else:
                action = random.choice(["buy", "sell", "hold"])
                qty = random.randint(1, 5)
                price = current_price * (1 + random.uniform(-0.01, 0.01))
                reasoning = "Decided to trade based on retail sentiment metrics."

        price = round(price, 2)
        
        # Record in decision memory
        self.decision_memory.append({
            "round": len(self.decision_memory) + 1,
            "action": action,
            "qty": qty,
            "price": price,
            "reasoning": reasoning
        })
        
        if action == 'hold' or qty <= 0:
            return []
            
        print(f"[{self.name}] [MOCK LLM] Action: {action.upper()} | Qty: {qty} | Price: ${price:.2f}")
        print(f"[{self.name}] [MOCK LLM] Reasoning: {reasoning}")
        
        if action == 'buy':
            if price * qty > self.cash:
                qty = int(self.cash // price)
            if qty > 0:
                return [Order(self.agent_id, ticker, 'buy', price, qty)]
        elif action == 'sell':
            if qty > self.holdings:
                qty = self.holdings
            if qty > 0:
                return [Order(self.agent_id, ticker, 'sell', price, qty)]
        return []
