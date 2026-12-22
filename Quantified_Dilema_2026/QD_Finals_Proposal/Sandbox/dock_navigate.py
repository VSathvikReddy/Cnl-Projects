import sys
import json
import importlib.util
from trader_base import TraderBase

def parse_inputs() -> tuple[int, dict[str, int], str]:
    data = json.load(sys.stdin)
    return data["cash"], data["assets"], data["name"]

def load_strategy(name: str) -> TraderBase:
    STRATEGY_PATH = f"/app/Submissions/{name}/strategy.py"

    spec = importlib.util.spec_from_file_location(
        "user_strategy",
        STRATEGY_PATH
    )

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    trader_cls = None

    for obj in module.__dict__.values():
        if isinstance(obj, type) and issubclass(obj, TraderBase) and obj is not TraderBase:
            trader_cls = obj
            break

    if trader_cls is None:
        raise RuntimeError("No TraderBase subclass found")

    return trader_cls()

def main():

    cash, asset, name = parse_inputs()

    trader = load_strategy(name)

    actions = trader.make_trade(asset,cash)
    print(json.dumps(actions))

if __name__ == "__main__":
    main()




