# Exness MT5 Algorithmic Bot V-2.0

A desktop-based Python trading bot with a Tkinter GUI for automating pending orders on MetaTrader 5 (MT5), specifically tailored for Exness accounts. It features smart order routing, automated retry logic on Stop Loss, persistent configuration storage, and isolated trade management using a unique magic number.

## Features

- **Graphical User Interface:** Built with Tkinter, allowing easy configuration of credentials, trade parameters, and real-time monitoring via a live activity log.
- **Flexible MT5 Connection:** Connect using your Account ID, Password, and Server, or leave the credentials blank to attach directly to an already open and logged-in MT5 terminal.
- **Smart Order Routing:** Automatically determines whether to place a `Buy Limit`, `Buy Stop`, `Sell Limit`, or `Sell Stop` order by comparing the target entry price against live market Bid/Ask prices.
- **Automated Repeat Logic:** If an open position hits its Stop Loss, the bot automatically re-enters the pending order up to the configured `Max Repeats` limit. If Take Profit is hit or the position is closed manually/at break-even, the bot halts further repeats.
- **Magic Number Isolation:** Tags all bot orders with a unique magic number (`77777`) so manual trades on the same account are ignored.
- **Safety Clean-up:** When the bot stops, finishes its cycle, or encounters an error, it automatically cancels pending bot orders and closes active bot positions for the selected symbol.
- **Persistent Settings:** Automatically saves all form inputs to `bot_settings.json` when the window is closed and reloads them on the next launch.

## Prerequisites

- Windows OS (required by the official MetaTrader 5 Python package)
- Python 3.8 or higher
- MetaTrader 5 terminal installed
- Required Python package: `MetaTrader5` (and `pyinstaller` if building a standalone executable)

## Installation

1. Install the MetaTrader 5 Python package:

   ```bash
   pip install MetaTrader5
   ```

2. Run the application directly with Python:

   ```bash
   python bot.py
   ```

## Building a Standalone Executable

To package `bot.py` into a single Windows executable (`.exe`) without a console window, install PyInstaller (`pip install pyinstaller`) and run:

```bash
pyinstaller --onefile --noconsole --hidden-import numpy --hidden-import pandas bot.py
```

The compiled executable will be generated in the `dist/` directory.

## Usage

1. **MT5 Credentials (Optional):** Enter your MT5 Account ID, Password, and Server (default: `Exness-MT5Trial6`). If your MT5 terminal is already open and logged in, you can leave the Account ID field blank.
2. **Bot Strategy Parameters:**
   - **Symbol:** Select from the predefined Exness symbols (e.g., `XAUUSDm`, `BTCUSDm`, `EURUSDm`, `USTECm`) or type any valid broker symbol manually.
   - **Direction:** Choose `Buy` or `Sell`.
   - **Lot Size:** Specify the trade volume (e.g., `0.01`).
   - **Entry Price:** Target price for the pending order.
   - **Stop Loss:** Price level for the Stop Loss.
   - **Take Profit:** Optional price level for the Take Profit (leave blank to disable).
   - **Max Repeats:** Maximum number of re-entries allowed if Stop Loss is hit.
3. **Controls:**
   - Click **Start Bot Engine** to connect to MT5 and begin automated execution.
   - Click **Stop Bot** to halt the background thread and trigger the safety clean-up routine.

## Project Files

- `bot.py`: Main application containing the Tkinter GUI and MT5 trading engine.
- `bot_settings.json`: Automatically generated file that stores your last used settings and credentials locally.

## Security and Risk Disclaimer

- **Local Credential Storage:** Because `bot_settings.json` stores your MT5 credentials in plain text locally for convenience, do not share this file or commit it to version control.
- **Financial Risk:** Automated trading involves significant risk of financial loss. Always test your strategy on a demo account before using real funds.