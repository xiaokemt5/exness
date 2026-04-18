import threading
import queue
import tkinter
from tkinter import messagebox
import customtkinter as ctk

import user_settings as settings
from license_offline import verify_key

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

LOG_MAX_LINES = 500


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("GridBot 网格机器人")
        self.geometry("520x680")
        self.resizable(False, False)

        self._cfg = settings.load()
        self._log_queue: queue.Queue = queue.Queue()
        self._bot_thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._license_ok = False

        self._build_ui()
        self._load_fields()
        self._poll_logs()

    # ─── UI 构建 ─────────────────────────────────────────────────────────────

    def _build_ui(self):
        pad = {"padx": 16, "pady": (8, 0)}

        # 标题栏
        header = ctk.CTkFrame(self, fg_color="#1a73e8", corner_radius=0, height=52)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="GridBot  EUR/USD 网格机器人",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="white").pack(side="left", padx=16, pady=12)
        self._status_dot = ctk.CTkLabel(header, text="● 已停止",
                                        font=ctk.CTkFont(size=13),
                                        text_color="#ffcdd2")
        self._status_dot.pack(side="right", padx=16)

        # ── 授权区块 ──────────────────────────────────────────────────────────
        self._section("授权")
        key_row = ctk.CTkFrame(self, fg_color="transparent")
        key_row.pack(fill="x", **pad)
        ctk.CTkLabel(key_row, text="序列号", width=60, anchor="w").pack(side="left")
        self._key_entry = ctk.CTkEntry(key_row, placeholder_text="粘贴你收到的序列号",
                                       width=300)
        self._key_entry.pack(side="left", padx=(6, 6))
        self._verify_btn = ctk.CTkButton(key_row, text="验证", width=60,
                                         command=self._on_verify)
        self._verify_btn.pack(side="left")
        self._key_status = ctk.CTkLabel(key_row, text="", width=70, anchor="w",
                                        font=ctk.CTkFont(size=12))
        self._key_status.pack(side="left", padx=(6, 0))

        # ── MT5 设置 ──────────────────────────────────────────────────────────
        self._section("MT5 账户设置")
        mt5_row1 = ctk.CTkFrame(self, fg_color="transparent")
        mt5_row1.pack(fill="x", **pad)
        ctk.CTkLabel(mt5_row1, text="账号", width=60, anchor="w").pack(side="left")
        self._mt5_login = ctk.CTkEntry(mt5_row1, placeholder_text="MT5 账号", width=160)
        self._mt5_login.pack(side="left", padx=(6, 12))
        ctk.CTkLabel(mt5_row1, text="密码", anchor="w").pack(side="left")
        self._mt5_pwd = ctk.CTkEntry(mt5_row1, placeholder_text="MT5 密码", width=160, show="*")
        self._mt5_pwd.pack(side="left", padx=(6, 0))

        mt5_row2 = ctk.CTkFrame(self, fg_color="transparent")
        mt5_row2.pack(fill="x", padx=16, pady=(4, 0))
        ctk.CTkLabel(mt5_row2, text="服务器", width=60, anchor="w").pack(side="left")
        self._mt5_server = ctk.CTkEntry(mt5_row2, placeholder_text="Exness-MT5Real8", width=370)
        self._mt5_server.pack(side="left", padx=(6, 0))

        # ── 网格参数 ──────────────────────────────────────────────────────────
        self._section("网格参数")
        p1 = ctk.CTkFrame(self, fg_color="transparent")
        p1.pack(fill="x", **pad)
        self._grid_step  = self._labeled_entry(p1, "间距(pips)", width=70)
        self._lot_size   = self._labeled_entry(p1, "手数", width=70)
        self._grid_count = self._labeled_entry(p1, "网格数", width=70)

        p2 = ctk.CTkFrame(self, fg_color="transparent")
        p2.pack(fill="x", padx=16, pady=(4, 0))
        ctk.CTkLabel(p2, text="最大亏损(USD)", width=100, anchor="w").pack(side="left")
        self._max_dd = ctk.CTkEntry(p2, placeholder_text="50", width=100)
        self._max_dd.pack(side="left", padx=(6, 0))

        # ── 操作按钮 ──────────────────────────────────────────────────────────
        sep = ctk.CTkFrame(self, height=1, fg_color="#e0e0e0")
        sep.pack(fill="x", padx=16, pady=14)

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack()
        self._start_btn = ctk.CTkButton(btn_row, text="▶  启 动", width=160, height=40,
                                        font=ctk.CTkFont(size=14, weight="bold"),
                                        fg_color="#1a73e8",
                                        command=self._on_start)
        self._start_btn.pack(side="left", padx=10)
        self._stop_btn = ctk.CTkButton(btn_row, text="■  停 止", width=160, height=40,
                                       font=ctk.CTkFont(size=14, weight="bold"),
                                       fg_color="#e53935", state="disabled",
                                       command=self._on_stop)
        self._stop_btn.pack(side="left", padx=10)

        # ── 日志 ──────────────────────────────────────────────────────────────
        self._section("运行日志")
        self._log_box = ctk.CTkTextbox(self, height=180,
                                       font=ctk.CTkFont(family="Consolas", size=12),
                                       state="disabled")
        self._log_box.pack(fill="x", padx=16, pady=(4, 16))

    def _section(self, title: str):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=16, pady=(14, 2))
        ctk.CTkLabel(f, text=title,
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#1a73e8").pack(side="left")
        line = ctk.CTkFrame(f, height=1, fg_color="#1a73e8")
        line.pack(side="left", fill="x", expand=True, padx=(8, 0), pady=6)

    def _labeled_entry(self, parent, label: str, width=80) -> ctk.CTkEntry:
        ctk.CTkLabel(parent, text=label, anchor="w").pack(side="left")
        e = ctk.CTkEntry(parent, width=width)
        e.pack(side="left", padx=(4, 16))
        return e

    # ─── 读写字段 ─────────────────────────────────────────────────────────────

    def _load_fields(self):
        def _set(entry, val):
            entry.delete(0, "end")
            entry.insert(0, str(val) if val else "")

        _set(self._key_entry,   self._cfg["license_key"])
        _set(self._mt5_login,   self._cfg["mt5_login"])
        _set(self._mt5_pwd,     self._cfg["mt5_password"])
        _set(self._mt5_server,  self._cfg["mt5_server"])
        _set(self._grid_step,   self._cfg["grid_step_pips"])
        _set(self._lot_size,    self._cfg["lot_size"])
        _set(self._grid_count,  self._cfg["grid_count"])
        _set(self._max_dd,      self._cfg["max_drawdown_usd"])

        # 自动验证已保存的序列号
        if self._cfg["license_key"]:
            valid, msg = verify_key(self._cfg["license_key"])
            if valid:
                self._license_ok = True
                self._key_status.configure(text="✓ 有效", text_color="#2e7d32")
                self._append_log(f"[License] {msg}")

    def _collect_fields(self) -> dict:
        return {
            "license_key":      self._key_entry.get().strip(),
            "mt5_login":        self._mt5_login.get().strip(),
            "mt5_password":     self._mt5_pwd.get(),
            "mt5_server":       self._mt5_server.get().strip(),
            "grid_step_pips":   float(self._grid_step.get() or 10),
            "lot_size":         float(self._lot_size.get() or 0.01),
            "grid_count":       int(self._grid_count.get() or 5),
            "max_drawdown_usd": float(self._max_dd.get() or 50),
        }

    # ─── 授权验证（离线，无需联网）───────────────────────────────────────────

    def _on_verify(self):
        key = self._key_entry.get().strip()
        if not key:
            messagebox.showwarning("提示", "请输入序列号")
            return
        valid, msg = verify_key(key)
        if valid:
            self._license_ok = True
            self._key_status.configure(text="✓ 有效", text_color="#2e7d32")
            self._append_log(f"[License] {msg}")
            cfg = self._collect_fields()
            settings.save(cfg)
        else:
            self._license_ok = False
            self._key_status.configure(text="✗ 无效", text_color="#c62828")
            self._append_log(f"[License] {msg}")

    # ─── 启动 / 停止 ──────────────────────────────────────────────────────────

    def _on_start(self):
        if not self._license_ok:
            messagebox.showwarning("未授权", "请先验证序列号")
            return

        cfg = self._collect_fields()
        missing = []
        if not cfg["mt5_login"]:    missing.append("MT5 账号")
        if not cfg["mt5_password"]: missing.append("MT5 密码")
        if not cfg["mt5_server"]:   missing.append("MT5 服务器")
        if missing:
            messagebox.showwarning("信息不完整", "请填写：" + "、".join(missing))
            return

        settings.save(cfg)
        self._stop_event.clear()
        self._start_btn.configure(state="disabled")
        self._stop_btn.configure(state="normal")
        self._status_dot.configure(text="● 运行中", text_color="#c8e6c9")
        self._append_log("=" * 40)
        self._append_log("[Main] 机器人启动中…")

        self._bot_thread = threading.Thread(target=self._run_bot, args=(cfg,), daemon=True)
        self._bot_thread.start()

    def _on_stop(self):
        self._stop_event.set()
        self._append_log("[Main] 正在停止…")
        self._start_btn.configure(state="normal")
        self._stop_btn.configure(state="disabled")
        self._status_dot.configure(text="● 已停止", text_color="#ffcdd2")

    # ─── 机器人主循环（子线程）──────────────────────────────────────────────────

    def _run_bot(self, cfg: dict):
        try:
            import config
            config.MT5_LOGIN         = int(cfg["mt5_login"])
            config.MT5_PASSWORD      = cfg["mt5_password"]
            config.MT5_SERVER        = cfg["mt5_server"]
            config.GRID_STEP_PIPS    = cfg["grid_step_pips"]
            config.LOT_SIZE          = cfg["lot_size"]
            config.GRID_COUNT        = cfg["grid_count"]
            config.MAX_DRAWDOWN_USD  = cfg["max_drawdown_usd"]

            import mt5_client as client
            from grid_engine import GridEngine
            from risk_manager import RiskManager

            client.connect()
            self._log("[MT5] 连接成功")

            risk = RiskManager(max_drawdown_usd=cfg["max_drawdown_usd"])
            risk.record_initial_balance()

            engine = GridEngine()
            engine.initialize()

            while not self._stop_event.is_set():
                # 每小时重新验证序列号是否到期
                valid, msg = verify_key(cfg["license_key"])
                if not valid:
                    self._log(f"[License] 授权失效: {msg}")
                    break
                if risk.check():
                    self._log("[Main] 风控触发，自动停止")
                    break
                engine.tick()
                self._stop_event.wait(config.LOOP_INTERVAL)

            client.disconnect()
            self._log("[Main] 已停止，MT5 连接断开")

        except Exception as e:
            self._log(f"[错误] {e}")
        finally:
            self.after(0, self._reset_buttons)

    def _reset_buttons(self):
        self._start_btn.configure(state="normal")
        self._stop_btn.configure(state="disabled")
        self._status_dot.configure(text="● 已停止", text_color="#ffcdd2")

    # ─── 日志 ─────────────────────────────────────────────────────────────────

    def _log(self, msg: str):
        self._log_queue.put(msg)

    def _append_log(self, msg: str):
        self._log_box.configure(state="normal")
        self._log_box.insert("end", msg + "\n")
        lines = int(self._log_box.index("end-1c").split(".")[0])
        if lines > LOG_MAX_LINES:
            self._log_box.delete("1.0", f"{lines - LOG_MAX_LINES}.0")
        self._log_box.see("end")
        self._log_box.configure(state="disabled")

    def _poll_logs(self):
        try:
            while True:
                msg = self._log_queue.get_nowait()
                self._append_log(msg)
        except queue.Empty:
            pass
        self.after(200, self._poll_logs)


import builtins
_original_print = builtins.print
_app_instance: App | None = None


def _gui_print(*args, **kwargs):
    msg = " ".join(str(a) for a in args)
    _original_print(msg, **kwargs)
    if _app_instance:
        _app_instance._log(msg)


def main():
    global _app_instance
    app = App()
    _app_instance = app
    builtins.print = _gui_print
    app.mainloop()
    builtins.print = _original_print


if __name__ == "__main__":
    main()
