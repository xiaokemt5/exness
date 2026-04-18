import mt5_client as client
import config


class RiskManager:
    def __init__(self, max_drawdown_usd: float = None):
        # 支持运行时传入，也可从 config 读取
        self.max_drawdown_usd = max_drawdown_usd if max_drawdown_usd is not None else config.MAX_DRAWDOWN_USD
        self._initial_balance: float = 0.0
        self.triggered = False

    def record_initial_balance(self):
        info = client.get_account_info()
        self._initial_balance = info.balance
        print(f"[Risk] 初始余额: {self._initial_balance:.2f} USD，止损上限: {self.max_drawdown_usd:.2f} USD")

    def check(self) -> bool:
        """返回 True 表示触发止损，需要停止运行"""
        if self.triggered:
            return True
        info = client.get_account_info()
        drawdown = self._initial_balance - info.equity
        if drawdown >= self.max_drawdown_usd:
            print(f"[Risk] 触发止损！当前亏损 {drawdown:.2f} USD >= 上限 {self.max_drawdown_usd:.2f} USD")
            self._close_all()
            self.triggered = True
            return True
        return False

    def _close_all(self):
        positions = client.get_positions(config.SYMBOL)
        print(f"[Risk] 全部平仓，共 {len(positions)} 笔持仓...")
        for pos in positions:
            ok = client.close_position(pos)
            status = "成功" if ok else "失败"
            print(f"[Risk] 平仓 ticket={pos.ticket} {status}")
