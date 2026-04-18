# MT5 账户配置（填入你的 Exness 账号信息）
MT5_LOGIN = 0              # 你的 MT5 账号
MT5_PASSWORD = ""          # 你的密码
MT5_SERVER = "Exness-MT5Trial"  # Exness 服务器名，模拟盘示例

# 交易品种
SYMBOL = "EURUSD"

# 网格参数
GRID_STEP_PIPS = 10        # 每格间距（pips）
LOT_SIZE = 0.01            # 每格手数
GRID_COUNT = 5             # 上下各几格

# 风控
MAX_DRAWDOWN_USD = 50.0    # 总亏损上限（USD），超过即全平所有仓位

# 主循环间隔（秒）
LOOP_INTERVAL = 5

# 授权配置（发给用户时填写）
LICENSE_API_URL = "http://your-server-ip:8000"  # 授权服务器地址
LICENSE_KEY = ""                                 # 用户的 License Key
