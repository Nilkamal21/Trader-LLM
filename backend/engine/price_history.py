from typing import List, Dict, Any
from backend.engine.order import Trade

class PriceHistory:
    def __init__(self, ticker: str, initial_price: float = 100.0):
        """
        Tracks executed trades and price changes for a specific stock ticker.
        """
        self.ticker = ticker
        self.initial_price = initial_price
        self.current_price = initial_price
        self.trades: List[Trade] = []

    def record_trade(self, trade: Trade):
        """
        Records an executed trade and updates the current price.
        """
        if trade.ticker != self.ticker:
            raise ValueError(f"Trade ticker '{trade.ticker}' does not match price history ticker '{self.ticker}'")
        self.trades.append(trade)
        self.current_price = trade.price

    def record_trades(self, trades: List[Trade]):
        """
        Helper to record multiple trades at once.
        """
        for trade in trades:
            self.record_trade(trade)

    def get_history(self) -> List[Dict[str, Any]]:
        """
        Returns the trade history as a list of dictionaries.
        """
        return [trade.to_dict() for trade in self.trades]

    def get_price_series(self) -> List[float]:
        """
        Returns raw price history starting from the initial price.
        """
        if not self.trades:
            return [self.initial_price]
        return [self.initial_price] + [trade.price for trade in self.trades]

    def get_timestamp_series(self) -> List[float]:
        """
        Returns timestamps for the price history series.
        """
        if not self.trades:
            return [0.0]
        # Start series just before the first trade's timestamp
        start_time = self.trades[0].timestamp - 1.0
        return [start_time] + [trade.timestamp for trade in self.trades]

    def get_ohlc(self, interval_seconds: float = 1.0) -> List[Dict[str, Any]]:
        """
        Groups trades into OHLC (Open, High, Low, Close) candles.
        Useful for building a candlestick chart.
        """
        if not self.trades:
            return []

        # Sort trades by timestamp just in case
        sorted_trades = sorted(self.trades, key=lambda x: x.timestamp)
        start_time = sorted_trades[0].timestamp
        
        candles = []
        current_candle = None
        candle_start = start_time

        for trade in sorted_trades:
            # Check if trade belongs to the current candle interval
            if current_candle is None or trade.timestamp >= candle_start + interval_seconds:
                # Store the completed candle
                if current_candle is not None:
                    candles.append(current_candle)
                
                # Align candle_start to the interval boundary containing the trade
                elapsed = int((trade.timestamp - start_time) / interval_seconds)
                candle_start = start_time + (elapsed * interval_seconds)
                
                # Start new candle
                current_candle = {
                    "time": candle_start,
                    "open": trade.price,
                    "high": trade.price,
                    "low": trade.price,
                    "close": trade.price,
                    "volume": trade.quantity
                }
            else:
                # Update current candle
                current_candle["high"] = max(current_candle["high"], trade.price)
                current_candle["low"] = min(current_candle["low"], trade.price)
                current_candle["close"] = trade.price
                current_candle["volume"] += trade.quantity

        if current_candle is not None:
            candles.append(current_candle)

        return candles
