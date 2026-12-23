"""
Simple Banking Fraud Data Generator (CSV + MySQL INSERT script).
Creates a clean, Excel-friendly dataset:
  - 40 customers
  - 15 merchants
  - 500 transactions (Oct-Dec 2026, PKR)
"""

import csv
import datetime as dt
import os
import random

import numpy as np

random.seed(42)
np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SQL_OUT = os.path.join(BASE_DIR, "sql", "02_insert_data.sql")
os.makedirs(DATA_DIR, exist_ok=True)


def sql_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


FIRST_NAMES = [
    "Ali", "Ahmed", "Usman", "Bilal", "Hamza", "Saad", "Zain", "Hassan",
    "Faisal", "Kamran", "Danish", "Salman", "Ayesha", "Fatima", "Sana",
    "Hira", "Zainab", "Mariam", "Nida", "Amna", "Rabia", "Maha", "Iqra", "Sadia",
]
LAST_NAMES = [
    "Khan", "Siddiqui", "Malik", "Qureshi", "Raza", "Sheikh",
    "Mirza", "Chaudhry", "Hussain", "Ansari", "Tariq", "Javed",
]
CITIES = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad", "Multan"]
CITY_WEIGHTS = [0.35, 0.25, 0.15, 0.10, 0.08, 0.07]

# 1. Customers (40)
customers = []
for cid in range(1, 41):
    name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    city = random.choices(CITIES, weights=CITY_WEIGHTS, k=1)[0]
    acct_type = random.choices(["current", "savings", "salary"], weights=[0.45, 0.30, 0.25])[0]
    income = round(random.uniform(70_000, 350_000), -3)
    customers.append({
        "customer_id": cid,
        "full_name": name,
        "city": city,
        "account_type": acct_type,
        "monthly_income": f"{income:.2f}",
    })

# 2. Merchants (15)
merchant_defs = [
    ("Imtiaz Super Market", "grocery", "Pakistan", 0),
    ("Al-Fatah Store", "grocery", "Pakistan", 0),
    ("PSO Fuel Station", "fuel", "Pakistan", 0),
    ("Shell Pakistan", "fuel", "Pakistan", 0),
    ("K-Electric Bill Pay", "utilities", "Pakistan", 0),
    ("Foodpanda PK", "food_delivery", "Pakistan", 0),
    ("Daraz Online", "ecommerce", "Pakistan", 0),
    ("Khaadi Retail", "apparel", "Pakistan", 0),
    ("Aga Khan Pharmacy", "healthcare", "Pakistan", 0),
    ("Careem Ride", "transport", "Pakistan", 0),
    ("Metro Cash & Carry", "wholesale", "Pakistan", 0),
    ("Hafeez Center Tech", "electronics", "Pakistan", 0),
    ("Apex Crypto P2P", "crypto_exchange", "UAE", 1),
    ("CrownBet Online", "gambling", "Malta", 1),
    ("SwiftWire Intl", "wire_transfer", "UK", 1),
]
merchants = []
for mid, (mname, cat, country, hr) in enumerate(merchant_defs, start=1):
    merchants.append({
        "merchant_id": mid,
        "merchant_name": mname,
        "category": cat,
        "country": country,
        "is_high_risk": hr,
    })

# 3. Transactions (465 normal + 35 realistic fraud = 500 total)
START = dt.datetime(2026, 10, 1, 8, 0, 0)
DAYS = 82
cust_map = {c["customer_id"]: c for c in customers}
txns = []

# Normal transactions
for _ in range(465):
    cid = random.randint(1, 40)
    c = cust_map[cid]
    mid = random.choices(range(1, 16), weights=[8] * 12 + [0.4] * 3, k=1)[0]
    day_off = random.randint(0, DAYS)
    hr = random.randint(8, 22)
    mn = random.randint(0, 59)
    t_dt = START + dt.timedelta(days=day_off, hours=hr - 8, minutes=mn)
    income = float(c["monthly_income"])
    amt = round(max(500, min(income * 0.65, np.random.lognormal(np.log(income * 0.08), 0.55))), 2)
    channel = random.choices(["mobile_app", "card_present", "web", "atm"], weights=[0.40, 0.32, 0.16, 0.12])[0]
    status = random.choices(["approved", "declined"], weights=[0.95, 0.05])[0]
    txns.append({
        "customer_id": cid,
        "merchant_id": mid,
        "txn_date": t_dt,
        "amount": amt,
        "channel": channel,
        "city": c["city"],
        "country": "Pakistan",
        "status": status,
        "is_fraud": 0,
    })

# Fraud Pattern 1: Cross-border high-risk merchant late at night (12 txns)
for i in range(12):
    cid = random.choice([3, 8, 14, 21, 29, 34])
    mid = random.choice([13, 14, 15])
    m_country = merchants[mid - 1]["country"]
    t_dt = dt.datetime(2026, 10, 10, 2, 10, 0) + dt.timedelta(days=i * 5, minutes=random.randint(0, 50))
    txns.append({
        "customer_id": cid,
        "merchant_id": mid,
        "txn_date": t_dt,
        "amount": round(random.uniform(65_000, 240_000), 2),
        "channel": random.choice(["web", "mobile_app"]),
        "city": "Dubai" if m_country == "UAE" else ("London" if m_country == "UK" else "Valletta"),
        "country": m_country,
        "status": random.choices(["approved", "declined"], weights=[0.75, 0.25])[0],
        "is_fraud": 1,
    })

