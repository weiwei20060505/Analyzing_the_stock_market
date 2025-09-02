from backtesting import Strategy, Backtest
from backtesting.lib import crossover
from backtesting.test import SMA
import pandas as pd
import yfinance as yf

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

if __name__ == "__main__":
    # 下載數據
    ticker = "2330.TW"
    start_date = "2015-01-01"
    end_date = "2025-01-01"
    data = yf.download(ticker, start=start_date, end=end_date)
    data = data.dropna()
    
    # 修正 yfinance 下載數據的欄位結構
    data.columns = [col[0] if isinstance(col, tuple) else col for col in data.columns]
    data = data[["Open", "High", "Low", "Close", "Volume"]]

    # 執行回測
    bt = Backtest(data, SmaCross, 
                  cash=100000, commission=0.002, 
                  exclusive_orders=True)
    
    output = bt.run()
    print(output)
    bt.plot(filename='sma_crossover_backtest.html', open_browser=False)


