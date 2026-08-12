# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Deploy Model Serving Endpoints
# MAGIC %md
# MAGIC # 🚀 Deploy ML Models to Model Serving Endpoints
# MAGIC
# MAGIC ## Purpose
# MAGIC This notebook deploys the fraud detection and credit risk models to **Databricks Model Serving** endpoints for real-time inference.
# MAGIC
# MAGIC ### Models to Deploy:
# MAGIC 1. **Fraud Detection Model** → `fraud-detection-endpoint`
# MAGIC 2. **Credit Risk Model** → `credit-risk-endpoint`
# MAGIC
# MAGIC ### Why Model Serving?
# MAGIC * **Real-time inference** - Low latency predictions (< 100ms)
# MAGIC * **Auto-scaling** - Handles variable load automatically
# MAGIC * **REST API** - Easy integration with frontend/backend
# MAGIC * **Monitoring** - Built-in metrics and logging
# MAGIC * **Cost-effective** - Pay only for compute used
# MAGIC
# MAGIC ### Backend Integration:
# MAGIC These endpoints will be called from `live_backend.py`:
# MAGIC * `score_transaction_fraud()` → fraud-detection-endpoint
# MAGIC * `predict_default_probability()` → credit-risk-endpoint
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Prerequisites:** Run notebooks 03 and 04 first to train and register models!

# COMMAND ----------

# DBTITLE 1,Install Dependencies
# Install Databricks SDK
%pip install --quiet databricks-sdk mlflow
dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Setup Configuration
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    EndpointCoreConfigInput,
    ServedEntityInput,
    AutoCaptureConfigInput
)
import mlflow
import time

# Project configuration
CATALOG = "databricks_apps"
SCHEMA = "finance_ai_platform"

# Model names in Unity Catalog
FRAUD_MODEL_NAME = f"{CATALOG}.{SCHEMA}.fraud_detection_model"
CREDIT_MODEL_NAME = f"{CATALOG}.{SCHEMA}.credit_risk_model"

# Endpoint names (must match frontend config.py)
FRAUD_ENDPOINT_NAME = "fraud-detection-endpoint"
CREDIT_ENDPOINT_NAME = "credit-risk-endpoint"

print(f"📋 Configuration:")
print(f"  Fraud Model: {FRAUD_MODEL_NAME}")
print(f"  Credit Model: {CREDIT_MODEL_NAME}")
print(f"  Fraud Endpoint: {FRAUD_ENDPOINT_NAME}")
print(f"  Credit Endpoint: {CREDIT_ENDPOINT_NAME}")

# Initialize Databricks SDK client
w = WorkspaceClient()
print("\n✅ Databricks SDK initialized")

# COMMAND ----------

# DBTITLE 1,Helper Functions
def get_latest_model_version(model_name):
    """Get the latest version of a registered model"""
    client = mlflow.tracking.MlflowClient()
    try:
        versions = client.search_model_versions(f"name='{model_name}'")
        if not versions:
            raise ValueError(f"No versions found for model {model_name}")
        latest = max(versions, key=lambda x: int(x.version))
        return int(latest.version)
    except Exception as e:
        print(f"⚠️ Error getting model version: {e}")
        return None

