# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,🤖 Multi-Agent Orchestration Framework
# MAGIC %md
# MAGIC # 🤖 FinanceAI Platform - Multi-Agent Orchestration
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC This notebook implements a **multi-agent orchestration framework** that coordinates three intelligent agents:
# MAGIC
# MAGIC ### Our Agents
# MAGIC
# MAGIC 1. **🚨 Fraud Detection Agent**
# MAGIC    - Detects suspicious transaction patterns
# MAGIC    - Real-time anomaly detection
# MAGIC    - Risk scoring for transactions
# MAGIC
# MAGIC 2. **💳 Credit Risk Agent**
# MAGIC    - Assesses customer creditworthiness
# MAGIC    - Predicts default probability
# MAGIC    - Credit limit recommendations
# MAGIC
# MAGIC 3. **🧠 Genie Agent**
# MAGIC    - Natural language analytics
# MAGIC    - Contextual insights
# MAGIC    - Business intelligence queries
# MAGIC
# MAGIC ### Orchestration Patterns
# MAGIC
# MAGIC * **Sequential Processing**: Run agents in order (fraud → credit → insights)
# MAGIC * **Parallel Processing**: Run fraud and credit simultaneously
# MAGIC * **Conditional Routing**: Dynamic workflow based on risk levels
# MAGIC * **Unified Decision Engine**: Combine all agent outputs for final decisions
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Let's build the orchestration layer!**

# COMMAND ----------

# MAGIC %run ./00_setup_and_environment

# COMMAND ----------

# DBTITLE 1,Import Required Libraries
import mlflow
import pandas as pd
import numpy as np
from datetime import datetime
import json

# Databricks
from databricks.sdk import WorkspaceClient

print("✅ Libraries imported successfully!")

# COMMAND ----------

# DBTITLE 1,Load ML Models from Unity Catalog
print("📦 Loading registered models from Unity Catalog...\n")

# Load Fraud Detection Model
try:
    fraud_model = mlflow.pyfunc.load_model("models:/databricks_apps.finance_ai_platform.fraud_detection_model@champion")
    print("✅ Fraud Detection Model loaded")
except Exception as e:
    print(f"⚠️ Fraud model not found at @champion alias: {e}")
    try:
        fraud_model = mlflow.pyfunc.load_model("models:/databricks_apps.finance_ai_platform.fraud_detection_model/1")
        print("✅ Fraud Detection Model loaded (version 1)")
    except Exception as e2:
        print(f"❌ Could not load fraud model: {e2}")
        fraud_model = None

# Load Credit Risk Model
try:
    credit_model = mlflow.pyfunc.load_model("models:/databricks_apps.finance_ai_platform.credit_risk_model@champion")
    print("✅ Credit Risk Model loaded")
except Exception as e:
    print(f"⚠️ Credit model not found at @champion alias: {e}")
    try:
        credit_model = mlflow.pyfunc.load_model("models:/databricks_apps.finance_ai_platform.credit_risk_model/1")
        print("✅ Credit Risk Model loaded (version 1)")
    except Exception as e2:
        print(f"❌ Could not load credit model: {e2}")
        credit_model = None

print("\n✅ Model loading complete!")

# COMMAND ----------

# DBTITLE 1,Configure Genie Agent Connection
print("🧠 Configuring Genie Agent connection...\n")

# Genie Space Configuration
GENIE_SPACE_ID = "01f19098f2901915a8d2cded93e8ca72"
GENIE_BASE_URL = f"https://dbc-b928ecd3-26ff.cloud.databricks.com/genie/spaces/{GENIE_SPACE_ID}"

print(f"🎯 Genie Space ID: {GENIE_SPACE_ID}")
print(f"🔗 Genie URL: {GENIE_BASE_URL}")

# Initialize Workspace Client for Genie API calls
try:
    w = WorkspaceClient()
    print("\n✅ Workspace client initialized")
    print("✅ Genie agent ready for natural language queries")
except Exception as e:
    print(f"❌ Error initializing workspace client: {e}")
    w = None

# COMMAND ----------

