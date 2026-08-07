"""
Stage A: Mock implementations of every function in interfaces.py.
No network calls. Lets the whole UI be built and tested offline.
Swap to backend.live_backend in app.py once Databricks access is available.
"""
import random
import time
from utils.mock_data import random_transaction, random_applicant, random_timestamp, AGENT_NAMES


# ---------- Tab 1: Agent Orchestrator ----------
def get_agent_registry() -> list[dict]:
    descriptions = {
        "Fraud Detection Agent": "Real-time transaction monitoring & anomaly detection",
        "Credit Risk Agent": "Loan review, credit scoring, default prediction",
        "Customer Service Agent": "Conversational support & account inquiries",
        "Investment Advisory Agent": "Portfolio analysis & rebalancing",
        "Compliance Agent": "AML/KYC screening & SAR generation",
        "Genie Analytics Agent": "Natural language to SQL analytics",
    }
    return [
        {
            "name": name,
            "status": random.choice(["online", "online", "online", "degraded"]),
            "description": descriptions[name],
            "endpoint": name.lower().replace(" ", "-"),
        }
        for name in AGENT_NAMES
    ]


def get_recent_interactions(limit: int = 10) -> list[dict]:
    return [
        {
            "timestamp": random_timestamp(2),
            "agent": random.choice(AGENT_NAMES),
            "summary": random.choice([
                "Flagged transaction TXN482910 for review",
                "Approved loan application APP4821",
                "Answered balance inquiry for ACC3021",
                "Generated portfolio rebalancing suggestion",
                "Completed KYC verification",
                "Answered natural language query on Q3 revenue",
            ]),
        }
        for _ in range(limit)
    ]


# ---------- Tab 2: Fraud Detection Agent ----------
def get_live_transactions(limit: int = 20) -> list[dict]:
    return [random_transaction() for _ in range(limit)]


def score_transaction_fraud(transaction: dict) -> dict:
    time.sleep(0.3)
    score = round(random.uniform(0, 1), 3)
    return {
        "risk_score": score,
        "is_anomaly": score > 0.7,
        "reasons": random.sample([
            "Unusual location for account",
            "Amount exceeds typical spending pattern",
            "High-velocity transactions detected",
            "New merchant category for this account",
        ], k=2),
        "model_version": "fraud-xgb-v3.2",
    }


def get_fraud_alerts() -> list[dict]:
    alerts = []
    for _ in range(8):
        txn = random_transaction()
        txn["risk_score"] = round(random.uniform(0.7, 0.99), 3)
        txn["status"] = random.choice(["open", "under_review", "resolved"])
        alerts.append(txn)
    return alerts


def investigate_transaction(transaction_id: str) -> dict:
    time.sleep(0.4)
    return {
        "transaction_id": transaction_id,
        "narrative": (
            f"[stub] Transaction {transaction_id} shows a location mismatch relative to the "
            "account's typical spending region and occurred within a high-velocity burst of "
            "similar transactions. Recommend manual review before clearing."
        ),
        "recommended_action": random.choice(["freeze_account", "request_verification", "clear"]),
    }


# ---------- Tab 3: Credit Risk Agent ----------
def get_loan_applications() -> list[dict]:
    return [random_applicant() for _ in range(15)]


def calculate_credit_score(applicant: dict) -> dict:
    time.sleep(0.2)
    score = random.randint(550, 820)
    return {"credit_score": score, "band": "excellent" if score > 740 else "good" if score > 670 else "fair"}


def predict_default_probability(applicant: dict) -> dict:
    time.sleep(0.3)
    prob = round(random.uniform(0.01, 0.4), 3)
    return {"probability": prob, "confidence_interval": [max(0, prob - 0.05), prob + 0.05]}


def get_shap_explanation(applicant_id: str) -> dict:
    features = ["annual_income", "loan_amount", "existing_debt", "employment_years", "credit_utilization"]
    return {
        "feature_names": features,
        "shap_values": [round(random.uniform(-0.3, 0.3), 3) for _ in features],
        "base_value": 0.15,
    }


# ---------- Tab 4: Customer Service Agent ----------
def send_chat_message(session_id: str, message: str) -> str:
    time.sleep(0.4)
    return f"[stub] Thanks for your message: \"{message}\". Here's a mock response — I can check your balance, recent transactions, or recommend products."


def lookup_account(account_id: str) -> dict:
    return {
        "account_id": account_id,
        "holder_name": "J. Smith",
        "balance": round(random.uniform(500, 50000), 2),
        "account_type": random.choice(["checking", "savings", "credit"]),
        "opened_date": "2019-03-14",
    }