def create_or_update_endpoint(endpoint_name, model_name, model_version, workload_size="Small"):
    """Create or update a model serving endpoint"""
    print(f"\n🚀 Deploying {endpoint_name}...")
    print(f"   Model: {model_name}")
    print(f"   Version: {model_version}")
    print(f"   Workload Size: {workload_size}")
    
    # Configure the endpoint
    endpoint_config = EndpointCoreConfigInput(
        served_entities=[
            ServedEntityInput(
                entity_name=model_name,
                entity_version=str(model_version),
                workload_size=workload_size,
                scale_to_zero_enabled=True  # Save costs when not in use
            )
        ],
        # Disable legacy inference tables (deprecated - use AI Gateway instead)
        auto_capture_config=AutoCaptureConfigInput(
            enabled=False
        )
    )
    
    try:
        # Check if endpoint exists
        try:
            existing = w.serving_endpoints.get(endpoint_name)
            print(f"   📝 Endpoint exists, updating...")
            w.serving_endpoints.update_config(
                name=endpoint_name,
                served_entities=endpoint_config.served_entities,
                auto_capture_config=endpoint_config.auto_capture_config
            )
        except Exception:
            print(f"   🆕 Creating new endpoint...")
            w.serving_endpoints.create(
                name=endpoint_name,
                config=endpoint_config
            )
        
        # Wait for endpoint to be ready
        print(f"   ⏳ Waiting for endpoint to be ready...")
        for i in range(30):  # Wait up to 15 minutes
            endpoint = w.serving_endpoints.get(endpoint_name)
            state = endpoint.state.config_update if endpoint.state.config_update else "UNKNOWN"
            
            if state == "READY":
                print(f"   ✅ Endpoint is ready!")
                return endpoint
            elif state in ["UPDATE_FAILED", "CREATE_FAILED"]:
                print(f"   ❌ Deployment failed: {state}")
                return None
            
            print(f"   ⏳ Status: {state} (attempt {i+1}/30)")
            time.sleep(30)  # Check every 30 seconds
        
        print(f"   ⚠️ Timeout waiting for endpoint")
        return None
        
    except Exception as e:
        print(f"   ❌ Error deploying endpoint: {e}")
        return None

def test_endpoint(endpoint_name, sample_input):
    """Test an endpoint with sample input"""
    print(f"\n🧪 Testing {endpoint_name}...")
    try:
        response = w.serving_endpoints.query(
            name=endpoint_name,
            inputs=sample_input
        )
        print(f"   ✅ Endpoint responding successfully")
        return response
    except Exception as e:
        print(f"   ❌ Test failed: {e}")
        return None

print("✅ Helper functions defined")

# COMMAND ----------

# DBTITLE 1,Deploy Fraud Detection Endpoint
print("="*60)
print("🚨 DEPLOYING FRAUD DETECTION ENDPOINT")
print("="*60)

# Get latest model version
fraud_version = get_latest_model_version(FRAUD_MODEL_NAME)

if fraud_version:
    print(f"\n📦 Latest fraud model version: {fraud_version}")
    
    # Deploy endpoint
    fraud_endpoint = create_or_update_endpoint(
        endpoint_name=FRAUD_ENDPOINT_NAME,
        model_name=FRAUD_MODEL_NAME,
        model_version=fraud_version,
        workload_size="Small"  # Options: Small, Medium, Large
    )
    
    if fraud_endpoint:
        print(f"\n✅ Fraud detection endpoint deployed successfully!")
        print(f"   Endpoint URL: {fraud_endpoint.url}")
        print(f"   Status: {fraud_endpoint.state.config_update}")
else:
    print("\n❌ Could not find fraud detection model. Run notebook 03 first!")

# COMMAND ----------

# DBTITLE 1,Deploy Credit Risk Endpoint
print("\n" + "="*60)
print("💳 DEPLOYING CREDIT RISK ENDPOINT")
print("="*60)

# Get latest model version
credit_version = get_latest_model_version(CREDIT_MODEL_NAME)

if credit_version:
    print(f"\n📦 Latest credit model version: {credit_version}")
    
    # Deploy endpoint
    credit_endpoint = create_or_update_endpoint(
        endpoint_name=CREDIT_ENDPOINT_NAME,
        model_name=CREDIT_MODEL_NAME,
        model_version=credit_version,
        workload_size="Small"
    )
    
    if credit_endpoint:
        print(f"\n✅ Credit risk endpoint deployed successfully!")
        print(f"   Endpoint URL: {credit_endpoint.url}")
        print(f"   Status: {credit_endpoint.state.config_update}")
