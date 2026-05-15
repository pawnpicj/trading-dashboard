# 📊 Trading P&L Dashboard

Dashboard วิเคราะห์ผลการเทรด XAUUSD จากไฟล์ Trade History Report ของ MetaTrader
แสดงกำไร/ขาดทุน รายวัน รายสัปดาห์ รายเดือน พร้อมกราฟและสถิติครบครัน

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Features

- **KPI Cards** — Net Profit, Total Trades, Win Rate, Best Day, Avg Daily P&L
- **Equity Curve** — กราฟสะสมกำไรขาดทุน
- **Daily Bar Chart** — กำไร/ขาดทุนแต่ละวัน (เขียว/แดง)
- **Win/Loss Donut** — สัดส่วน Trade ที่กำไรและขาดทุน
- **Trades Per Day** — จำนวน trade แต่ละวันแบบ stacked
- **ตารางสรุป** — Daily / Weekly / Monthly พร้อม Win Rate และ Volume
- **ปุ่ม Reload File** — โหลดข้อมูลใหม่ได้ทันทีโดยไม่ต้องรีสตาร์ท

---

## 🚀 วิธีใช้งาน

### วิธีที่ 1 — Windows (ง่ายที่สุด)

1. Clone หรือดาวน์โหลด repo นี้
2. วางไฟล์ `.xlsx` (Trade History Report จาก MetaTrader) ไว้ในโฟลเดอร์เดียวกัน
3. ดับเบิ้ลคลิก **`run.bat`**

> `run.bat` จะติดตั้ง dependencies และเปิดเบราว์เซอร์อัตโนมัติ

---

### วิธีที่ 2 — Command Line (Windows / macOS / Linux)

**1. Clone repo**
```bash
git clone https://github.com/YOUR_USERNAME/trading-dashboard.git
cd trading-dashboard
```

**2. ติดตั้ง dependencies**
```bash
pip install -r requirements.txt
```

**3. วางไฟล์ `.xlsx` ไว้ในโฟลเดอร์**

**4. รัน**
```bash
python run_dashboard.py ReportHistory-8064163.xlsx
```

เปิดเบราว์เซอร์ไปที่ → **http://localhost:8764**

---

## 📁 โครงสร้างไฟล์

```
trading-dashboard/
├── run.bat                 ← รันบน Windows (ดับเบิ้ลคลิก)
├── run_dashboard.py        ← Python HTTP server + data parser
├── dashboard.html          ← UI (Chart.js, ไม่ต้องติดตั้งเพิ่ม)
├── requirements.txt        ← pandas, openpyxl
├── .gitignore              ← ยกเว้น .xlsx ไม่ให้ขึ้น GitHub
└── README.md
```

> ⚠️ ไฟล์ `.xlsx` ถูก ignore โดย `.gitignore` เพราะมีข้อมูล account จริง  
> ให้วางไฟล์เองหลัง clone

---

## 📋 รูปแบบไฟล์ที่รองรับ

รองรับไฟล์ **Trade History Report** จาก MetaTrader 4 / 5  
Export ได้จาก: `Terminal → Account History → Save as Report (Excel)`

ไฟล์ต้องมีส่วน **Positions** ที่มีคอลัมน์:
`Time, Position, Symbol, Type, Volume, Price, S/L, T/P, Time, Price, Commission, Swap, Profit`

---

## 🛠 Requirements

- Python 3.8+
- pandas >= 2.0
- openpyxl >= 3.1

---

## 📄 License

MIT
