import os
from trader_manager import TraderManager
from config import COMODITIES, SUBMISSIONS_DIR, START_CASH

class Market:
    def __init__(self,start_cash):
        self.start_cash = start_cash
        self.start_assets = {asset:0 for asset in COMODITIES}

        self.live_traders: dict[str, TraderManager] = {}

    def load_strategies(self):
        """
        Scan submissions folder and load any new traders.
        """

        if not os.path.isdir(SUBMISSIONS_DIR):
            print("Submissions directory not found")
            return

        for name in os.listdir(SUBMISSIONS_DIR):
            trader_dir = os.path.join(SUBMISSIONS_DIR, name)
            strategy_file = os.path.join(trader_dir, "strategy.py")

            # must be a directory
            if not os.path.isdir(trader_dir):
                continue

            # must contain strategy.py
            if not os.path.isfile(strategy_file):
                continue

            # already loaded
            if name in self.live_traders:
                continue

            print(f"Loading trader: {name}")

            trader = TraderManager(
                name=name,
                start_cash=self.start_cash,
                start_assets=self.start_assets.copy()
            )
            self.live_traders[name] = trader

    def get_all_orders(self):
        """
        Run one tick of the market.
        """

        print("\n=== Market Tick ===")

        for trader in self.live_traders.values():
            actions = trader.run_trader()
            orders = trader.make_order(actions)

            print(f"Placing Orders for {trader.name}:")
            print("  Buy:", orders.get("buy", {}))
            print("  Sell:", orders.get("sell", {}))


