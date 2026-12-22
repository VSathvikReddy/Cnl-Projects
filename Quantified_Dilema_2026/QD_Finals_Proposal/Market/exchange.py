from collections import defaultdict

class Exchange:
    def __init__(self):
        # asset → list[(trader, qty, price)]
        self.buy_book = defaultdict(list)
        self.sell_book = defaultdict(list)

    def submit(self, trader, orders):
        for asset, (qty, price) in orders.get("buy", {}).items():
            self.buy_book[asset].append([trader, qty, price])

        for asset, (qty, price) in orders.get("sell", {}).items():
            self.sell_book[asset].append([trader, -qty, price])

    def match(self):
        for asset in self.buy_book:
            buys = sorted(self.buy_book[asset], key=lambda x: -x[2])
            sells = sorted(self.sell_book[asset], key=lambda x: x[2])

            i = j = 0
            while i < len(buys) and j < len(sells):
                buyer, bqty, bprice = buys[i]
                seller, sqty, sprice = sells[j]

                if bprice < sprice:
                    break  # no more matches

                traded = min(bqty, sqty)
                cost = traded * sprice

                buyer.cash -= cost
                buyer.assets[asset] += traded

                seller.cash += cost
                seller.assets[asset] -= traded

                buys[i][1] -= traded
                sells[j][1] -= traded

                if buys[i][1] == 0:
                    i += 1
                if sells[j][1] == 0:
                    j += 1

        self.buy_book.clear()
        self.sell_book.clear()
