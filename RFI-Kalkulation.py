import numpy as np
import pandas as pd
import pandas_ta as ta

# 1. Beispiel-Daten erstellen (Ersetze dies durch deine echten Marktdaten)
# Benötigt Spalten: 'open', 'high', 'low', 'close'
np.random.seed(42)
dates = pd.date_range(start="2026-01-01", periods=100, freq="H")
close_prices = np.random.normal(1.1000, 0.005, size=100).cumsum()
high_prices = close_prices + np.random.uniform(0, 0.002, size=100)
low_prices = close_prices - np.random.uniform(0, 0.002, size=100)
open_prices = close_prices - np.random.uniform(-0.001, 0.001, size=100)

df = pd.DataFrame(
    {
        "open": open_prices,
        "high": high_prices,
        "low": low_prices,
        "close": close_prices,
    },
    index=dates,
)

# --- START DER DIREKTEN ÜBERSETZUNG ---

# Strategie-Einstellungen (300 Euro Kapital)
initial_capital = 300.0
capital = initial_capital
commission_per_contract = 0.00005

# 1. RSI Einstellungen definieren
rsi_length = 14
df["rsi"] = ta.rsi(df["close"], length=rsi_length)

# 2. Risikomanagement
max_risk_euro = 3.0
stop_loss_pips = 15.0
take_profit_pips = 30.0

# Umrechnung von Pips (Beispiel für EURUSD mit mintick = 0.0001)
mintick = 0.0001
pip_size = mintick * 10  # 0.001
sl_dist = stop_loss_pips * pip_size
tp_dist = take_profit_pips * pip_size

# 3. Kauf- und Verkaufssignale festlegen (Kreuzungen)
df["rsi_prev"] = df["rsi"].shift(1)
# crossunder(rsi, 30): Vorher > 30, jetzt <= 30
df["buy_signal"] = (df["rsi_prev"] > 30) & (df["rsi"] <= 30)
# crossover(rsi, 70): Vorher < 70, jetzt >= 70
df["sell_signal"] = (df["rsi_prev"] < 70) & (df["rsi"] >= 70)

# 4. Strategie-Logik (Backtest-Simulation)
position = 0  # 0 = Keine, 1 = Long, -1 = Short
entry_price = 0.0
sl_price = 0.0
tp_price = 0.0

print("Starte Backtest-Simulation...")

for index, row in df.iterrows():
    # Prüfe Ausstiege, wenn eine Position offen ist
    if position == 1:  # Long Position prüfen
        if row["low"] <= sl_price:
            print(f"{index}: Long Stop-Loss ausgelöst bei {sl_price}")
            position = 0
        elif row["high"] >= tp_price:
            print(f"{index}: Long Take-Profit ausgelöst bei {tp_price}")
            position = 0

    elif position == -1:  # Short Position prüfen
        if row["high"] >= sl_price:
            print(f"{index}: Short Stop-Loss ausgelöst bei {sl_price}")
            position = 0
        elif row["low"] <= tp_price:
            print(f"{index}: Short Take-Profit ausgelöst bei {tp_price}")
            position = 0

    # Neue Einträge prüfen (nur wenn keine Position offen ist)
    if position == 0:
        if row["buy_signal"]:
            position = 1
            entry_price = row["close"]
            sl_price = entry_price - sl_dist
            tp_price = entry_price + tp_dist
            print(
                f"{index}: Kauf (Long) bei {entry_price:.5f} | SL: {sl_price:.5f} | TP: {tp_price:.5f}"
            )

        elif row["sell_signal"]:
            position = -1
            entry_price = row["close"]
            sl_price = entry_price + sl_dist
            tp_price = entry_price - tp_dist
            print(
                f"{index}: Verkauf (Short) bei {entry_price:.5f} | SL: {sl_price:.5f} | TP: {tp_price:.5f}"
            )
