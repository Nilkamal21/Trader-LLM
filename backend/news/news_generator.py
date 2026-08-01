import os
import json
import random
import time
import requests
from dotenv import load_dotenv

load_dotenv()

class NewsItem:
    def __init__(self, headline: str, sentiment: str, impact_score: float, ticker: str, timestamp: float = None):
        """
        Represents a news article or market event.
        
        :param headline: Title of the news event
        :param sentiment: 'bullish' | 'bearish' | 'neutral'
        :param impact_score: Severity index from -1.0 (devastating) to +1.0 (extremely positive)
        :param ticker: Stock ticker affected
        """
        self.headline = headline
        self.sentiment = sentiment.lower()
        if self.sentiment not in ('bullish', 'bearish', 'neutral'):
            raise ValueError("Sentiment must be 'bullish', 'bearish', or 'neutral'")
        self.impact_score = float(impact_score)
        self.ticker = ticker
        self.timestamp = timestamp if timestamp is not None else time.time()

    def to_dict(self) -> dict:
        return {
            "headline": self.headline,
            "sentiment": self.sentiment,
            "impact_score": self.impact_score,
            "ticker": self.ticker,
            "timestamp": self.timestamp
        }

    def __repr__(self):
        return f"[{self.sentiment.upper()}] {self.headline} (Impact: {self.impact_score:+.2f})"


class NewsGenerator:
    def __init__(self, ticker: str):
        self.ticker = ticker
        
        # Load API configs
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        
        # Static fallback templates in case the LLM is rate-limited or unconfigured
        self.bullish_templates = [
            "Company beats Q2 earnings estimates by 22% due to explosive international growth.",
            "Company announces strategic partnership with tech giant to deploy advanced AI models.",
            "Top Wall Street analyst upgrades stock to Strong Buy, citing solid cash flow.",
            "Company launches next-generation hardware; pre-orders exceed expectations by 150%.",
            "Board of Directors authorizes a surprise $10 Billion share buyback program.",
            "Acquisition of main competitor approved by antitrust regulators, expanding market share."
        ]
        
        self.bearish_templates = [
            "CEO announces unexpected resignation, sparking succession concerns.",
            "Class-action lawsuit filed accusing company of faulty security practices and data breaches.",
            "Earnings report misses revenue estimates; company lowers guidance for next two quarters.",
            "Supply chain bottleneck forces production shutdown at company's primary assembly plant.",
            "Short-seller firm releases a scathing report accusing company of inflating sales volumes.",
            "Government regulatory body launches investigation into company's environmental compliance."
        ]
        
        self.neutral_templates = [
            "Company announces annual shareholder meeting will be held virtually next month.",
            "Company releases its corporate governance and ESG sustainability report for the fiscal year.",
            "New Chief Sustainability Officer appointed to oversee transition to net-zero logistics.",
            "Company relocates regional European headquarters to Dublin for consolidation.",
            "Routine patent filings completed for several incremental software upgrades."
        ]

    def generate_news(self, current_price: float = 100.0) -> NewsItem:
        """
        Generates a synthetic financial news item. Attempts to use LLM for variety;
        falls back to static templates if API key is missing or calls fail.
        """
        # Trigger template fallback if no valid key is configured
        if not self.api_key or self.api_key.startswith("YOUR_") or self.api_key.strip() == "":
            return self._generate_template_news()

        prompt = f"""
You are a financial news journalist reporting on the synthetic stock ticker '{self.ticker}'.
The current trading price of '{self.ticker}' is ${current_price:.2f}.

Generate a highly realistic, breaking financial news headline about this company or the macro environment affecting it.
The story can be positive (bullish), negative (bearish), or neutral.

You must respond ONLY with a JSON object in this exact schema. Do not add any text before or after the JSON:
{{
    "headline": "A concise, realistic financial news headline.",
    "sentiment": "bullish" | "bearish" | "neutral",
    "impact_score": float
}}
Constraint:
- The impact_score must be a float between -1.0 (devastating negative impact) and +1.0 (extremely positive impact).
- Keep neutral sentiment impact_score close to 0.0 (between -0.1 and 0.1).
"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a professional financial journalist generating realistic market news headlines."},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.7
        }

        try:
            # Staggered timeout to prevent hang
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=8)
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                news_data = json.loads(content)
                
                headline = news_data.get("headline", "")
                sentiment = news_data.get("sentiment", "neutral").lower()
                impact = float(news_data.get("impact_score", 0.0))
                
                # Sanitize
                if sentiment not in ('bullish', 'bearish', 'neutral'):
                    sentiment = 'neutral'
                impact = max(-1.0, min(1.0, impact))
                
                if headline:
                    return NewsItem(headline, sentiment, impact, self.ticker)
            else:
                print(f"[News Generator] Groq API returned status {response.status_code}. Falling back to template news.")
        except Exception as e:
            print(f"[News Generator] Error calling Groq for news: {e}. Falling back to template news.")
            
        return self._generate_template_news()

    def _generate_template_news(self, force_sentiment: str = None) -> NewsItem:
        """
        Internal template fallback.
        """
        sentiment = force_sentiment.lower() if force_sentiment else random.choice(['bullish', 'bearish', 'neutral'])
        
        if sentiment == 'bullish':
            headline = random.choice(self.bullish_templates)
            impact = random.uniform(0.3, 0.8)
        elif sentiment == 'bearish':
            headline = random.choice(self.bearish_templates)
            impact = random.uniform(-0.8, -0.3)
        else:
            headline = random.choice(self.neutral_templates)
            impact = random.uniform(-0.1, 0.1)
            
        return NewsItem(
            headline=headline,
            sentiment=sentiment,
            impact_score=impact,
            ticker=self.ticker
        )