# Fraud Pattern 2: Sudden huge amount (> 2.3x monthly income) (9 txns)
for i, cid in enumerate([2, 6, 11, 17, 23, 27, 31, 36, 40]):
    c = cust_map[cid]
    income = float(c["monthly_income"])
    t_dt = dt.datetime(2026, 11, 2, 1, 15, 0) + dt.timedelta(days=i * 5, minutes=random.randint(0, 90))
    txns.append({
        "customer_id": cid,
        "merchant_id": random.choice([12, 13, 15]),
        "txn_date": t_dt,
        "amount": round(income * random.uniform(2.3, 3.6), 2),
        "channel": "web",
        "city": c["city"],
        "country": "Pakistan",
        "status": "approved",
        "is_fraud": 1,
    })

# Fraud Pattern 3: Repeat declined attempts on stolen card (8 txns across 2 customers)
for cid, base_day in [(12, 18), (25, 28)]:
    c = cust_map[cid]
    base_dt = dt.datetime(2026, 11, base_day, 23, 5, 0)
    for k in range(4):
        txns.append({
            "customer_id": cid,
            "merchant_id": random.choice([13, 14]),
            "txn_date": base_dt + dt.timedelta(minutes=k * 7),
            "amount": round(random.uniform(35_000, 95_000), 2),
            "channel": "web",
            "city": c["city"],
            "country": "Pakistan",
            "status": "declined",
            "is_fraud": 1,
        })

# Fraud Pattern 4: 3 impossible-travel pairs (6 txns: PK -> UK/UAE within 35 min)
pairs = [
    (5,  "Karachi",   "Pakistan", "London", "UK",  25),
    (19, "Lahore",    "Pakistan", "Dubai",  "UAE", 32),
    (33, "Islamabad", "Pakistan", "Dubai",  "UAE", 28),
]
for idx, (cid, c1, co1, c2, co2, mins) in enumerate(pairs):
    t1 = dt.datetime(2026, 12, 4 + idx * 4, 15, 10, 0)
    txns.append({
        "customer_id": cid, "merchant_id": 3, "txn_date": t1,
        "amount": round(random.uniform(3_500, 8_000), 2),
        "channel": "card_present", "city": c1, "country": co1, "status": "approved", "is_fraud": 1,
    })
    txns.append({
        "customer_id": cid, "merchant_id": 15, "txn_date": t1 + dt.timedelta(minutes=mins),
        "amount": round(random.uniform(120_000, 210_000), 2),
        "channel": "card_present", "city": c2, "country": co2, "status": "approved", "is_fraud": 1,
    })

txns.sort(key=lambda x: x["txn_date"])
for i, t in enumerate(txns, start=1):
    t["txn_id"] = i

# Save CSVs (great for Excel & Pandas)
with open(os.path.join(DATA_DIR, "customers.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["customer_id", "full_name", "city", "account_type", "monthly_income"])
    w.writeheader()
    w.writerows(customers)

with open(os.path.join(DATA_DIR, "merchants.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["merchant_id", "merchant_name", "category", "country", "is_high_risk"])
    w.writeheader()
    w.writerows(merchants)

with open(os.path.join(DATA_DIR, "transactions.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(
        f,
        fieldnames=["txn_id", "customer_id", "merchant_id", "txn_date", "amount", "channel", "city", "country", "status", "is_fraud"],
    )
    w.writeheader()
    for t in txns:
        row = dict(t)
        row["txn_date"] = t["txn_date"].strftime("%Y-%m-%d %H:%M:%S")
        row["amount"] = f"{t['amount']:.2f}"
        w.writerow(row)

# Save MySQL INSERT script
with open(SQL_OUT, "w", encoding="utf-8") as f:
    f.write("-- Seed data matching data/*.csv (40 customers, 15 merchants, 500 transactions)\n")
    f.write("USE banking_fraud_simple;\n\n")

    f.write("INSERT INTO customers (customer_id, full_name, city, account_type, monthly_income) VALUES\n")
    f.write(",\n".join(
        f"({c['customer_id']}, {sql_str(c['full_name'])}, {sql_str(c['city'])}, {sql_str(c['account_type'])}, {c['monthly_income']})"
        for c in customers
    ) + ";\n\n")

    f.write("INSERT INTO merchants (merchant_id, merchant_name, category, country, is_high_risk) VALUES\n")
    f.write(",\n".join(
        f"({m['merchant_id']}, {sql_str(m['merchant_name'])}, {sql_str(m['category'])}, {sql_str(m['country'])}, {m['is_high_risk']})"
        for m in merchants
    ) + ";\n\n")

    for start in range(0, len(txns), 250):
        batch = txns[start:start + 250]
        f.write("INSERT INTO transactions (txn_id, customer_id, merchant_id, txn_date, amount, channel, city, country, status, is_fraud) VALUES\n")
        f.write(",\n".join(
            f"({t['txn_id']}, {t['customer_id']}, {t['merchant_id']}, {sql_str(t['txn_date'].strftime('%Y-%m-%d %H:%M:%S'))}, "
            f"{t['amount']:.2f}, {sql_str(t['channel'])}, {sql_str(t['city'])}, {sql_str(t['country'])}, {sql_str(t['status'])}, {t['is_fraud']})"
            for t in batch
        ) + ";\n\n")

print(f"Generated: {len(customers)} customers, {len(merchants)} merchants, {len(txns)} transactions ({sum(t['is_fraud'] for t in txns)} fraud).")
