import yfinance as yf
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend (no blocking)
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Download 2 years of data for AAPL and GOOGL
print("Downloading AAPL data...")
aapl = yf.download("AAPL", period="2y", progress=False)
print("Downloading GOOGL data...")
googl = yf.download("GOOGL", period="2y", progress=False)

def analyze_stock(data, ticker):
    # Flatten columns if multi-index
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    
    # Calculate moving averages
    data['MA50'] = data['Close'].rolling(window=50).mean()
    data['MA200'] = data['Close'].rolling(window=200).mean()
    
    # Generate signals
    data['Signal'] = 0
    data['Signal'] = np.where(data['MA50'] > data['MA200'], 1, 0)
    data['Position'] = data['Signal'].diff()
    
    buy_signals = data[data['Position'] == 1]
    sell_signals = data[data['Position'] == -1]
    
    # Print output
    print(f"\n{'='*50}")
    print(f"  {ticker} ANALYSIS")
    print(f"{'='*50}")
    print(f"Date Range: {data.index[0].date()} to {data.index[-1].date()}")
    print(f"Latest Close: ${data['Close'].iloc[-1]:.2f}")
    print(f"50-Day MA:    ${data['MA50'].iloc[-1]:.2f}")
    print(f"200-Day MA:   ${data['MA200'].iloc[-1]:.2f}")
    print(f"\nBuy Signals (Golden Cross):")
    if len(buy_signals) > 0:
        for date, row in buy_signals.iterrows():
            print(f"  {date.date()}: ${row['Close']:.2f}")
    else:
        print("  None")
    print(f"\nSell Signals (Death Cross):")
    if len(sell_signals) > 0:
        for date, row in sell_signals.iterrows():
            print(f"  {date.date()}: ${row['Close']:.2f}")
    else:
        print("  None")
    print(f"{'='*50}\n")
    
    # Plot chart
    plt.figure(figsize=(12, 6))
    plt.plot(data.index, data['Close'], label='Close Price', color='black', linewidth=1)
    plt.plot(data.index, data['MA50'], label='50-Day MA', color='blue', alpha=0.8)
    plt.plot(data.index, data['MA200'], label='200-Day MA', color='red', alpha=0.8)
    
    plt.scatter(buy_signals.index, buy_signals['Close'], 
                color='green', marker='^', s=100, label='Buy Signal', zorder=5)
    plt.scatter(sell_signals.index, sell_signals['Close'], 
                color='red', marker='v', s=100, label='Sell Signal', zorder=5)
    
    plt.title(f'{ticker} - Moving Average Crossover Signals')
    plt.xlabel('Date')
    plt.ylabel('Price (USD)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    filename = f'{ticker}_chart.png'
    plt.savefig(filename, dpi=300)
    print(f"Chart saved: {filename}")
    plt.close()

# Run analysis for both stocks
analyze_stock(aapl, "AAPL")
analyze_stock(googl, "GOOGL")

print("Done! All charts saved.")
