from trader_base import TraderBase

class Trader(TraderBase):
    """
    Marker strategy.
    Does nothing. Always holds.
    """

    def make_trade(self,asset: dict[str, int],cash: int) -> dict[str, list[int,int]]:
        pass
