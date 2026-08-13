"""
Central configuration. Loaded once, imported everywhere.
Stage A (isolated frontend): none of this is used yet.
Stage B (live backend): these map to your Databricks workspace resources.
"""
import os
from dotenv import load_dotenv

load_dotenv()

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST", "")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN", "")

GENIE_SPACE_ID = os.getenv("GENIE_SPACE_ID", "")

# Model serving endpoint names (one per agent, adjust to match your workspace)
# These are the logical serving-endpoint names in Databricks (used by the admin API)
FRAUD_MODEL_ENDPOINT = os.getenv("FRAUD_MODEL_ENDPOINT", "fraud-detection-endpoint")
CREDIT_MODEL_ENDPOINT = os.getenv("CREDIT_MODEL_ENDPOINT", "credit-risk-endpoint")

# Optional: full invocation URLs (if you prefer using the complete URL instead of
# constructing it from DATABRICKS_HOST + /serving-endpoints/{name}/invocations)
# Example: https://dbc-b928ecd3-26ff.cloud.databricks.com/serving-endpoints/fraud-detection-endpoint/invocations
FRAUD_MODEL_INVOCATION_URL = os.getenv("FRAUD_MODEL_INVOCATION_URL", "")
CREDIT_MODEL_INVOCATION_URL = os.getenv("CREDIT_MODEL_INVOCATION_URL", "")

# Agent Bricks / serving endpoint names
FRAUD_AGENT_ENDPOINT = os.getenv("FRAUD_AGENT_ENDPOINT", "fraud-agent")
CREDIT_AGENT_ENDPOINT = os.getenv("CREDIT_AGENT_ENDPOINT", "credit-agent")
CUSTOMER_SERVICE_AGENT_ENDPOINT = os.getenv("CUSTOMER_SERVICE_AGENT_ENDPOINT", "customer-service-agent")
INVESTMENT_AGENT_ENDPOINT = os.getenv("INVESTMENT_AGENT_ENDPOINT", "investment-agent")
COMPLIANCE_AGENT_ENDPOINT = os.getenv("COMPLIANCE_AGENT_ENDPOINT", "compliance-agent")

# Toggle: "stub" for offline dev, "live" once Databricks quota/access is available
BACKEND_MODE = os.getenv("BACKEND_MODE", "stub")
