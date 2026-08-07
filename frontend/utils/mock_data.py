"""Shared fake data generators used by backend/stub_backend.py."""
import random
from datetime import datetime, timedelta

random.seed(42)

AGENT_NAMES = [
    "Fraud Detection Agent",
    "Credit Risk Agent",
    "Customer Service Agent",
    "Investment Advisory Agent",
    "Compliance Agent",
    "Genie Analytics Agent",
]


def random_timestamp(days_back: int = 7) -> str:
    dt = datetime.now() - timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def random_transaction() -> dict:
    return {
        "transaction_id": f"TXN{random.randint(100000, 999999)}",
        "account_id": f"ACC{random.randint(1000, 9999)}",
        "amount": round(random.uniform(5, 15000), 2),
        "merchant": random.choice(["Amazon", "Walmart", "Shell Gas", "Unknown POS", "Wire Transfer", "ATM Withdrawal"]),
        "location": random.choice(["New York, US", "Lagos, NG", "London, UK", "Kolkata, IN", "Unknown"]),
        "timestamp": random_timestamp(1),
        "channel": random.choice(["card_present", "online", "wire", "atm"]),
    }


def random_applicant() -> dict:
    return {
        "applicant_id": f"APP{random.randint(1000, 9999)}",
        "name": random.choice(["A. Sharma", "J. Smith", "M. Chen", "R. Patel", "L. Garcia"]),
        "annual_income": random.randint(30000, 180000),
        "loan_amount": random.randint(5000, 500000),
        "loan_purpose": random.choice(["home", "auto", "personal", "business"]),
        "existing_debt": random.randint(0, 50000),
        "employment_years": round(random.uniform(0.5, 20), 1),
    }
