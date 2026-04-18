import requests
import threading
import time
import sys

# 验证间隔（秒），每小时检查一次
HEARTBEAT_INTERVAL = 3600


class LicenseClient:
    def __init__(self, api_url: str, license_key: str):
        self.api_url = api_url.rstrip("/")
        self.license_key = license_key
        self._valid = False
        self._stop = threading.Event()

    def verify(self) -> tuple[bool, str]:
        try:
            resp = requests.post(
                f"{self.api_url}/api/verify",
                json={"license_key": self.license_key},
                timeout=10,
            )
            data = resp.json()
            return data.get("valid", False), data.get("message", "")
        except requests.RequestException as e:
            return False, f"无法连接授权服务器: {e}"

    def check_or_exit(self):
        valid, msg = self.verify()
        if not valid:
            print(f"[License] 授权验证失败: {msg}")
            print("[License] 程序即将退出...")
            sys.exit(1)
        self._valid = True
        print(f"[License] 授权验证通过: {msg}")

    def start_heartbeat(self):
        def _loop():
            while not self._stop.wait(HEARTBEAT_INTERVAL):
                valid, msg = self.verify()
                if not valid:
                    print(f"[License] 授权失效: {msg}，程序退出。")
                    sys.exit(1)
                print(f"[License] 心跳验证通过: {msg}")

        t = threading.Thread(target=_loop, daemon=True)
        t.start()

    def stop(self):
        self._stop.set()