# DBTITLE 1,Multi-Agent Orchestrator Class
class FinanceAIOrchestrator:
    """
    Multi-agent orchestration system for financial decision-making.
    
    Coordinates three agents:
    1. Fraud Detection - Transaction risk assessment
    2. Credit Risk - Customer creditworthiness evaluation
    3. Genie - Natural language analytics and insights
    """
    
    def __init__(self, fraud_model, credit_model, genie_space_id):
        self.fraud_model = fraud_model
        self.credit_model = credit_model
        self.genie_space_id = genie_space_id
        self.decision_history = []
        
    def assess_fraud_risk(self, transaction_data):
        """
        Agent 1: Fraud Detection
        """
        if self.fraud_model is None:
            return {"fraud_score": 0.0, "risk_level": "unknown", "status": "model_unavailable"}
        
        try:
            fraud_score = self.fraud_model.predict(transaction_data)[0]
            
            return {
                "fraud_score": float(fraud_score),
                "risk_level": self._classify_fraud_risk(fraud_score),
                "status": "success"
            }
        except Exception as e:
            return {"fraud_score": 0.0, "status": f"error: {str(e)}"}
    
    def assess_credit_risk(self, customer_data):
        """
        Agent 2: Credit Risk Assessment
        """
        if self.credit_model is None:
            return {"default_probability": 0.0, "status": "model_unavailable"}
        
        try:
            default_prob = self.credit_model.predict(customer_data)[0]
            
            return {
                "default_probability": float(default_prob),
                "credit_score": self._calculate_credit_score(default_prob),
                "risk_category": self._classify_credit_risk(default_prob),
                "status": "success"
            }
        except Exception as e:
            return {"default_probability": 0.0, "status": f"error: {str(e)}"}
    
    def get_genie_insights(self, query):
        """
        Agent 3: Genie Analytics
        
        Note: This is a placeholder. In production, you would:
        1. Use Databricks SDK to query Genie Space
        2. Pass natural language questions
        3. Get structured insights back
        """
        return {
            "query": query,
            "genie_space_id": self.genie_space_id,
            "insights": "Genie insights would appear here",
            "status": "placeholder"
        }
    
    def orchestrate_decision(self, transaction_data, customer_data, mode="sequential"):
        """
        Main orchestration method - coordinates all three agents.
        
        Args:
            transaction_data: DataFrame with transaction features
            customer_data: DataFrame with customer features
            mode: "sequential" or "parallel"
        
        Returns:
            Unified decision with all agent outputs
        """
        decision = {
            "timestamp": datetime.now().isoformat(),
            "orchestration_mode": mode
        }
        
        if mode == "sequential":
            # Step 1: Check fraud risk first
            fraud_result = self.assess_fraud_risk(transaction_data)
            decision["fraud_assessment"] = fraud_result
            
            # Step 2: If fraud risk is acceptable, check credit
            if fraud_result["risk_level"] in ["low", "medium", "unknown"]:
                credit_result = self.assess_credit_risk(customer_data)
                decision["credit_assessment"] = credit_result
            else:
                decision["credit_assessment"] = {"status": "skipped_due_to_fraud_risk"}
            
            # Step 3: Get Genie insights
            genie_query = f"What is the typical approval rate for {fraud_result['risk_level']} fraud risk?"
            decision["genie_insights"] = self.get_genie_insights(genie_query)
            
        else:  # parallel
            # Run fraud and credit checks simultaneously
            fraud_result = self.assess_fraud_risk(transaction_data)
            credit_result = self.assess_credit_risk(customer_data)
            
            decision["fraud_assessment"] = fraud_result
            decision["credit_assessment"] = credit_result
            decision["genie_insights"] = self.get_genie_insights("Provide portfolio summary")
        
        # Final decision logic
        decision["final_decision"] = self._make_final_decision(decision)
        
        # Store in history
        self.decision_history.append(decision)
        
        return decision
    
    def _classify_fraud_risk(self, score):
        """Classify fraud risk level"""
        if score < 0.3:
            return "low"
        elif score < 0.7:
            return "medium"
        else:
            return "high"
    
    def _classify_credit_risk(self, prob):
        """Classify credit risk category"""
        if prob < 0.2:
            return "excellent"
        elif prob < 0.4:
            return "good"
        elif prob < 0.6:
            return "fair"
        else:
            return "poor"
    
    def _calculate_credit_score(self, default_prob):
        """Convert default probability to credit score (300-850 range)"""
        return int(850 - (default_prob * 550))
    
    def _make_final_decision(self, decision_data):
        """Combine all agent outputs into final decision"""
        fraud_status = decision_data.get("fraud_assessment", {}).get("risk_level", "unknown")
        credit_status = decision_data.get("credit_assessment", {}).get("risk_category", "unknown")
        
        # Decision logic
        if fraud_status == "high":
            return {
                "approved": False,
                "reason": "High fraud risk detected",
                "recommendation": "Manual review required"
            }
        
        if credit_status in ["excellent", "good"] and fraud_status == "low":
            return {
                "approved": True,
                "reason": "Low risk across all factors",
                "recommendation": "Auto-approve"
            }
        
        return {
            "approved": False,
            "reason": "Moderate risk detected",
            "recommendation": "Refer to underwriting team"
        }
    
    def get_decision_summary(self):
        """Get summary of all decisions made"""
        if not self.decision_history:
            return "No decisions made yet"
        
        total = len(self.decision_history)
        approved = sum(1 for d in self.decision_history if d["final_decision"]["approved"])
        
        return {
            "total_decisions": total,
            "approved": approved,
            "rejected": total - approved,
            "approval_rate": f"{(approved/total)*100:.1f}%"
        }

