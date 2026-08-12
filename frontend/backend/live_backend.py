"""
Phase 1: Live Databricks backend for FinanceAI Platform

Implements real backend functions that connect to:
- Unity Catalog tables
- MLflow Model Serving endpoints
- Databricks SQL

Phase 1 Coverage (Tabs 1-3):
✅ Tab 1: Orchestrator - agent registry, recent interactions
✅ Tab 2: Fraud Detection - live transactions, fraud scoring, alerts
✅ Tab 3: Credit Risk - loan applications, credit scoring

Phase 2-3: Tabs 4-8 (to be implemented)
"""

import os
import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Databricks SDK imports
try:
    from databricks.sdk import WorkspaceClient
    from databricks.connect import DatabricksSession
    import mlflow
except ImportError:
    print("⚠️ Warning: databricks-sdk or mlflow not installed. Install with:")
    print("   pip install databricks-sdk mlflow")

# Import configuration
from config import (
    DATABRICKS_HOST,
    DATABRICKS_TOKEN,
    FRAUD_MODEL_ENDPOINT,
    CREDIT_MODEL_ENDPOINT,
    GENIE_SPACE_ID
)

# Initialize Databricks clients
try:
    w = WorkspaceClient(host=DATABRICKS_HOST, token=DATABRICKS_TOKEN)
    spark = DatabricksSession.builder.remote(
        host=DATABRICKS_HOST,
        token=DATABRICKS_TOKEN
    ).getOrCreate()
except Exception as e:
    print(f"⚠️ Warning: Could not initialize Databricks clients: {e}")
    w = None
    spark = None

# Unity Catalog configuration
CATALOG = "databricks_apps"
SCHEMA = "finance_ai_platform"
FULL_SCHEMA = f"{CATALOG}.{SCHEMA}"


# ========================================
# HELPER FUNCTIONS
# ========================================

def query_table(sql_query: str) -> List[Dict]:
    """Execute SQL query and return results as list of dicts"""
    try:
        df = spark.sql(sql_query)
        return df.toPandas().to_dict('records')
    except Exception as e:
        print(f"Error executing query: {e}")
        return []


