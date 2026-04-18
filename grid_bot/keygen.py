"""
卖家工具：生成 GridBot 序列号
用法:
  python keygen.py              # 生成 1 个月序列号
  python keygen.py --months 3   # 生成 3 个月序列号
  python keygen.py --expire 2025-08-01  # 指定到期日
"""
import argparse
from datetime import date
from license_offline import generate_key


def main():
    parser = argparse.ArgumentParser(description="GridBot 序列号生成器")
    parser.add_argument("--months", type=int, default=1, help="有效月数（默认 1）")
    parser.add_argument("--expire", type=str, default=None, help="指定到期日 YYYY-MM-DD")
    args = parser.parse_args()

    exp = None
    if args.expire:
        exp = date.fromisoformat(args.expire)

    key = generate_key(months=args.months, expire_date=exp)

    expire_date = exp or __import__("datetime").date.today() + __import__("datetime").timedelta(days=30 * args.months)
    print()
    print("=" * 50)
    print("  GridBot 序列号")
    print("=" * 50)
    print(f"  序列号 : {key}")
    print(f"  到期日 : {expire_date}")
    print(f"  有效期 : {args.months} 个月")
    print("=" * 50)
    print()


if __name__ == "__main__":
    main()