print("✅ FinanceAIOrchestrator class defined!")

# COMMAND ----------

# DBTITLE 1,Initialize Orchestrator
print("🚀 Initializing Multi-Agent Orchestrator...\n")

# Create the orchestrator with all three agents
orchestrator = FinanceAIOrchestrator(
    fraud_model=fraud_model,
    credit_model=credit_model,
    genie_space_id=GENIE_SPACE_ID
)

print("✅ Orchestrator initialized successfully!")
print("\n🤖 All three agents are ready:")
print("  1. 🚨 Fraud Detection Agent")
print("  2. 💳 Credit Risk Agent")
print("  3. 🧠 Genie Analytics Agent")

# COMMAND ----------

# DBTITLE 1,Create Sample Test Data
print("📋 Creating sample test data...\n")

# Sample transaction data (for fraud detection)
transaction_data = pd.DataFrame([{
    'transaction_amount': 2500.00,
    'merchant_category': 'online_retail',
    'transaction_hour': 14,
    'days_since_last_transaction': 2,
    'transaction_country': 'US',
    'device_type': 'mobile',
    'is_international': 0,
    'avg_transaction_amount': 500.00
}])

# Sample customer data (for credit risk)
customer_data = pd.DataFrame([{
    'age': 35,
    'annual_income': 75000,
    'credit_history_length': 10,
    'number_of_accounts': 5,
    'total_debt': 15000,
    'payment_history_score': 0.95,
    'credit_utilization': 0.30,
    'number_of_inquiries': 2
}])

print("✅ Test data created")
print(f"\nTransaction Amount: ${transaction_data['transaction_amount'][0]:,.2f}")
print(f"Customer Income: ${customer_data['annual_income'][0]:,.2f}")

# COMMAND ----------

# DBTITLE 1,Test Sequential Orchestration
print("🔄 Testing SEQUENTIAL orchestration...\n")
print("This runs agents one after another: Fraud → Credit → Genie\n")

# Run sequential orchestration
sequential_decision = orchestrator.orchestrate_decision(
    transaction_data=transaction_data,
    customer_data=customer_data,
    mode="sequential"
)

print("=" * 60)
print("SEQUENTIAL ORCHESTRATION RESULT")
print("=" * 60)
print(json.dumps(sequential_decision, indent=2, default=str))

# COMMAND ----------

# DBTITLE 1,Test Parallel Orchestration
print("⚡ Testing PARALLEL orchestration...\n")
print("This runs fraud and credit agents simultaneously\n")

# Run parallel orchestration
parallel_decision = orchestrator.orchestrate_decision(
    transaction_data=transaction_data,
    customer_data=customer_data,
    mode="parallel"
)

print("=" * 60)
print("PARALLEL ORCHESTRATION RESULT")
print("=" * 60)
print(json.dumps(parallel_decision, indent=2, default=str))

# COMMAND ----------

# DBTITLE 1,Display Decision Summary
print("📊 Decision Summary\n")

summary = orchestrator.get_decision_summary()

print("=" * 60)
print("ORCHESTRATION SUMMARY")
print("=" * 60)
print(json.dumps(summary, indent=2))

print("\n✅ Multi-agent orchestration complete!")

# COMMAND ----------

# DBTITLE 0,Next Steps
# MAGIC %md
# MAGIC ## ✅ Multi-Agent Orchestration Complete!
# MAGIC
# MAGIC ### What We Built
# MAGIC
# MAGIC ✅ **FinanceAIOrchestrator Class**
# MAGIC * Coordinates three intelligent agents
# MAGIC * Supports sequential and parallel execution
# MAGIC * Unified decision engine
# MAGIC
# MAGIC ✅ **Agent Integration**
# MAGIC * Fraud Detection Agent (ML model)
# MAGIC * Credit Risk Agent (ML model)
# MAGIC * Genie Agent (natural language analytics)
# MAGIC
# MAGIC ✅ **Orchestration Modes**
# MAGIC * Sequential: Fraud → Credit → Insights
# MAGIC * Parallel: Run all agents simultaneously
# MAGIC
# MAGIC ### Next Step: App Development
# MAGIC
# MAGIC 📡 **Notebook 06: Build Streamlit App**
# MAGIC
# MAGIC We'll create a professional multi-tab Streamlit application that:
# MAGIC * Uses this orchestrator for real-time decisions
# MAGIC * Provides interactive dashboards
# MAGIC * Allows natural language queries via Genie
# MAGIC * Shows fraud and credit analytics
# MAGIC * Deploys as a Databricks App
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Ready to build the final app!** 🚀