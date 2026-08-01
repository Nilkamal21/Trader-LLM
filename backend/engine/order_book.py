from typing import List, Tuple
from backend.engine.order import Order, Trade

class OrderBook:
    def __init__(self, ticker: str):
        """
        Initializes an OrderBook for a specific stock ticker.
        """
        self.ticker = ticker
        self.bids: List[Order] = []  # Buy orders: sorted descending by price, then ascending by timestamp
        self.asks: List[Order] = []  # Sell orders: sorted ascending by price, then ascending by timestamp

    def add_order(self, order: Order) -> List[Trade]:
        """
        Adds a new order to the book and attempts to match it against existing orders.
        Returns a list of Trade objects generated.
        """
        if order.ticker != self.ticker:
            raise ValueError(f"Order ticker '{order.ticker}' does not match book ticker '{self.ticker}'")
        
        trades: List[Trade] = []
        
        if order.side == 'buy':
            trades = self._match_buy_order(order)
        elif order.side == 'sell':
            trades = self._match_sell_order(order)
            
        return trades

    def _match_buy_order(self, buy_order: Order) -> List[Trade]:
        trades: List[Trade] = []
        
        while self.asks and buy_order.remaining_quantity > 0:
            best_ask = self.asks[0]
            
            # Check if matching condition is met: Buy price >= Sell price
            if buy_order.price >= best_ask.price:
                # The execution price is the maker's price (the order already in the book)
                execution_price = best_ask.price
                match_qty = min(buy_order.remaining_quantity, best_ask.remaining_quantity)
                
                # Execute the fill
                buy_order.fill(match_qty)
                best_ask.fill(match_qty)
                
                # Create the Trade object
                trade = Trade(
                    buyer_id=buy_order.agent_id,
                    seller_id=best_ask.agent_id,
                    ticker=self.ticker,
                    price=execution_price,
                    quantity=match_qty,
                    timestamp=buy_order.timestamp  # use incoming order's timestamp for the trade
                )
                trades.append(trade)
                
                # Remove filled ask
                if best_ask.is_filled():
                    self.asks.pop(0)
            else:
                break
                
        # If the order is not completely filled, add the remainder to the bids book
        if buy_order.remaining_quantity > 0:
            self.bids.append(buy_order)
            # Sort: highest price first (-x.price), then oldest timestamp first (x.timestamp)
            self.bids.sort(key=lambda x: (-x.price, x.timestamp))
            
        return trades

    def _match_sell_order(self, sell_order: Order) -> List[Trade]:
        trades: List[Trade] = []
        
        while self.bids and sell_order.remaining_quantity > 0:
            best_bid = self.bids[0]
            
            # Check if matching condition is met: Sell price <= Buy price
            if sell_order.price <= best_bid.price:
                # The execution price is the maker's price (the order already in the book)
                execution_price = best_bid.price
                match_qty = min(sell_order.remaining_quantity, best_bid.remaining_quantity)
                
                # Execute the fill
                sell_order.fill(match_qty)
                best_bid.fill(match_qty)
                
                # Create the Trade object
                trade = Trade(
                    buyer_id=best_bid.agent_id,
                    seller_id=sell_order.agent_id,
                    ticker=self.ticker,
                    price=execution_price,
                    quantity=match_qty,
                    timestamp=sell_order.timestamp
                )
                trades.append(trade)
                
                # Remove filled bid
                if best_bid.is_filled():
                    self.bids.pop(0)
            else:
                break
                
        # If the order is not completely filled, add the remainder to the asks book
        if sell_order.remaining_quantity > 0:
            self.asks.append(sell_order)
            # Sort: lowest price first (x.price), then oldest timestamp first (x.timestamp)
            self.asks.sort(key=lambda x: (x.price, x.timestamp))
            
        return trades

    def cancel_order(self, order_id: str) -> bool:
        """
        Cancels an order by ID. Returns True if order was found and removed, otherwise False.
        """
        for i, order in enumerate(self.bids):
            if order.order_id == order_id:
                self.bids.pop(i)
                return True
        for i, order in enumerate(self.asks):
            if order.order_id == order_id:
                self.asks.pop(i)
                return True
        return False

    def get_spread(self) -> Tuple[float, float]:
        """
        Returns (best_bid, best_ask). If empty, returns (None, None).
        """
        best_bid = self.bids[0].price if self.bids else None
        best_ask = self.asks[0].price if self.asks else None
        return best_bid, best_ask

    def get_depth(self) -> Tuple[List[Tuple[float, int]], List[Tuple[float, int]]]:
        """
        Returns aggregated depth levels for (bids, asks) as [(price, quantity), ...].
        Useful for visualization.
        """
        bid_depth = {}
        for order in self.bids:
            bid_depth[order.price] = bid_depth.get(order.price, 0) + order.remaining_quantity
            
        ask_depth = {}
        for order in self.asks:
            ask_depth[order.price] = ask_depth.get(order.price, 0) + order.remaining_quantity
            
        sorted_bids = sorted(bid_depth.items(), key=lambda x: -x[0])
        sorted_asks = sorted(ask_depth.items(), key=lambda x: x[0])
        
        return sorted_bids, sorted_asks
