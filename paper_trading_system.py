import yfinance as yf
import pandas as pd
from backtesting import Strategy, Backtest
from backtesting.lib import crossover
from backtesting.test import SMA
import datetime
import time

# 從 risk_management.py 導入 RiskManager 和 Monitor
from risk_management import RiskManager, Monitor

class SmaCross(Strategy):
    n1 = 10
    n2 = 20

    def init(self):
        self.sma1 = self.I(SMA, self.data.Close, self.n1)
        self.sma2 = self.I(SMA, self.data.Close, self.n2)

    def next(self):
        if crossover(self.sma1, self.sma2):
            self.buy()
        elif crossover(self.sma2, self.sma1):
            self.sell()

def run_paper_trading(ticker, start_date, end_date, cash=100000, commission=0.002, daily_loss_threshold=0.02):
    rm = RiskManager(daily_loss_threshold=daily_loss_threshold)
    monitor = Monitor()

    monitor.log_status("模擬交易系統啟動。")

    # 下載所有歷史數據，然後逐日模擬
    full_data = yf.download(ticker, start=start_date, end=end_date)
    full_data = full_data.dropna()
    full_data.columns = [col[0] if isinstance(col, tuple) else col for col in full_data.columns]
    full_data = full_data[["Open", "High", "Low", "Close", "Volume"]]

    # 為了模擬實時數據，我們將逐日處理數據
    # 這裡簡化處理，實際應用中需要更複雜的數據流處理
    
    # 初始化 Backtest 實例，但我們不會直接運行 bt.run()
    # 而是手動將數據傳遞給策略
    
    # 由於 backtesting.py 設計上是針對一次性回測，
    # 模擬實時交易需要更底層的控制或使用專門的模擬交易框架。
    # 這裡我們將模擬一個簡化的逐日數據推送，並在每個 "日" 結束時檢查風險。

    # 為了演示目的，我們將使用 backtesting.py 的 Backtest 類來模擬。
    # 每次只傳遞一天數據給策略是不現實的，因為 SMA 需要歷史數據。
    # 因此，我們將假設 Backtest 內部處理了歷史數據，我們只在外部控制交易啟用狀態。

    # 這裡我們將使用一個簡化的方法：
    # 1. 運行完整的 Backtest，獲取結果。
    # 2. 在結果的基礎上，模擬風險管理。
    # 這不是真正的逐日模擬，但可以展示風險管理框架的邏輯。

    monitor.log_status("執行歷史回測以模擬交易結果...")
    bt = Backtest(full_data, SmaCross, 
                  cash=cash, commission=commission, 
                  exclusive_orders=True)
    
    output = bt.run()
    print("\n--- 回測結果 ---")
    print(output)
    bt.plot(filename='sma_crossover_backtest_paper_trading.html', open_browser=False)

    monitor.log_status("模擬風險管理檢查...")
    # 這裡我們需要一個方法來獲取每日的盈虧。
    # backtesting.py 的 output 中沒有直接的每日盈虧。
    # 我們可以從 equity_curve 中計算每日收益。
    equity_curve = output["_equity_curve"]
    daily_returns = equity_curve["Equity"].pct_change().dropna()

    for date, daily_return in daily_returns.items():
        if not rm.is_trading_enabled():
            monitor.send_alert(f"交易已停止於 {date.strftime('%Y-%m-%d')}, 由於風險管理觸發。")
            break
        
        # 模擬每日盈虧檢查
        # 注意：這裡的 daily_return 是基於前一天的收益，不是從當日開盤計算的虧損
        # 實際的熔斷機制需要更精確的實時盈虧數據
        if rm.check_circuit_breaker(daily_return):
            monitor.send_alert(f"熔斷機制觸發於 {date.strftime('%Y-%m-%d')}！")
            break
        
        monitor.log_status(f"[{date.strftime('%Y-%m-%d')}] 模擬交易進行中，當日收益：{daily_return:.2%}")
        # 模擬每天結束重置
        rm.reset_daily_loss()

    monitor.log_status("模擬交易系統結束。")

if __name__ == "__main__":
    ticker = "2330.TW"
    start_date = "2015-01-01"
    end_date = "2025-01-01"
    run_paper_trading(ticker, start_date, end_date)