def get_transaction_history(account_id: str, limit: int = 10) -> list[dict]:
    return [random_transaction() for _ in range(limit)]


def get_product_recommendations(account_id: str) -> list[dict]:
    return [
        {"product": "High-Yield Savings", "reason": "Idle balance detected in checking"},
        {"product": "Travel Rewards Card", "reason": "Frequent international transactions"},
        {"product": "Auto Loan Pre-Approval", "reason": "Recent dealership inquiries"},
    ]


# ---------- Tab 5: Investment Advisory Agent ----------
def get_portfolio(account_id: str) -> dict:
    holdings = ["AAPL", "MSFT", "VTI", "BND", "GOOGL"]
    return {
        "account_id": account_id,
        "total_value": round(random.uniform(50000, 500000), 2),
        "holdings": [
            {"ticker": t, "allocation_pct": round(random.uniform(5, 30), 1), "value": round(random.uniform(5000, 100000), 2)}
            for t in holdings
        ],
    }


def analyze_portfolio_risk(account_id: str) -> dict:
    return {
        "risk_level": random.choice(["conservative", "moderate", "aggressive"]),
        "volatility_score": round(random.uniform(0.1, 0.9), 2),
        "diversification_score": round(random.uniform(0.4, 0.95), 2),
    }


def get_rebalancing_recommendation(account_id: str) -> dict:
    return {
        "recommendation": "[stub] Reduce equity exposure by 8% and increase bond allocation to align with moderate risk profile.",
        "suggested_trades": [
            {"action": "sell", "ticker": "AAPL", "pct": 5},
            {"action": "buy", "ticker": "BND", "pct": 8},
        ],
    }


def get_market_sentiment(tickers: list[str]) -> dict:
    return {
        t: {"sentiment": random.choice(["bullish", "neutral", "bearish"]), "score": round(random.uniform(-1, 1), 2)}
        for t in tickers
    }


# ---------- Tab 6: Compliance Agent ----------
def screen_aml_transaction(transaction: dict) -> dict:
    time.sleep(0.3)
    return {
        "flagged": random.choice([True, False, False]),
        "risk_factors": random.sample(["high_risk_country", "structuring_pattern", "pep_match", "cash_intensive"], k=2),
    }


def verify_kyc_document(document: dict) -> dict:
    time.sleep(0.4)
    return {
        "extracted_fields": {"name": "J. Smith", "dob": "1985-04-12", "id_number": "XXX-XX-4821"},
        "verification_status": random.choice(["verified", "needs_review"]),
    }


def check_watchlist(name: str) -> dict:
    return {"name": name, "match_found": False, "closest_matches": []}


def generate_sar_report(case_id: str) -> dict:
    return {
        "case_id": case_id,
        "report_summary": "[stub] Suspicious Activity Report generated summarizing flagged transaction pattern and rationale for filing.",
        "status": "draft",
    }


# ---------- Tab 7: Genie Analytics Agent ----------
def ask_genie(question: str) -> dict:
    time.sleep(0.5)
    return {
        "summary": f"[stub] Based on the data, here's the answer to: \"{question}\"",
        "sql_query": "SELECT region, SUM(revenue) FROM sales GROUP BY region ORDER BY 2 DESC",
        "columns": ["region", "revenue"],
        "rows": [
            {"region": "North America", "revenue": 4820000},
            {"region": "EMEA", "revenue": 3110000},
            {"region": "APAC", "revenue": 2750000},
        ],
    }


def get_automated_insights() -> list[dict]:
    return [
        {"title": "Revenue up 12% QoQ", "detail": "Driven primarily by North America region"},
        {"title": "Fraud rate down 0.3%", "detail": "New model version reduced false positives"},
        {"title": "Loan approval rate stable", "detail": "No significant shift vs last quarter"},
    ]


# ---------- Tab 8: Agent Performance Monitor ----------
def get_agent_metrics() -> list[dict]:
    return [
        {
            "name": name,
            "avg_response_ms": random.randint(150, 1200),
            "accuracy": round(random.uniform(0.85, 0.99), 3),
            "cost_per_call": round(random.uniform(0.001, 0.05), 4),
            "calls_today": random.randint(50, 5000),
        }
        for name in AGENT_NAMES
    ]


def get_response_time_series(agent_name: str) -> list[dict]:
    return [
        {"hour": h, "avg_response_ms": random.randint(150, 1200)}
        for h in range(24)
    ]
