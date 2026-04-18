"""
离线序列号生成与验证
格式: BASE32(expire_date_str + ":" + hmac_signature)
例如: KFZWK3TFOQQHI2DPOJXW4YLUNFXW4===

只有持有 SECRET_KEY 的人（卖家）才能生成有效序列号。
用户端只做验证，无需联网。
"""
import hmac
import hashlib
import base64
from datetime import datetime, date, timedelta

# !! 发布前改成你自己的随机长字符串，绝对不要泄露 !!
SECRET_KEY = b"change-this-to-your-own-secret-key-2024"


def _sign(payload: str) -> str:
    mac = hmac.new(SECRET_KEY, payload.encode(), hashlib.sha256).hexdigest()[:16]
    return mac


def generate_key(months: int = 1, expire_date: date | None = None) -> str:
    """生成序列号（卖家工具调用）"""
    if expire_date is None:
        expire_date = date.today() + timedelta(days=30 * months)
    payload = expire_date.strftime("%Y%m%d")
    sig = _sign(payload)
    raw = f"{payload}:{sig}"
    return base64.b32encode(raw.encode()).decode().rstrip("=")


def verify_key(key: str) -> tuple[bool, str]:
    """
    验证序列号（客户端调用）
    返回 (valid, message)
    """
    try:
        padded = key.strip().upper()
        # 补齐 base32 padding
        padded += "=" * ((8 - len(padded) % 8) % 8)
        raw = base64.b32decode(padded).decode()
        parts = raw.split(":")
        if len(parts) != 2:
            return False, "序列号格式错误"
        payload, sig = parts
        if not hmac.compare_digest(sig, _sign(payload)):
            return False, "序列号无效（签名不匹配）"
        expire = datetime.strptime(payload, "%Y%m%d").date()
        today = date.today()
        if today > expire:
            return False, f"序列号已于 {expire} 到期，请联系管理员续费"
        days_left = (expire - today).days
        return True, f"授权有效，剩余 {days_left} 天（到期：{expire}）"
    except Exception:
        return False, "序列号格式错误"
