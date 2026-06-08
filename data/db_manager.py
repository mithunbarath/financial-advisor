"""
Database Manager Module
=======================
Handles generation of Kaggle-modeled transaction CSV data and 
manages the SQLite database engine.
"""

import os
import csv
import sqlite3
from datetime import datetime, timedelta
import random

DB_PATH = os.path.join(os.path.dirname(__file__), "finance.db")
CSV_PATH = os.path.join(os.path.dirname(__file__), "banking_transactions.csv")

def generate_mock_csv():
    """
    Generates a realistic 6-month transaction dataset.
    Saves to banking_transactions.csv.
    """
    random.seed(42)  # For deterministic generation
    
    headers = ["Transaction_ID", "Date", "Description", "Amount", "Category", "Account_No", "Transaction_Type"]
    
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 6, 15)
    
    transactions = []
    txn_counter = 1
    
    # Static regular monthly transactions
    current_date = start_date
    while current_date <= end_date:
        year = current_date.year
        month = current_date.month
        month_str = current_date.strftime("%B")
        
        # 1. Salary Credit (1st of month)
        salary_date = datetime(year, month, 1)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": salary_date.strftime("%Y-%m-%d"),
            "Description": "Salary Credit - XDOSO Tech",
            "Amount": 85000.0,
            "Category": "Income",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "credit"
        })
        txn_counter += 1
        
        # 2. Rent Payment (5th of month)
        rent_date = datetime(year, month, 5)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": rent_date.strftime("%Y-%m-%d"),
            "Description": "Monthly Rent Payment",
            "Amount": -22000.0,
            "Category": "Bills",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1
        
        # 3. SIP Mutual Fund Investment (10th of month)
        sip_date = datetime(year, month, 10)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": sip_date.strftime("%Y-%m-%d"),
            "Description": "SIP - HDFC Nifty 50 Index Fund",
            "Amount": -10000.0,
            "Category": "Investment",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1
        
        # 4. Netflix Subscription (3rd of month)
        netflix_date = datetime(year, month, 3)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": netflix_date.strftime("%Y-%m-%d"),
            "Description": "Netflix India Subscription",
            "Amount": -649.0,
            "Category": "Entertainment",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1

        # 5. Spotify Premium (12th of month)
        spotify_date = datetime(year, month, 12)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": spotify_date.strftime("%Y-%m-%d"),
            "Description": "Spotify Premium Family",
            "Amount": -179.0,
            "Category": "Entertainment",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1

        # 6. YouTube Premium (25th of month)
        yt_date = datetime(year, month, 25)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": yt_date.strftime("%Y-%m-%d"),
            "Description": "YouTube Premium Family",
            "Amount": -189.0,
            "Category": "Entertainment",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1

        # 7. Electricity Bill (BESCOM) (18th of month)
        elec_amount = -1500 - (random.random() * 800)  # Between -1500 and -2300
        elec_date = datetime(year, month, 18)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": elec_date.strftime("%Y-%m-%d"),
            "Description": "Electricity Bill - BESCOM",
            "Amount": round(elec_amount, 2),
            "Category": "Bills",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1

        # 8. Mobile Bill (Jio) (22th of month)
        jio_date = datetime(year, month, 22)
        transactions.append({
            "Transaction_ID": f"TXN{txn_counter:04d}",
            "Date": jio_date.strftime("%Y-%m-%d"),
            "Description": "Jio Mobile Postpaid",
            "Amount": -719.0,
            "Category": "Bills",
            "Account_No": "HDFC-XXXX-4521",
            "Transaction_Type": "debit"
        })
        txn_counter += 1
        
        # Advance to next month
        if month == 12:
            current_date = datetime(year + 1, 1, 1)
        else:
            current_date = datetime(year, month + 1, 1)

    # Let's generate variable transactions (Food, Travel, Shopping, Entertainment)
    # We will loop day by day and generate transactions randomly
    current_date = start_date
    while current_date <= end_date:
        # Avoid generating too many transactions on regular monthly billing days to look natural
        day = current_date.day
        
        # Food transactions (Swiggy, Zomato, CCD, EatFit, etc.)
        # High probability on weekends (Friday, Saturday, Sunday)
        weekday = current_date.weekday()
        food_prob = 0.6 if weekday in [4, 5, 6] else 0.3
        if random.random() < food_prob:
            merchant = random.choice(["Swiggy Food Delivery", "Zomato Restaurant Delivery", "Cafe Coffee Day", "Dominos Pizza", "Starbucks Coffee"])
            # Specific overspend spike in June and May for Food
            amount_range = (400, 1500) if current_date.month in [5, 6] else (200, 600)
            amount = -random.randint(*amount_range)
            transactions.append({
                "Transaction_ID": f"TXN{txn_counter:04d}",
                "Date": current_date.strftime("%Y-%m-%d"),
                "Description": merchant,
                "Amount": float(amount),
                "Category": "Food",
                "Account_No": "HDFC-XXXX-4521",
                "Transaction_Type": "debit"
            })
            txn_counter += 1

        # Travel transactions (Uber, Ola, Namma Metro, Fuel)
        travel_prob = 0.4 if weekday in [0, 4] else 0.2  # Monday / Friday commute
        if random.random() < travel_prob:
            merchant = random.choice(["Uber India Cabs", "Ola Ride", "Namma Metro Bangalore", "Shell Fuel Station"])
            amount = -random.randint(100, 800) if "Fuel" in merchant else -random.randint(50, 400)
            transactions.append({
                "Transaction_ID": f"TXN{txn_counter:04d}",
                "Date": current_date.strftime("%Y-%m-%d"),
                "Description": merchant,
                "Amount": float(amount),
                "Category": "Travel",
                "Account_No": "HDFC-XXXX-4521",
                "Transaction_Type": "debit"
            })
            txn_counter += 1

        # Shopping transactions (Amazon, Flipkart, Myntra, Zepto, BigBasket)
        # Random shopping throughout the month
        shopping_prob = 0.15
        if random.random() < shopping_prob:
            merchant = random.choice(["Amazon Shopping", "Flipkart Online Store", "Myntra Fashion", "BigBasket Groceries", "Zepto Delivery"])
            amount = -random.randint(300, 6000)
            transactions.append({
                "Transaction_ID": f"TXN{txn_counter:04d}",
                "Date": current_date.strftime("%Y-%m-%d"),
                "Description": merchant,
                "Amount": float(amount),
                "Category": "Shopping",
                "Account_No": "HDFC-XXXX-4521",
                "Transaction_Type": "debit"
            })
            txn_counter += 1

        # Miscellaneous Entertainment (BookMyShow, Pubs, Concerts)
        # Mainly weekends
        ent_prob = 0.3 if weekday in [4, 5] else 0.05
        if random.random() < ent_prob:
            merchant = random.choice(["BookMyShow Movies", "Social Pub Bangalore", "Toit Brewery", "PVR Cinemas"])
            amount = -random.randint(400, 2500)
            transactions.append({
                "Transaction_ID": f"TXN{txn_counter:04d}",
                "Date": current_date.strftime("%Y-%m-%d"),
                "Description": merchant,
                "Amount": float(amount),
                "Category": "Entertainment",
                "Account_No": "HDFC-XXXX-4521",
                "Transaction_Type": "debit"
            })
            txn_counter += 1

        current_date += timedelta(days=1)

    # Sort transactions by date
    transactions.sort(key=lambda x: x["Date"])

    # Write to CSV
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(transactions)
    
    print(f"Generated {len(transactions)} mock transactions in CSV format at {CSV_PATH}")
    return transactions