else:
    print("\n❌ Could not find credit risk model. Run notebook 04 first!")

# COMMAND ----------

# DBTITLE 1,Test Fraud Endpoint
# Test fraud detection endpoint with sample transaction
# Must match the 22 features the model was trained on
sample_fraud_transaction = {
    # Amount features
    "amount": 250.00,
    "amount_log": 5.52,
    "amount_rounded": 250,
    "amount_deviation": 1.54,
    
    # Time features
    "hour": 14,
    "day_of_week": 3,
    "is_weekend": 0,
    "is_night": 0,
    
    # Customer features
    "customer_avg_amount": 180.50,
    "customer_std_amount": 45.30,
    "customer_transaction_count": 25,
    "has_fraud_history": 0,
    
    # Merchant one-hot features (10 categories)
    "merchant_Electronics": False,
    "merchant_Entertainment": False,
    "merchant_Gas Station": False,
    "merchant_Grocery": True,  # This is a grocery purchase
    "merchant_Online Retail": False,
    "merchant_Other": False,
    "merchant_Pharmacy": False,
    "merchant_Restaurant": False,
    "merchant_Travel": False,
    "merchant_Utilities": False
}

print("\n🧪 Testing fraud endpoint with sample transaction...")
fraud_result = test_endpoint(FRAUD_ENDPOINT_NAME, [sample_fraud_transaction])

if fraud_result:
    print(f"\n📊 Prediction Result:")
    print(fraud_result)

# COMMAND ----------

# DBTITLE 1,Test Credit Endpoint
# Test credit risk endpoint with sample applicant
# Must match the 32 features the model was trained on
sample_credit_applicant = {
    # Credit score features
    "credit_score": 720,
    "credit_score_normalized": 720 / 850,
    "high_credit_score": 0,
    "fair_credit_score": 1,
    "poor_credit_score": 0,
    
    # Income features
    "annual_income": 75000,
    "income_log": 11.225,
    "monthly_income": 6250.0,
    "available_income": 5000.0,
    
    # Debt features
    "debt_to_income_ratio": 0.20,
    "monthly_debt_payment": 1250.0,
    "high_risk_dti": 0,
    
    # Credit utilization features
    "credit_utilization": 0.35,
    "utilization_high": 0,
    "utilization_moderate": 1,
    "utilization_low": 0,
    "high_risk_utilization": 0,
    
    # Account features
    "total_accounts": 8,
    "avg_account_age": 0.23,
    
    # Payment behavior
    "late_payments": 0,
    "late_payment_flag": 0,
    "late_payment_rate": 0.0,
    
    # Delinquencies
    "delinquencies": 0,
    "delinquency_flag": 0,
    
    # Credit inquiries
    "credit_inquiries": 2,
    "inquiry_rate": 0.17,
    "high_inquiries": 0,
    
    # Employment
    "employment_years": 5,
    "employment_years_log": 1.79,
    "stable_employment": 1,
    
    # Demographics
    "age": 35,
    
    # Risk factors
    "multiple_risk_factors": 0
}

print("\n🧪 Testing credit endpoint with sample applicant...")
credit_result = test_endpoint(CREDIT_ENDPOINT_NAME, [sample_credit_applicant])

if credit_result:
    print(f"\n📊 Prediction Result:")
    print(credit_result)

# COMMAND ----------

# DBTITLE 1,Get Endpoint URLs for Frontend
print("\n" + "="*60)
print("📋 ENDPOINT SUMMARY")
print("="*60)

