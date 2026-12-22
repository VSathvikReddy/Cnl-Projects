import time
import json
import subprocess
from config import CONTAINER_NAME,SANDBOX_DIR,TIME_LIMIT, COMODITIES

EVALE_FILE = "dock_navigator.py"

class TraderManager():

    def __init__(self, name: str, start_cash: int, start_assets: dict[str, int]):
        self.name = name
        self.cash = start_cash
        self.assets = start_assets

    def run_trader(self):
        print(f"\n=== Running {self.name} ===")
        start = time.perf_counter()

        try:
            payload = {"name": self.name,"cash": self.cash,"assets": self.assets,}
            result = subprocess.run(
                [
                    "docker", "exec",
                    CONTAINER_NAME,
                    "python3", f"/app/{SANDBOX_DIR}/{EVALE_FILE}"
                ],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                timeout=TIME_LIMIT,
            )

            exec_time = time.perf_counter() - start
            if result.returncode != 0:
                raise RuntimeError(result.stderr)

            actions = json.loads(result.stdout)
            print("Actions returned:", actions)
            print(f"Execution time: {exec_time:.4f}s")

            return actions

        except subprocess.TimeoutExpired:
            print("Status: TIMEOUT")
            return {}

        except Exception as e:
            print("Error:", e)
            return {}


    def validate(self, asset, order) -> bool:
        if asset not in COMODITIES:
            print(f"Ignoring invalid asset: {asset}")
            return False

        if not (isinstance(order, list) and len(order) == 2):
            print(f"Ignoring invalid order format for asset: {asset} {order}")
            return False

        qty, price = order

        if not isinstance(qty, int) or qty == 0:
            return False

        if not isinstance(price, int) or price <= 0:
            print(f"Ignoring invalid price for asset: {asset} {price}")
            return False
        return True

    def make_order(self, actions: dict[str,list[int,int]]) -> dict[str, dict[str, int]]:
        """
        Creates the buy and sell orders after validating them, and removes the cash and assets appropriately
        Returns:
        {
            "buy": {
                "ASSET": {"name": str, "qty": int, "price": int}
            },
            "sell": {
                "ASSET": {"name": str, "qty": int, "price": int}
            }
        }
        """
        if not isinstance(actions, dict):
            return {}

        buy = {}
        sell = {}

        for asset, order in actions.items():


            if(self.validate(asset, order) == False):
                continue
            qty, price = order

            
            if qty > 0: # BUY
                if(qty*price > self.cash):
                    print(f"Ignoring buy order exceeding cash for asset: {asset} {qty} @ {price}")
                    continue
                else:
                    self.cash -= qty * price
                    buy[asset] = {"name": self.name, "qty": qty, "price": price}

            else:   #Sell
                owned = self.assets.get(asset, 0)
                if(owned < abs(qty)):
                    print(f"Ignoring sell order exceeding owned for asset: {asset} {qty} @ {price}")
                    continue
                else:
                    self.assets[asset] = owned + qty  # qty is negative

                    sell[asset] = {"name": self.name, "qty": abs(qty), "price": price}
        return {"buy": buy, "sell": sell}

        def left_orders(self,buy,sell):
            for asset, order in buy.items():
                qty = order["qty"]
                price = order["price"]
                self.cash += qty * price

            for asset, order in sell.items():
                qty = order["qty"]
                price = order["price"]
                self.assets[asset] = self.assets.get(asset, 0) + qty
        