def init_db(force_recreate=False):
    """
    Initializes the SQLite database.
    Creates table and loads data from CSV.
    """
    if force_recreate or not os.path.exists(DB_PATH) or not os.path.exists(CSV_PATH):
        generate_mock_csv()
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Drop existing tables
    cursor.execute("DROP TABLE IF EXISTS transactions")
    
    # Create transactions table
    cursor.execute("""
        CREATE TABLE transactions (
            transaction_id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            account_no TEXT NOT NULL,
            transaction_type TEXT NOT NULL
        )
    """)
    
    # Create indexes for optimization
    cursor.execute("CREATE INDEX idx_transactions_date ON transactions(date)")
    cursor.execute("CREATE INDEX idx_transactions_category ON transactions(category)")
    
    # Load from CSV
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cursor.execute("""
                INSERT INTO transactions (transaction_id, date, description, amount, category, account_no, transaction_type)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                row["Transaction_ID"],
                row["Date"],
                row["Description"],
                float(row["Amount"]),
                row["Category"],
                row["Account_No"],
                row["Transaction_Type"]
            ))
            
    conn.commit()
    cursor.execute("SELECT COUNT(*) FROM transactions")
    count = cursor.fetchone()[0]
    conn.close()
    
    print(f"Initialized SQLite database at {DB_PATH} with {count} records.")
    return DB_PATH

def get_connection():
    """Returns a connection to the SQLite database."""
    return sqlite3.connect(DB_PATH)

if __name__ == "__main__":
    init_db(force_recreate=True)
