"""
Function signatures every tab depends on.
stub_backend.py and live_backend.py both implement this same contract —
tabs/ never know or care which one is plugged in.
"""

# ---------- Tab 1: Agent Orchestrator ----------
def get_agent_registry() -> list[dict]:
    """Return list of {name, status, description, endpoint} for all agents."""
    raise NotImplementedError

def get_recent_interactions(limit: int = 10) -> list[dict]:
    """Return recent cross-agent interaction log entries."""
    raise NotImplementedError


# ---------- Tab 2: Fraud Detection Agent ----------
def get_live_transactions(limit: int = 20) -> list[dict]:
    raise NotImplementedError

def score_transaction_fraud(transaction: dict) -> dict:
    """ML model + rule-based score. Returns {risk_score, is_anomaly, reasons, model_version}."""
    raise NotImplementedError

def get_fraud_alerts() -> list[dict]:
    raise NotImplementedError

def investigate_transaction(transaction_id: str) -> dict:
    """Agent Bricks investigation writeup for a flagged transaction."""
    raise NotImplementedError


# ---------- Tab 3: Credit Risk Agent ----------
def get_loan_applications() -> list[dict]:
    raise NotImplementedError

def calculate_credit_score(applicant: dict) -> dict:
    raise NotImplementedError

def predict_default_probability(applicant: dict) -> dict:
    """Uses ai_forecast()-style model. Returns {probability, confidence_interval}."""
    raise NotImplementedError

def get_shap_explanation(applicant_id: str) -> dict:
    """Returns {feature_names, shap_values, base_value} for explainability chart."""
    raise NotImplementedError


# ---------- Tab 4: Customer Service Agent ----------
def send_chat_message(session_id: str, message: str) -> str:
    """Conversational agent with tools. Returns assistant reply text."""
    raise NotImplementedError

def lookup_account(account_id: str) -> dict:
    raise NotImplementedError

def get_transaction_history(account_id: str, limit: int = 10) -> list[dict]:
    raise NotImplementedError

def get_product_recommendations(account_id: str) -> list[dict]:
    raise NotImplementedError


# ---------- Tab 5: Investment Advisory Agent ----------
def get_portfolio(account_id: str) -> dict:
    raise NotImplementedError

def analyze_portfolio_risk(account_id: str) -> dict:
    raise NotImplementedError

def get_rebalancing_recommendation(account_id: str) -> dict:
    raise NotImplementedError

def get_market_sentiment(tickers: list[str]) -> dict:
    """Uses ai_analyze_sentiment()-style function."""
    raise NotImplementedError


# ---------- Tab 6: Compliance Agent ----------
def screen_aml_transaction(transaction: dict) -> dict:
    raise NotImplementedError

def verify_kyc_document(document: dict) -> dict:
    """Uses ai_extract()-style function. Returns extracted fields + verification status."""
    raise NotImplementedError

def check_watchlist(name: str) -> dict:
    raise NotImplementedError

def generate_sar_report(case_id: str) -> dict:
    """Suspicious Activity Report generation."""
    raise NotImplementedError


# ---------- Tab 7: Genie Analytics Agent ----------
def ask_genie(question: str) -> dict:
    """Returns {summary, sql_query, rows, columns}."""
    raise NotImplementedError

def get_automated_insights() -> list[dict]:
    raise NotImplementedError


# ---------- Tab 8: Agent Performance Monitor ----------
def get_agent_metrics() -> list[dict]:
    """Returns per-agent {name, avg_response_ms, accuracy, cost_per_call, calls_today}."""
    raise NotImplementedError

def get_response_time_series(agent_name: str) -> list[dict]:
    raise NotImplementedError
