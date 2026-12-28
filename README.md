# Gold Moving-Average Backtest

A small Python project that tests a moving-average crossover strategy on daily gold prices
(Yahoo Finance `GC=F`, gold futures) and compares it with buy and hold.

![Chart](chart.png)

## Rules

- Hold gold while the fast moving average is above the slow one, otherwise stay out.
- A signal is applied from the next day, to avoid look-ahead bias.
- Each buy or sell costs 0.1%.
- The best pair is chosen on the first 70% of the data and then checked on the last 30%.

## Results

Growth of 1 dollar over the whole period (on my data snapshot):

| Strategy   | Growth | Max drawdown |
|------------|--------|--------------|
| Buy & Hold | 2.40   | -34%         |
| MA 20/50   | 1.80   | -23%         |
| MA 20/100  | 2.33   | -23%         |
| MA 50/200  | 1.56   | -25%         |

Best pair on train data: **20/100**

| Period | MA 20/100 | Buy & Hold |
|--------|-----------|------------|
| Train  | 1.48      | 1.72       |
| Test   | 1.58      | 1.40       |

## Limitations
- The test period contains only a few trades, so the result could easily be luck.
- The strategy lost to buy and hold on train data and won on test data, so its edge is not proven.
- Only a few parameter pairs and a single train/test split were tried.
- Slippage, taxes and futures contract rolls are not modeled.
- This is a learning project, not financial advice.

## Run

```
pip install -r requirements.txt
python backtest.py
```

The script expects `xauusd.csv` (saved with `yfinance`) in the same folder:

```
python -c "import yfinance as yf; yf.download('GC=F', start='2020-01-01').to_csv('xauusd.csv')"
```

The download period here may differ from my snapshot, so your numbers may differ.
