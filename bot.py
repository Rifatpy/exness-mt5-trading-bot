import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import json
import os
from datetime import datetime
import MetaTrader5 as mt5

SETTINGS_FILE = "bot_settings.json"

class MT5TradingBotUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Exness MT5 Algorithmic Bot V-2.0")
        self.root.geometry("550x750")
        self.root.resizable(False, False)
        
        # Apply modern styling
        style = ttk.Style()
        style.theme_use('clam')
        
        self.running = False
        self.bot_thread = None
        self.magic_number = 77777 # Unique ID to ignore manual trades

        self.setup_ui()
        self.load_settings() # Automatically load saved inputs on startup
        
        # Bind the window close event to save settings
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- 1. Credentials Section ---
        cred_frame = ttk.LabelFrame(main_frame, text="MT5 Credentials (Optional if terminal is open)", padding="10")
        cred_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(cred_frame, text="Account ID:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.acc_var = tk.StringVar()
        ttk.Entry(cred_frame, textvariable=self.acc_var, width=20).grid(row=0, column=1, padx=10)

        ttk.Label(cred_frame, text="Password:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.pass_var = tk.StringVar()
        ttk.Entry(cred_frame, textvariable=self.pass_var, width=20, show="*").grid(row=1, column=1, padx=10)

        ttk.Label(cred_frame, text="Server:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.server_var = tk.StringVar(value="Exness-MT5Trial6")
        ttk.Entry(cred_frame, textvariable=self.server_var, width=20).grid(row=2, column=1, padx=10)

        # --- 2. Trade Settings Section ---
        trade_frame = ttk.LabelFrame(main_frame, text="Bot Strategy Parameters", padding="10")
        trade_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(trade_frame, text="Symbol:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.symbol_var = tk.StringVar(value="XAUUSDm")
        
        # Predefined list of Exness MT5 symbols (Pro, Standard, Raw, Zero) based on your list
        common_symbols = [
            "XAUUSD", "XAUUSDm", "XAUUSDc", "XAUUSDz",    # Gold
            "BTCUSD", "BTCUSDm", "BTCUSDc", "BTCUSDz",    # Bitcoin
            "ETHUSD", "ETHUSDm", "ETHUSDc", "ETHUSDz",    # Ethereum
            "XAGUSD", "XAGUSDm", "XAGUSDc", "XAGUSDz",    # Silver
            "USOIL", "USOILm", "USOILc",                  # US Oil
            "USDJPY", "USDJPYm", "USDJPYc", "USDJPYz",    # US Dollar / Yen
            "EURUSD", "EURUSDm", "EURUSDc", "EURUSDz",    # Euro / US Dollar
            "USTEC", "USTECm", "USTECc"                   # US Tech 100 (Nasdaq)
        ]
        
        # Create a Combobox WITHOUT state="readonly" so you can still type manually
        symbol_combo = ttk.Combobox(trade_frame, textvariable=self.symbol_var, values=common_symbols, width=15)
        symbol_combo.grid(row=0, column=1, sticky=tk.W)

        ttk.Label(trade_frame, text="Direction:").grid(row=0, column=2, sticky=tk.E, padx=(20, 5))
        self.type_var = tk.StringVar(value="Buy")
        directions = ["Buy", "Sell"]
        ttk.Combobox(trade_frame, textvariable=self.type_var, values=directions, width=12, state="readonly").grid(row=0, column=3)

        ttk.Label(trade_frame, text="Lot Size:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.lot_var = tk.DoubleVar(value=0.01)
        ttk.Entry(trade_frame, textvariable=self.lot_var, width=15).grid(row=1, column=1, sticky=tk.W)

        ttk.Label(trade_frame, text="Entry Price:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_var = tk.DoubleVar(value=2500.00)
        ttk.Entry(trade_frame, textvariable=self.entry_var, width=15).grid(row=2, column=1, sticky=tk.W)

        ttk.Label(trade_frame, text="Stop Loss:").grid(row=2, column=2, sticky=tk.E, padx=(20, 5))
        self.sl_var = tk.DoubleVar(value=2495.00)
        ttk.Entry(trade_frame, textvariable=self.sl_var, width=15).grid(row=2, column=3, sticky=tk.W)

        ttk.Label(trade_frame, text="Take Profit:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.tp_var = tk.StringVar(value="") 
        ttk.Entry(trade_frame, textvariable=self.tp_var, width=15).grid(row=3, column=1, sticky=tk.W)

        ttk.Label(trade_frame, text="Max Repeats:").grid(row=3, column=2, sticky=tk.E, padx=(20, 5))
        self.repeat_var = tk.IntVar(value=3)
        ttk.Entry(trade_frame, textvariable=self.repeat_var, width=15).grid(row=3, column=3, sticky=tk.W)

        # --- 3. Controls Section ---
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 15))

        self.btn_start = ttk.Button(control_frame, text="Start Bot Engine", command=self.start_bot)
        self.btn_start.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.btn_stop = ttk.Button(control_frame, text="Stop Bot", command=self.stop_bot, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(5, 0))

        # --- 4. Logs Section ---
        log_frame = ttk.LabelFrame(main_frame, text="Live Activity Logs", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_area = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, height=15, state='disabled', font=("Consolas", 9))
        self.log_area.pack(fill=tk.BOTH, expand=True)

    # --- SAVE / LOAD SETTINGS LOGIC ---
    def save_settings(self):
        settings = {
            "account": self.acc_var.get(),
            "password": self.pass_var.get(),
            "server": self.server_var.get(),
            "symbol": self.symbol_var.get(),
            "order_type": self.type_var.get(),
            "lot_size": self.lot_var.get(),
            "entry_price": self.entry_var.get(),
            "stop_loss": self.sl_var.get(),
            "take_profit": self.tp_var.get(),
            "max_repeats": self.repeat_var.get()
        }
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(settings, f)
        except Exception as e:
            print(f"Failed to save settings: {e}")

    def load_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    settings = json.load(f)
                    self.acc_var.set(settings.get("account", ""))
                    self.pass_var.set(settings.get("password", ""))
                    self.server_var.set(settings.get("server", "Exness-MT5Trial6"))
                    self.symbol_var.set(settings.get("symbol", "XAUUSDm"))
                    self.type_var.set(settings.get("order_type", "Buy"))
                    self.lot_var.set(settings.get("lot_size", 0.01))
                    self.entry_var.set(settings.get("entry_price", 2500.00))
                    self.sl_var.set(settings.get("stop_loss", 2495.00))
                    self.tp_var.set(settings.get("take_profit", ""))
                    self.repeat_var.set(settings.get("max_repeats", 3))
            except Exception as e:
                print(f"Failed to load settings: {e}")

    def on_closing(self):
        self.save_settings()
        self.root.destroy()

    def log(self, message):
        """Thread-safe logging to the GUI"""
        t = datetime.now().strftime("%H:%M:%S")
        msg = f"[{t}] {message}\n"
        self.root.after(0, self._append_log, msg)

    def _append_log(self, msg):
        self.log_area.configure(state='normal')
        self.log_area.insert(tk.END, msg)
        self.log_area.see(tk.END)
        self.log_area.configure(state='disabled')

    def start_bot(self):
        self.running = True
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.log_area.configure(state='normal')
        self.log_area.delete('1.0', tk.END)
        self.log_area.configure(state='disabled')
        
        self.bot_thread = threading.Thread(target=self.run_bot_logic, daemon=True)
        self.bot_thread.start()

    def stop_bot(self):
        self.running = False
        self.log("Stopping bot... waiting for thread to finish.")
        self.btn_stop.config(state=tk.DISABLED)
        self.btn_start.config(state=tk.NORMAL)

    def run_bot_logic(self):
        symbol = None
        try:
            # 1. Connect to MT5
            acc = self.acc_var.get().strip()
            if acc:
                authorized = mt5.initialize(login=int(acc), password=self.pass_var.get(), server=self.server_var.get())
            else:
                authorized = mt5.initialize() 

            if not authorized:
                self.log(f"MT5 Initialization failed. Error: {mt5.last_error()}")
                self.root.after(0, self.stop_bot)
                return

            self.log("Successfully connected to Exness MT5 Terminal.")
            
            symbol = self.symbol_var.get()
            
            # --- 2. Fetch broker symbol rules ---
            symbol_info = mt5.symbol_info(symbol)
            if not mt5.symbol_select(symbol, True) or symbol_info is None:
                self.log(f"Failed to find symbol {symbol}.")
                self.root.after(0, self.stop_bot)
                return
                
            digits = symbol_info.digits 
            
            repeats_done = 0
            max_repeats = self.repeat_var.get()

            # --- 3. The Main Automation Loop ---
            while self.running and repeats_done <= max_repeats:
                self.log(f"--- Iteration {repeats_done}/{max_repeats} ---")
                
                clean_entry = round(self.entry_var.get(), digits)
                clean_sl = round(self.sl_var.get(), digits)

                # --- Handle Optional Take Profit ---
                raw_tp = self.tp_var.get().strip()
                if raw_tp == "":
                    clean_tp = 0.0 
                else:
                    clean_tp = round(float(raw_tp), digits)
                
                order_placed = False
                retry_count = 0
                max_server_retries = 5
                
                # --- Retry & Smart Order Routing ---
                while self.running and not order_placed and retry_count < max_server_retries:
                    tick = mt5.symbol_info_tick(symbol)
                    if tick is None:
                        time.sleep(1)
                        continue
                    
                    # Smart Order Routing: Auto-determine Limit vs Stop
                    direction = self.type_var.get()
                    if "Buy" in direction:
                        if clean_entry < tick.ask:
                            order_type_code = mt5.ORDER_TYPE_BUY_LIMIT
                            type_str = "Buy Limit"
                        else:
                            order_type_code = mt5.ORDER_TYPE_BUY_STOP
                            type_str = "Buy Stop"
                    else:  # Sell
                        if clean_entry > tick.bid:
                            order_type_code = mt5.ORDER_TYPE_SELL_LIMIT
                            type_str = "Sell Limit"
                        else:
                            order_type_code = mt5.ORDER_TYPE_SELL_STOP
                            type_str = "Sell Stop"
                            
                    self.log(f"Smart Routing: Auto-selected {type_str} for Entry at {clean_entry}")

                    request = {
                        "action": mt5.TRADE_ACTION_PENDING,
                        "symbol": symbol,
                        "volume": float(self.lot_var.get()),
                        "type": order_type_code,
                        "price": clean_entry,
                        "sl": clean_sl,
                        "tp": clean_tp,
                        "magic": self.magic_number,
                        "comment": f"Bot Order {repeats_done}",
                        "type_time": mt5.ORDER_TIME_GTC,
                    }

                    res = mt5.order_send(request)
                    if res.retcode == mt5.TRADE_RETCODE_DONE:
                        order_placed = True
                        ticket = res.order
                        self.log(f"Success! {type_str} placed. Ticket: {ticket}. Waiting for hit...")
                    else:
                        retry_count += 1
                        self.log(f"Broker rejected (Code: {res.retcode}). Retrying in 3s ({retry_count}/{max_server_retries})...")
                        time.sleep(3)
                        
                if not order_placed:
                    self.log("Failed to place order after maximum retries. Stopping bot.")
                    break
                    
                if not self.running:
                    break

                # --- 4. Wait for the pending order to fill ---
                triggered = False
                while self.running and not triggered:
                    orders = mt5.orders_get(ticket=ticket)
                    if orders is None or len(orders) == 0:
                        triggered = True 
                    time.sleep(1)

                if not self.running:
                    break

                pos = mt5.positions_get(ticket=ticket)
                if not pos:
                    self.log("Order was cancelled manually or rejected. Exiting loop.")
                    break

                self.log("Order hit entry price! Position is now OPEN.")

                # --- 5. Monitor open position until closed ---
                position_closed = False
                while self.running and not position_closed:
                    pos = mt5.positions_get(ticket=ticket)
                    if pos is None or len(pos) == 0:
                        position_closed = True
                    time.sleep(1)

                if not self.running:
                    break

                self.log("Position closed. Checking history for Stop Loss or Take Profit...")
                time.sleep(1.5) 

                deals = mt5.history_deals_get(position=ticket)
                hit_sl = False
                hit_tp = False
                
                if deals:
                    for deal in deals:
                        if deal.entry == mt5.DEAL_ENTRY_OUT:
                            if deal.profit < 0:
                                hit_sl = True
                            elif deal.profit > 0:
                                hit_tp = True

                if hit_sl:
                    repeats_done += 1
                    self.log(f"Stop Loss was hit. Preparing to repeat (Count: {repeats_done}).")
                elif hit_tp:
                    self.log("Take Profit was hit! Halting repeats and securing profit.")
                    break
                else:
                    self.log("Position closed manually or at break-even. Stopping repeats.")
                    break

        except Exception as e:
            self.log(f"CRITICAL ERROR in background thread: {e}")
            
        finally:
            # --- Trigger the clean-up when the loop naturally finishes or crashes ---
            if symbol:
                self.clean_up_bot_orders(symbol)
                
            self.log("Bot engine has stopped.")
            mt5.shutdown()
            self.root.after(0, self.stop_bot)

    def clean_up_bot_orders(self, symbol):
        """Cancels all pending orders and closes open positions matching the bot's magic number."""
        self.log("Initiating safety clean-up: Closing bot orders & positions...")
        
        # 1. Cancel Pending Orders
        pending_orders = mt5.orders_get(symbol=symbol)
        if pending_orders:
            for order in pending_orders:
                if order.magic == self.magic_number:
                    request = {
                        "action": mt5.TRADE_ACTION_REMOVE,
                        "order": order.ticket,
                    }
                    mt5.order_send(request)
                    self.log(f"Cancelled pending order #{order.ticket}")
                    
        # 2. Close Active Positions
        open_positions = mt5.positions_get(symbol=symbol)
        if open_positions:
            for pos in open_positions:
                if pos.magic == self.magic_number:
                    tick = mt5.symbol_info_tick(symbol)
                    if tick is None: continue
                    
                    close_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
                    close_price = tick.bid if close_type == mt5.ORDER_TYPE_SELL else tick.ask
                    
                    request = {
                        "action": mt5.TRADE_ACTION_DEAL,
                        "position": pos.ticket,
                        "symbol": pos.symbol,
                        "volume": pos.volume,
                        "type": close_type,
                        "price": close_price,
                        "magic": self.magic_number,
                        "comment": "Bot Clean-up",
                        "type_time": mt5.ORDER_TIME_GTC,
                    }
                    res = mt5.order_send(request)
                    if res and res.retcode == mt5.TRADE_RETCODE_DONE:
                        self.log(f"Closed active position #{pos.ticket}")
                    else:
                        self.log(f"Failed to close position. Code: {res.retcode if res else 'Unknown'}")
        
        self.log("Clean-up finished.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MT5TradingBotUI(root)
    root.mainloop()