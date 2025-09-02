import datetime

class RiskManager:
    def __init__(self, daily_loss_threshold=0.05):
        self.daily_loss_threshold = daily_loss_threshold
        self.current_daily_loss = 0.0
        self.trading_enabled = True

    def check_circuit_breaker(self, current_pnl):
        """
        檢查是否觸發自動熔斷機制。
        當日虧損超過預設門檻時，停止所有交易。
        """
        self.current_daily_loss = abs(current_pnl) if current_pnl < 0 else 0

        if self.current_daily_loss > self.daily_loss_threshold:
            self.trading_enabled = False
            print(f"觸發自動熔斷機制！當日虧損已達 {self.current_daily_loss:.2%}，停止所有交易。")
            return True
        return False

    def kill_switch(self):
        """
        手動緊急停止開關：立即停止所有交易並清算所有倉位。
        """
        self.trading_enabled = False
        print("緊急停止開關已觸發！所有交易已停止，並清算所有倉位。")

    def is_trading_enabled(self):
        """
        檢查交易是否被允許。
        """
        return self.trading_enabled

    def reset_daily_loss(self):
        """
        每日重置虧損。
        """
        self.current_daily_loss = 0.0
        self.trading_enabled = True

class Monitor:
    def __init__(self, log_file="system_log.txt"):
        self.log_file = log_file
        with open(self.log_file, "w") as f:
            f.write(f"[{datetime.datetime.now()}] 系統日誌開始\n")

    def log_status(self, message):
        timestamp = datetime.datetime.now()
        log_entry = f"[{timestamp}] [狀態] {message}\n"
        print(log_entry.strip())
        with open(self.log_file, "a") as f:
            f.write(log_entry)

    def send_alert(self, message):
        timestamp = datetime.datetime.now()
        alert_entry = f"[{timestamp}] [警報] {message}\n"
        print(alert_entry.strip())
        with open(self.log_file, "a") as f:
            f.write(alert_entry)


if __name__ == "__main__":
    rm = RiskManager(daily_loss_threshold=0.02) # 設定 2% 的日虧損熔斷閾值
    monitor = Monitor()

    monitor.log_status("系統啟動，交易已啟用。")

    # 模擬交易過程
    current_pnl = 0.01 # 盈利
    if rm.is_trading_enabled():
        monitor.log_status(f"當前盈虧：{current_pnl:.2%}")
        # 執行交易邏輯

    current_pnl = -0.01 # 虧損 1%
    if rm.is_trading_enabled():
        monitor.log_status(f"當前盈虧：{current_pnl:.2%}")
        rm.check_circuit_breaker(current_pnl)
        # 執行交易邏輯

    current_pnl = -0.03 # 虧損 3%
    if rm.is_trading_enabled():
        monitor.log_status(f"當前盈虧：{current_pnl:.2%}")
        if rm.check_circuit_breaker(current_pnl):
            monitor.send_alert("熔斷機制已觸發！")
        # 執行交易邏輯

    # 模擬手動觸發 Kill Switch
    rm.kill_switch()
    if not rm.is_trading_enabled():
        monitor.log_status("交易已手動停止。")

    # 每日重置
    rm.reset_daily_loss()
    monitor.log_status("每日重置完成，交易重新啟用。")


