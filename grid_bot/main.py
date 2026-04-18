import time
import argparse
import mt5_client as client
from grid_engine import GridEngine
from risk_manager import RiskManager
from license_client import LicenseClient
import config


def parse_args():
    parser = argparse.ArgumentParser(description="EUR/USD 双向网格交易机器人")
    parser.add_argument("--max-drawdown", type=float, default=None,
                        help="总亏损上限 USD（覆盖 config.py 中的设置）")
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 50)
    print("EUR/USD 网格机器人启动")
    print("=" * 50)

    # 授权验证（启动时必须通过）
    license = LicenseClient(config.LICENSE_API_URL, config.LICENSE_KEY)
    license.check_or_exit()
    license.start_heartbeat()  # 后台每小时续验

    client.connect()

    max_dd = args.max_drawdown if args.max_drawdown is not None else config.MAX_DRAWDOWN_USD
    risk = RiskManager(max_drawdown_usd=max_dd)
    risk.record_initial_balance()

    engine = GridEngine()
    engine.initialize()

    print(f"[Main] 开始运行，每 {config.LOOP_INTERVAL} 秒检查一次...")
    try:
        while True:
            if risk.check():
                print("[Main] 风控触发，程序退出。")
                break
            engine.tick()
            time.sleep(config.LOOP_INTERVAL)
    except KeyboardInterrupt:
        print("\n[Main] 手动停止。")
    finally:
        license.stop()
        client.disconnect()
        print("[Main] MT5 连接已断开。")


if __name__ == "__main__":
    main()