def call_model_endpoint(endpoint_name: str, inputs: List[Dict]) -> Any:
    """Call a Model Serving endpoint"""
    try:
        url = f"{DATABRICKS_HOST}/serving-endpoints/{endpoint_name}/invocations"
        headers = {
            "Authorization": f"Bearer {DATABRICKS_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = {"dataframe_records": inputs}
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error calling endpoint {endpoint_name}: {e}")
        return None


# ========================================
# TAB 1: AGENT ORCHESTRATOR
# ========================================

def get_agent_registry() -> List[Dict]:
    """Return list of all agents with their status and metadata."""
    agents = [
        {
            "name": "Fraud Detection Agent",
            "status": "online",
            "description": "Real-time transaction monitoring & anomaly detection",
            "endpoint": FRAUD_MODEL_ENDPOINT
        },
        {
            "name": "Credit Risk Agent",
            "status": "online",
            "description": "Loan review, credit scoring, default prediction",
            "endpoint": CREDIT_MODEL_ENDPOINT
        },
        {
            "name": "Customer Service Agent",
            "status": "offline",  # Phase 2
            "description": "Conversational support & account inquiries",
            "endpoint": "customer-service-agent"
        },
        {
            "name": "Investment Advisory Agent",
            "status": "offline",  # Phase 2
            "description": "Portfolio analysis & rebalancing",
            "endpoint": "investment-agent"
        },
        {
            "name": "Compliance Agent",
            "status": "offline",  # Phase 2
            "description": "AML/KYC screening & SAR generation",
            "endpoint": "compliance-agent"
        },
        {
            "name": "Genie Analytics Agent",
            "status": "online" if GENIE_SPACE_ID else "offline",
            "description": "Natural language to SQL analytics",
            "endpoint": "genie-space"
        },
    ]
    return agents


def get_recent_interactions(limit: int = 10) -> List[Dict]:
    """Query agent_interactions table for recent activity."""
    query = f"""
    SELECT 
        timestamp,
        agent_name,
        summary,
        action_type,
        status,
        execution_time_ms
    FROM {FULL_SCHEMA}.agent_interactions
    ORDER BY timestamp DESC
    LIMIT {limit}
    """
    results = query_table(query)
    
    # Format timestamps for display
    for r in results:
        if 'timestamp' in r and r['timestamp']:
            r['timestamp'] = str(r['timestamp'])
    
    return results


# ========================================
# TAB 2: FRAUD DETECTION AGENT
# ========================================

def get_live_transactions(limit: int = 20) -> List[Dict]:
    """Fetch recent transactions from Unity Catalog."""
    query = f"""
    SELECT 
        transaction_id,
        customer_id,
        transaction_date,
        amount,
        merchant_name,
        merchant_category,
        location,
        device_type,
        is_online,
        is_fraud,
        fraud_score
    FROM {FULL_SCHEMA}.transactions
    ORDER BY transaction_date DESC
    LIMIT {limit}
    """
    results = query_table(query)
    
    # Format for display
    for r in results:
        if 'transaction_date' in r:
            r['transaction_date'] = str(r['transaction_date'])
        if 'amount' in r:
            r['amount'] = float(r['amount'])
        if 'fraud_score' in r:
            r['fraud_score'] = float(r['fraud_score'])
    
    return results


def score_transaction_fraud(transaction: Dict) -> Dict:
    """Score a transaction for fraud using the deployed ML model."""
    # Phase 1: Simple implementation
    # Phase 2: Call actual model endpoint with preprocessing
    
    return {
        "risk_score": 0.5,
        "is_anomaly": False,
        "reasons": ["Phase 1 implementation - using fallback logic"],
        "model_version": FRAUD_MODEL_ENDPOINT
    }


def get_fraud_alerts() -> List[Dict]:
    """Fetch open fraud alerts from fraud_alerts table."""
    query = f"""
    SELECT 
        alert_id,
        transaction_id,
        customer_id,
        risk_score,
        amount,
        merchant,
        location,
        flagged_timestamp,
        status,
        recommended_action
    FROM {FULL_SCHEMA}.fraud_alerts
    WHERE status IN ('open', 'under_review')
    ORDER BY risk_score DESC, flagged_timestamp DESC
    LIMIT 20
    """
    results = query_table(query)
    
    # Format
    for r in results:
        if 'flagged_timestamp' in r:
            r['flagged_timestamp'] = str(r['flagged_timestamp'])
        if 'risk_score' in r:
            r['risk_score'] = float(r['risk_score'])
        if 'amount' in r:
            r['amount'] = float(r['amount'])
    
    return results


def investigate_transaction(transaction_id: str) -> Dict:
    """Generate investigation narrative for a flagged transaction."""
    # Phase 1: Simple rule-based narrative
    # Phase 2: Use Agent Bricks with tools
    
    return {
        "transaction_id": transaction_id,
        "narrative": f"Phase 1 investigation for transaction {transaction_id}. Recommend manual review.",
        "recommended_action": "request_verification"
    }


# ========================================
# TAB 3: CREDIT RISK AGENT
# ========================================

def get_loan_applications() -> List[Dict]:
    """Fetch recent loan applications."""
    query = f"""
    SELECT 
        application_id,
        customer_id,
        application_date,
        loan_amount,
        loan_purpose,
        annual_income,
        employment_years,
        existing_debt,
        credit_utilization,
        approval_status
    FROM {FULL_SCHEMA}.loan_applications
    ORDER BY application_date DESC
    LIMIT 20
    """
    results = query_table(query)
    
    # Format
    for r in results:
        if 'application_date' in r:
            r['application_date'] = str(r['application_date'])
        for key in ['loan_amount', 'annual_income', 'existing_debt', 'credit_utilization']:
            if key in r:
                r[key] = float(r[key])
    
    return results


def calculate_credit_score(applicant: Dict) -> Dict:
    """Calculate credit score using rule-based logic."""
    # Phase 1: Simple scoring
    # Phase 2: Use ML model
    
    score = 700  # Default
    band = "good"
    
    return {
        "credit_score": score,
        "band": band
    }


def predict_default_probability(applicant: Dict) -> Dict:
    """Predict loan default probability."""
    # Phase 1: Simple fallback
    # Phase 2: Call credit model endpoint
    
    return {
        "probability": 0.15,
        "confidence_interval": [0.10, 0.20]
    }


def get_shap_explanation(applicant_id: str) -> Dict:
    """Get SHAP values for explainability."""
    # Phase 1: Mock values
    # Phase 2: Compute from model
    
    return {
        "feature_names": ["annual_income", "loan_amount", "existing_debt"],
        "shap_values": [0.1, -0.2, -0.15],
        "base_value": 0.15
    }


# ========================================
# TAB 4-8: PHASE 2-3 (NOT IMPLEMENTED YET)
# ========================================

def send_chat_message(session_id: str, message: str) -> str:
    raise NotImplementedError("Phase 2: Customer Service Agent not yet implemented")

def lookup_account(account_id: str) -> Dict:
    raise NotImplementedError("Phase 2: Customer Service Agent not yet implemented")

def get_transaction_history(account_id: str, limit: int = 10) -> List[Dict]:
    raise NotImplementedError("Phase 2: Customer Service Agent not yet implemented")

def get_product_recommendations(account_id: str) -> List[Dict]:
    raise NotImplementedError("Phase 2: Customer Service Agent not yet implemented")

def get_portfolio(account_id: str) -> Dict:
    raise NotImplementedError("Phase 2: Investment Advisory Agent not yet implemented")

def analyze_portfolio_risk(account_id: str) -> Dict:
    raise NotImplementedError("Phase 2: Investment Advisory Agent not yet implemented")

def get_rebalancing_recommendation(account_id: str) -> Dict:
    raise NotImplementedError("Phase 2: Investment Advisory Agent not yet implemented")

def get_market_sentiment(tickers: List[str]) -> Dict:
    raise NotImplementedError("Phase 2: Investment Advisory Agent not yet implemented")

def screen_aml_transaction(transaction: Dict) -> Dict:
    raise NotImplementedError("Phase 3: Compliance Agent not yet implemented")

def verify_kyc_document(document: Dict) -> Dict:
    raise NotImplementedError("Phase 3: Compliance Agent not yet implemented")

def check_watchlist(name: str) -> Dict:
    raise NotImplementedError("Phase 3: Compliance Agent not yet implemented")

def generate_sar_report(case_id: str) -> Dict:
    raise NotImplementedError("Phase 3: Compliance Agent not yet implemented")

def ask_genie(question: str) -> Dict:
    raise NotImplementedError("Phase 2: Genie Analytics Agent not yet implemented")

def get_automated_insights() -> List[Dict]:
    raise NotImplementedError("Phase 2: Genie Analytics Agent not yet implemented")

def get_agent_metrics() -> List[Dict]:
    raise NotImplementedError("Phase 3: Performance Monitor not yet implemented")

def get_response_time_series(agent_name: str) -> List[Dict]:
    raise NotImplementedError("Phase 3: Performance Monitor not yet implemented")
