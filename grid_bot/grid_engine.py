import MetaTrader5 as mt5
import mt5_client as client
import config


class GridEngine:
    def __init__(self):
        self.symbol = config.SYMBOL
        self.step = config.GRID_STEP_PIPS  # pips
        self.lot = config.LOT_SIZE
        self.grid_count = config.GRID_COUNT
        # 记录已开仓的网格层级：key=价格层（整数pips偏移），value=ticket
        self.buy_grid: dict[int, int] = {}   # 多单
        self.sell_grid: dict[int, int] = {}  # 空单
        self.base_price: float = 0.0         # 启动时的基准价格

    def initialize(self):
        _, ask = client.get_bid_ask(self.symbol)
        self.base_price = round(ask, 5)
        print(f"[Grid] 基准价格: {self.base_price}, 网格间距: {self.step} pips")

    def _price_to_level(self, price: float) -> int:
        point = client.get_point(self.symbol)
        pip = point * 10
        return round((price - self.base_price) / pip)

    def _level_to_price(self, level: int) -> float:
        point = client.get_point(self.symbol)
        pip = point * 10
        return round(self.base_price + level * pip, 5)

    def _sync_closed_positions(self):
        """移除已平仓的记录"""
        open_tickets = {p.ticket for p in client.get_positions(self.symbol)}
        self.buy_grid = {k: v for k, v in self.buy_grid.items() if v in open_tickets}
        self.sell_grid = {k: v for k, v in self.sell_grid.items() if v in open_tickets}

    def tick(self):
        bid, ask = client.get_bid_ask(self.symbol)
        self._sync_closed_positions()

        current_level = self._price_to_level((bid + ask) / 2)

        # 在当前价格上下各 grid_count 格内补充挂单
        for lvl in range(current_level - self.grid_count, current_level + self.grid_count + 1):
            # 多单：价格低于当前价的层
            if lvl < current_level and lvl not in self.buy_grid:
                price = self._level_to_price(lvl)
                ticket = client.open_order(
                    self.symbol, mt5.ORDER_TYPE_BUY, self.lot, ask,
                    comment=f"grid_buy_{lvl}"
                )
                if ticket > 0:
                    self.buy_grid[lvl] = ticket
                    print(f"[Grid] 开多 level={lvl} price≈{price:.5f} ticket={ticket}")

            # 空单：价格高于当前价的层
            if lvl > current_level and lvl not in self.sell_grid:
                price = self._level_to_price(lvl)
                ticket = client.open_order(
                    self.symbol, mt5.ORDER_TYPE_SELL, self.lot, bid,
                    comment=f"grid_sell_{lvl}"
                )
                if ticket > 0:
                    self.sell_grid[lvl] = ticket
                    print(f"[Grid] 开空 level={lvl} price≈{price:.5f} ticket={ticket}")
