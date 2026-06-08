"""
Mock Transaction Data — Retail Banking
Customer: Arjun Sharma | Account: HDFC-XXXX-4521
"""

from datetime import datetime, timedelta
import random

def get_mock_transactions():
    """Returns a list of mock bank transactions for the last 3 months."""
    
    base_date = datetime(2026, 6, 1)
    
    transactions = [
        # June 2026
        {"id": "T001", "date": "2026-06-01", "description": "Swiggy Food Order", "amount": -450, "category": "Food", "month": "June"},
        {"id": "T002", "date": "2026-06-02", "description": "Salary Credit - XDOSO Tech", "amount": 85000, "category": "Income", "month": "June"},
        {"id": "T003", "date": "2026-06-03", "description": "Netflix Subscription", "amount": -649, "category": "Entertainment", "month": "June"},
        {"id": "T004", "date": "2026-06-04", "description": "Zomato Food Order", "amount": -780, "category": "Food", "month": "June"},
        {"id": "T005", "date": "2026-06-05", "description": "Bangalore Metro Recharge", "amount": -500, "category": "Travel", "month": "June"},
        {"id": "T006", "date": "2026-06-06", "description": "Amazon Shopping", "amount": -3200, "category": "Shopping", "month": "June"},
        {"id": "T007", "date": "2026-06-07", "description": "Electricity Bill - BESCOM", "amount": -1850, "category": "Bills", "month": "June"},
        {"id": "T008", "date": "2026-06-08", "description": "Cafe Coffee Day", "amount": -320, "category": "Food", "month": "June"},
        {"id": "T009", "date": "2026-06-09", "description": "Ola Cab Ride", "amount": -250, "category": "Travel", "month": "June"},
        {"id": "T010", "date": "2026-06-10", "description": "Myntra Shopping", "amount": -2100, "category": "Shopping", "month": "June"},
        {"id": "T011", "date": "2026-06-11", "description": "Zomato Food Order", "amount": -1200, "category": "Food", "month": "June"},
        {"id": "T012", "date": "2026-06-12", "description": "Spotify Premium", "amount": -119, "category": "Entertainment", "month": "June"},
        {"id": "T013", "date": "2026-06-13", "description": "Rent Payment", "amount": -22000, "category": "Bills", "month": "June"},
        {"id": "T014", "date": "2026-06-14", "description": "BookMyShow - Movie", "amount": -850, "category": "Entertainment", "month": "June"},
        {"id": "T015", "date": "2026-06-15", "description": "Swiggy Food Order", "amount": -650, "category": "Food", "month": "June"},

        # May 2026
        {"id": "T016", "date": "2026-05-01", "description": "Salary Credit - XDOSO Tech", "amount": 85000, "category": "Income", "month": "May"},
        {"id": "T017", "date": "2026-05-03", "description": "Swiggy Food Order", "amount": -380, "category": "Food", "month": "May"},
        {"id": "T018", "date": "2026-05-05", "description": "IndiGo Flight - Chennai", "amount": -4500, "category": "Travel", "month": "May"},
        {"id": "T019", "date": "2026-05-07", "description": "Netflix Subscription", "amount": -649, "category": "Entertainment", "month": "May"},
        {"id": "T020", "date": "2026-05-10", "description": "Electricity Bill - BESCOM", "amount": -1650, "category": "Bills", "month": "May"},
        {"id": "T021", "date": "2026-05-12", "description": "Amazon Shopping", "amount": -5800, "category": "Shopping", "month": "May"},
        {"id": "T022", "date": "2026-05-13", "description": "Rent Payment", "amount": -22000, "category": "Bills", "month": "May"},
        {"id": "T023", "date": "2026-05-15", "description": "Zomato Food Order", "amount": -920, "category": "Food", "month": "May"},
        {"id": "T024", "date": "2026-05-18", "description": "Uber Cab", "amount": -380, "category": "Travel", "month": "May"},
        {"id": "T025", "date": "2026-05-20", "description": "Dominos Pizza", "amount": -750, "category": "Food", "month": "May"},
        {"id": "T026", "date": "2026-05-22", "description": "Spotify Premium", "amount": -119, "category": "Entertainment", "month": "May"},
        {"id": "T027", "date": "2026-05-25", "description": "Flipkart Shopping", "amount": -1800, "category": "Shopping", "month": "May"},
        {"id": "T028", "date": "2026-05-28", "description": "BookMyShow - Concert", "amount": -2500, "category": "Entertainment", "month": "May"},

        # April 2026
        {"id": "T029", "date": "2026-04-01", "description": "Salary Credit - XDOSO Tech", "amount": 85000, "category": "Income", "month": "April"},
        {"id": "T030", "date": "2026-04-03", "description": "Swiggy Food Order", "amount": -420, "category": "Food", "month": "April"},
        {"id": "T031", "date": "2026-04-05", "description": "Netflix Subscription", "amount": -649, "category": "Entertainment", "month": "April"},
        {"id": "T032", "date": "2026-04-08", "description": "Electricity Bill - BESCOM", "amount": -1720, "category": "Bills", "month": "April"},
        {"id": "T033", "date": "2026-04-10", "description": "Rent Payment", "amount": -22000, "category": "Bills", "month": "April"},
        {"id": "T034", "date": "2026-04-12", "description": "Amazon Shopping", "amount": -2400, "category": "Shopping", "month": "April"},
        {"id": "T035", "date": "2026-04-15", "description": "Zomato Food Order", "amount": -680, "category": "Food", "month": "April"},
        {"id": "T036", "date": "2026-04-18", "description": "Spotify Premium", "amount": -119, "category": "Entertainment", "month": "April"},
        {"id": "T037", "date": "2026-04-20", "description": "Ola Cab Ride", "amount": -180, "category": "Travel", "month": "April"},
        {"id": "T038", "date": "2026-04-22", "description": "Cafe Coffee Day", "amount": -280, "category": "Food", "month": "April"},
        {"id": "T039", "date": "2026-04-25", "description": "Myntra Shopping", "amount": -1500, "category": "Shopping", "month": "April"},
        {"id": "T040", "date": "2026-04-28", "description": "BookMyShow - Movie", "amount": -600, "category": "Entertainment", "month": "April"},
    ]
    
    return transactions
