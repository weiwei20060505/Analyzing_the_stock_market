import yfinance as yf
import pandas as pd

def download_data(ticker, start_date, end_date):
    """
    下載指定股票的歷史日線數據。
    """
    data = yf.download(ticker, start=start_date, end=end_date)
    # 確保數據包含 Open, High, Low, Close, Volume
    required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
    if not all(col in data.columns for col in required_columns):
        raise ValueError(f"下載的數據缺少必要的欄位：{required_columns}")
    return data[required_columns]

if __name__ == "__main__":
    # 範例使用
    ticker = "2330.TW"  # 台積電
    start_date = "2015-01-01"
    end_date = "2025-01-01"
    try:
        df = download_data(ticker, start_date, end_date)
        print(f"成功下載 {ticker} 從 {start_date} 到 {end_date} 的數據，共 {len(df)} 筆。")
        print(df.head())
        df.to_csv(f"{ticker}_historical_data.csv")
        print(f"數據已保存到 {ticker}_historical_data.csv")
    except Exception as e:
        print(f"下載數據時發生錯誤：{e}")


