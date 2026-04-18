import MetaTrader5 as mt5
import config


def connect():
    if not mt5.initialize():
        raise RuntimeError(f"MT5 初始化失败: {mt5.last_error()}")
    ok = mt5.login(config.MT5_LOGIN, password=config.MT5_PASSWORD, server=config.MT5_SERVER)
    if not ok:
        mt5.shutdown()
        raise RuntimeError(f"MT5 登录失败: {mt5.last_error()}")
    print(f"[MT5] 连接成功，账号: {config.MT5_LOGIN}")


def disconnect():
    mt5.shutdown()


def get_bid_ask(symbol: str) -> tuple[float, float]:
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError(f"无法获取 {symbol} 报价")
    return tick.bid, tick.ask


def get_point(symbol: str) -> float:
    info = mt5.symbol_info(symbol)
    return info.point if info else 0.00001


def open_order(symbol: str, order_type: int, lot: float, price: float,
               sl: float = 0.0, tp: float = 0.0, comment: str = "") -> int:
    """
    order_type: mt5.ORDER_TYPE_BUY 或 mt5.ORDER_TYPE_SELL
    返回 ticket，失败返回 -1
    """
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": order_type,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 10,
        "magic": 20240001,
        "comment": comment,
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    result = mt5.order_send(request)
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"[MT5] 下单失败 retcode={result.retcode} comment={result.comment}")
        return -1
    return result.order


def close_position(position) -> bool:
    symbol = position.symbol
    lot = position.volume
    if position.type == mt5.POSITION_TYPE_BUY:
        order_type = mt5.ORDER_TYPE_SELL
        price = mt5.symbol_info_tick(symbol).bid
    else:
        order_type = mt5.ORDER_TYPE_BUY
        price = mt5.symbol_info_tick(symbol).ask

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": order_type,
        "position": position.ticket,
        "price": price,
        "deviation": 10,
        "magic": 20240001,
        "comment": "grid_close",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    result = mt5.order_send(request)
    return result.retcode == mt5.TRADE_RETCODE_DONE


def get_positions(symbol: str):
    return mt5.positions_get(symbol=symbol) or []


def get_account_info():
    return mt5.account_info()
