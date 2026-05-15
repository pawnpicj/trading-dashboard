#!/usr/bin/env python3
"""
Trading P&L Dashboard Server
รันด้วย: python3 run_dashboard.py [path_to_xlsx]
"""

import sys
import os
import json
import threading
import webbrowser
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("กรุณาติดตั้ง pandas: pip install pandas openpyxl")
    sys.exit(1)

# ─── Config ───────────────────────────────────────────────
DEFAULT_FILE = "ReportHistory-8064163.xlsx"
PORT = 8764
DASHBOARD_HTML = Path(__file__).parent / "dashboard.html"

# ─── Data Processing ──────────────────────────────────────

def load_excel(filepath):
    """Parse the MetaTrader Trade History report and return JSON-ready dict."""
    df = pd.read_excel(filepath, header=None)

    # Extract account name
    account_name = ""
    for i in range(10):
        row = df.iloc[i]
        if str(row[0]).strip() == "Name:":
            account_name = str(row[3]).strip()

    # Find Positions section header row
    positions_start = None
    positions_end = None
    for i, row in df.iterrows():
        if str(row[0]).strip() == "Time" and str(row[1]).strip() == "Position":
            positions_start = i + 1
        if positions_start and str(row[0]).strip() == "Orders":
            positions_end = i
            break
    if positions_end is None:
        positions_end = len(df)

    if positions_start is None:
        raise ValueError("ไม่พบส่วน Positions ในไฟล์")

    pos = df.iloc[positions_start:positions_end].copy()
    pos.columns = list(range(len(pos.columns)))
    pos = pos.rename(columns={
        0: 'OpenTime', 1: 'Position', 2: 'Symbol', 3: 'Type',
        4: 'Volume', 5: 'OpenPrice', 6: 'SL', 7: 'TP',
        8: 'CloseTime', 9: 'ClosePrice', 10: 'Commission', 11: 'Swap', 12: 'Profit'
    })

    pos = pos[pos['OpenTime'].notna()].copy()
    pos['Profit'] = pd.to_numeric(pos['Profit'], errors='coerce')
    pos['Volume'] = pd.to_numeric(pos['Volume'], errors='coerce')
    pos['OpenTime'] = pd.to_datetime(pos['OpenTime'], format='%Y.%m.%d %H:%M:%S', errors='coerce')
    pos['CloseTime'] = pd.to_datetime(pos['CloseTime'], format='%Y.%m.%d %H:%M:%S', errors='coerce')
    pos = pos.dropna(subset=['CloseTime', 'Profit'])

    pos['Date'] = pos['CloseTime'].dt.date
    pos['Week'] = pos['CloseTime'].dt.to_period('W')
    pos['Month'] = pos['CloseTime'].dt.to_period('M')

    def agg(grouped):
        return grouped.agg(
            profit=('Profit', 'sum'),
            trades=('Profit', 'count'),
            wins=('Profit', lambda x: int((x > 0).sum())),
            losses=('Profit', lambda x: int((x < 0).sum())),
            volume=('Volume', 'sum'),
        ).reset_index()

    daily = agg(pos.groupby('Date'))
    daily['date'] = daily['Date'].astype(str)
    daily = daily.drop(columns=['Date'])

    weekly = agg(pos.groupby('Week'))
    weekly['week'] = weekly['Week'].astype(str)
    weekly = weekly.drop(columns=['Week'])

    monthly = agg(pos.groupby('Month'))
    monthly['month'] = monthly['Month'].astype(str)
    monthly = monthly.drop(columns=['Month'])

    total_profit = float(pos['Profit'].sum())
    wins_total = int((pos['Profit'] > 0).sum())
    losses_total = int((pos['Profit'] < 0).sum())
    win_rate = round(wins_total / len(pos) * 100, 2)
    date_range = f"{pos['CloseTime'].min().strftime('%Y-%m-%d')} → {pos['CloseTime'].max().strftime('%Y-%m-%d')}"

    def to_records(df_):
        return [{k: (round(float(v), 4) if isinstance(v, float) else int(v) if isinstance(v, (int,)) else v)
                 for k, v in row.items()}
                for row in df_.to_dict(orient='records')]

    return {
        "account_name": account_name,
        "positions_count": len(pos),
        "total_profit": round(total_profit, 2),
        "wins": wins_total,
        "losses": losses_total,
        "win_rate": win_rate,
        "date_range": date_range,
        "daily": to_records(daily),
        "weekly": to_records(weekly),
        "monthly": to_records(monthly),
    }

# ─── HTTP Server ──────────────────────────────────────────

class DashboardHandler(BaseHTTPRequestHandler):
    xlsx_path = None

    def log_message(self, fmt, *args):
        pass  # suppress default logs

    def do_GET(self):
        if self.path == '/':
            self._serve_file(DASHBOARD_HTML, 'text/html; charset=utf-8')
        elif self.path == '/data':
            self._serve_data()
        else:
            self.send_response(404)
            self.end_headers()

    def _serve_file(self, path, content_type):
        try:
            with open(path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()

    def _serve_data(self):
        try:
            data = load_excel(self.xlsx_path)
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)
            print(f"  ✅ Loaded {data['positions_count']} positions · Net P&L: ${data['total_profit']:+.2f}")
        except Exception as e:
            err = json.dumps({"error": str(e)}).encode()
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(err)
            print(f"  ❌ Error: {e}")

# ─── Main ─────────────────────────────────────────────────

def main():
    # Resolve xlsx path
    if len(sys.argv) > 1:
        xlsx_path = Path(sys.argv[1])
    else:
        xlsx_path = Path(DEFAULT_FILE)
        if not xlsx_path.exists():
            # Look in same folder as script
            xlsx_path = Path(__file__).parent / DEFAULT_FILE

    if not xlsx_path.exists():
        print(f"❌ ไม่พบไฟล์: {xlsx_path}")
        print(f"   วิธีใช้: python3 run_dashboard.py <path_to_xlsx>")
        sys.exit(1)

    xlsx_path = xlsx_path.resolve()
    DashboardHandler.xlsx_path = xlsx_path

    print("=" * 55)
    print("  📊 Trading P&L Dashboard")
    print("=" * 55)
    print(f"  📁 File: {xlsx_path.name}")
    print(f"  🌐 URL:  http://localhost:{PORT}")
    print(f"  🔄 กดปุ่ม 'Reload File' เพื่อโหลดข้อมูลใหม่")
    print("=" * 55)

    server = HTTPServer(('localhost', PORT), DashboardHandler)

    def open_browser():
        time.sleep(0.8)
        webbrowser.open(f'http://localhost:{PORT}')

    threading.Thread(target=open_browser, daemon=True).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  👋 ปิด Dashboard แล้ว")

if __name__ == '__main__':
    main()
