"""Moving-average crossover backtest on gold daily prices."""
import matplotlib.pyplot as plt
import pandas as pd

DATA_FILE = "xauusd.csv"
COST = 0.001  # 0.1% per buy or sell
PAIRS = [(5, 20), (10, 30), (20, 50), (20, 100), (50, 200)]
TRAIN_SIZE = 0.7


def load_data(path):
    """Read a yfinance CSV and return a DataFrame with close prices and daily returns."""
    df = pd.read_csv(path, index_col=0)
    df.index = pd.to_datetime(df.index, errors="coerce", format="mixed")
    df = df[df.index.notna()]  # drop extra header rows
    data = pd.DataFrame({"close": pd.to_numeric(df["Close"], errors="coerce")}).dropna()
    data["market"] = data["close"].pct_change().fillna(0)
    return data


def position(data, fast, slow):
    """1 when the fast average is above the slow one, otherwise 0."""
    ma_fast = data["close"].rolling(fast).mean()
    ma_slow = data["close"].rolling(slow).mean()
    return (ma_fast > ma_slow).astype(int)


def strategy_returns(data, fast, slow):
    """Daily returns after fees. The signal is applied from the next day."""
    held = position(data, fast, slow).shift(1).fillna(0)
    fees = held.diff().abs().fillna(0) * COST
    return held * data["market"] - fees


def growth(returns):
    """Final value of 1 dollar."""
    return (1 + returns).prod()


def report(name, returns):
    curve = (1 + returns).cumprod()
    max_drop = (curve / curve.cummax() - 1).min()
    print(f"{name:12} growth={curve.iloc[-1]:.2f}  max_drop={max_drop:.0%}")


def plot(data, fast, slow):
    change = position(data, fast, slow).diff()
    buys = data[change == 1]
    sells = data[change == -1]

    plt.figure(figsize=(12, 6))
    plt.plot(data.index, data["close"], label="Close")
    plt.plot(data.index, data["close"].rolling(fast).mean(), label=f"MA {fast}")
    plt.plot(data.index, data["close"].rolling(slow).mean(), label=f"MA {slow}")
    plt.scatter(buys.index, buys["close"], marker="^", color="green", s=100, label="Buy")
    plt.scatter(sells.index, sells["close"], marker="v", color="red", s=100, label="Sell")
    plt.title(f"Gold: MA {fast}/{slow} crossover")
    plt.legend()
    plt.savefig("chart.png", dpi=120, bbox_inches="tight")
    plt.show()


def main():
    data = load_data(DATA_FILE)
    print(f"Data: {data.index[0].date()} to {data.index[-1].date()} ({len(data)} days)\n")

    report("Buy & Hold", data["market"])
    for fast, slow in PAIRS:
        report(f"MA {fast}/{slow}", strategy_returns(data, fast, slow))

    # Pick the best pair on the first part, then check it on the rest
    split = int(len(data) * TRAIN_SIZE)
    best = max(PAIRS, key=lambda p: growth(strategy_returns(data, *p).iloc[:split]))

    print(f"\nBest on train: {best}")
    for name, part in [("Train", slice(None, split)), ("Test", slice(split, None))]:
        print(f"{name:6} strategy={growth(strategy_returns(data, *best).iloc[part]):.2f}"
              f"  hold={growth(data['market'].iloc[part]):.2f}")

    plot(data, *best)


if __name__ == "__main__":
    main()