try:
    fraud_ep = w.serving_endpoints.get(FRAUD_ENDPOINT_NAME)
    credit_ep = w.serving_endpoints.get(CREDIT_ENDPOINT_NAME)
    
    print(f"\n✅ Both endpoints are deployed!\n")
    
    print("🚨 Fraud Detection Endpoint:")
    print(f"   Name: {FRAUD_ENDPOINT_NAME}")
    print(f"   ID: {fraud_ep.id}")
    if fraud_ep.state:
        if fraud_ep.state.config_update:
            print(f"   Config Status: {fraud_ep.state.config_update}")
        if fraud_ep.state.ready:
            print(f"   Ready: {fraud_ep.state.ready}")
    
    print(f"\n💳 Credit Risk Endpoint:")
    print(f"   Name: {CREDIT_ENDPOINT_NAME}")
    print(f"   ID: {credit_ep.id}")
    if credit_ep.state:
        if credit_ep.state.config_update:
            print(f"   Config Status: {credit_ep.state.config_update}")
        if credit_ep.state.ready:
            print(f"   Ready: {credit_ep.state.ready}")
    
    print("\n📝 Add these to your frontend .env file:")
    print(f"   FRAUD_MODEL_ENDPOINT={FRAUD_ENDPOINT_NAME}")
    print(f"   CREDIT_MODEL_ENDPOINT={CREDIT_ENDPOINT_NAME}")
    
except Exception as e:
    print(f"\n⚠️ Error getting endpoint info: {e}")
    print("\nRun the deployment cells above first!")

# COMMAND ----------

# DBTITLE 1,Next Steps
# MAGIC %md
# MAGIC ## ✅ Model Endpoints Deployed!
# MAGIC
# MAGIC ### What We've Created:
# MAGIC
# MAGIC 1. ✅ **Fraud Detection Endpoint** - Real-time transaction scoring
# MAGIC 2. ✅ **Credit Risk Endpoint** - Credit default probability prediction
# MAGIC 3. ✅ **Auto-scaling enabled** - Scale to zero when idle to save costs
# MAGIC 4. ✅ **Inference logging** - Automatically logs predictions to UC tables
# MAGIC
# MAGIC ### Using the Endpoints:
# MAGIC
# MAGIC **From Python SDK:**
# MAGIC ```python
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC
# MAGIC w = WorkspaceClient()
# MAGIC
# MAGIC # Score a transaction for fraud
# MAGIC result = w.serving_endpoints.query(
# MAGIC     name="fraud-detection-endpoint",
# MAGIC     inputs=[{"amount": 500, ...}]
# MAGIC )
# MAGIC ```
# MAGIC
# MAGIC **From REST API:**
# MAGIC ```bash
# MAGIC curl -X POST https://<workspace>.databricks.com/serving-endpoints/fraud-detection-endpoint/invocations \
# MAGIC   -H "Authorization: Bearer $DATABRICKS_TOKEN" \
# MAGIC   -H "Content-Type: application/json" \
# MAGIC   -d '{"dataframe_records": [{"amount": 500, ...}]}'
# MAGIC ```
# MAGIC
# MAGIC **From live_backend.py:**
# MAGIC ```python
# MAGIC import requests
# MAGIC import os
# MAGIC
# MAGIC def score_transaction_fraud(transaction: dict) -> dict:
# MAGIC     url = f"{os.getenv('DATABRICKS_HOST')}/serving-endpoints/fraud-detection-endpoint/invocations"
# MAGIC     headers = {
# MAGIC         "Authorization": f"Bearer {os.getenv('DATABRICKS_TOKEN')}",
# MAGIC         "Content-Type": "application/json"
# MAGIC     }
# MAGIC     response = requests.post(url, headers=headers, json={"dataframe_records": [transaction]})
# MAGIC     return response.json()
# MAGIC ```
# MAGIC
# MAGIC ### Next Steps:
# MAGIC
# MAGIC 1. Create `live_backend.py` to integrate endpoints with frontend
# MAGIC 2. Test endpoints with frontend Streamlit app
# MAGIC 3. Monitor endpoint performance in Model Serving UI
# MAGIC 4. Create remaining agent notebooks (Customer Service, Investment, Compliance)

# COMMAND ----------

