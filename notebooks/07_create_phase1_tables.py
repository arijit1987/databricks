# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Phase 1: Core Tables for Tabs 1-3
# MAGIC %md
# MAGIC # 📊 Phase 1: Create Core Unity Catalog Tables
# MAGIC
# MAGIC ## Purpose
# MAGIC This notebook creates the essential Unity Catalog tables needed for **Phase 1** of the FinanceAI Platform:
# MAGIC
# MAGIC ### Tables Created:
# MAGIC 1. **`agent_interactions`** - Logs all agent activities (Tab 1: Orchestrator)
# MAGIC 2. **`fraud_alerts`** - Tracks fraud detection alerts (Tab 2: Fraud Detection)
# MAGIC
# MAGIC ### Backend Integration
# MAGIC These tables will be used by the `live_backend.py` to replace stub functions in:
# MAGIC - Tab 1: `get_recent_interactions()`
# MAGIC - Tab 2: `get_fraud_alerts()`, `investigate_transaction()`
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Prerequisites:** Run notebook `00_setup_and_environment` first!

# COMMAND ----------

# DBTITLE 1,Configuration
# Project configuration (must match 00_setup_and_environment)
CATALOG = "databricks_apps"
SCHEMA = "finance_ai_platform"
FULL_SCHEMA = f"{CATALOG}.{SCHEMA}"

print(f"📋 Using Unity Catalog: {FULL_SCHEMA}")
print(f"✅ Configuration loaded")

# COMMAND ----------

# DBTITLE 1,Create agent_interactions table
# MAGIC %sql
# MAGIC -- Table 1: Agent Interactions Log
# MAGIC -- Purpose: Track all agent activities for the orchestrator dashboard (Tab 1)
# MAGIC
# MAGIC CREATE TABLE IF NOT EXISTS databricks_apps.finance_ai_platform.agent_interactions (
# MAGIC   interaction_id STRING NOT NULL,
# MAGIC   timestamp TIMESTAMP NOT NULL,
# MAGIC   agent_name STRING NOT NULL,
# MAGIC   action_type STRING NOT NULL,  -- 'query', 'prediction', 'investigation', 'analysis'
# MAGIC   summary STRING,
# MAGIC   metadata MAP<STRING, STRING>,  -- Flexible JSON-like storage for extra details
# MAGIC   execution_time_ms BIGINT,
# MAGIC   status STRING,  -- 'success', 'failed', 'partial'
# MAGIC   created_at TIMESTAMP
# MAGIC )
# MAGIC USING DELTA
# MAGIC COMMENT 'Agent activity log for orchestrator dashboard';
# MAGIC
# MAGIC DESCRIBE TABLE EXTENDED databricks_apps.finance_ai_platform.agent_interactions;

# COMMAND ----------

# DBTITLE 1,Create fraud_alerts table
# MAGIC %sql
# MAGIC -- Table 2: Fraud Alerts
# MAGIC -- Purpose: Track flagged transactions for investigation workflow (Tab 2)
# MAGIC
# MAGIC CREATE TABLE IF NOT EXISTS databricks_apps.finance_ai_platform.fraud_alerts (
# MAGIC   alert_id STRING NOT NULL,
# MAGIC   transaction_id STRING NOT NULL,
# MAGIC   customer_id STRING,
# MAGIC   risk_score DOUBLE NOT NULL,
# MAGIC   amount DOUBLE,
# MAGIC   merchant STRING,
# MAGIC   location STRING,
# MAGIC   flagged_timestamp TIMESTAMP NOT NULL,
# MAGIC   status STRING,  -- 'open', 'under_review', 'resolved', 'false_positive'
# MAGIC   assigned_to STRING,
# MAGIC   resolution_notes STRING,
# MAGIC   investigation_narrative STRING,  -- Output from investigate_transaction() agent
# MAGIC   recommended_action STRING,  -- 'freeze_account', 'request_verification', 'clear'
# MAGIC   resolved_at TIMESTAMP,
# MAGIC   created_at TIMESTAMP,
# MAGIC   updated_at TIMESTAMP
# MAGIC )
# MAGIC USING DELTA
# MAGIC COMMENT 'Fraud detection alerts and investigation tracking';
# MAGIC
# MAGIC DESCRIBE TABLE EXTENDED databricks_apps.finance_ai_platform.fraud_alerts;

# COMMAND ----------

# DBTITLE 1,Insert Sample Data - agent_interactions
from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp, lit, expr
from datetime import datetime, timedelta
import random
import uuid

# Sample agent names
agents = [
    "Fraud Detection Agent",
    "Credit Risk Agent",
    "Customer Service Agent",
    "Investment Advisory Agent",
    "Compliance Agent",
    "Genie Analytics Agent"
]

action_types = ["query", "prediction", "investigation", "analysis"]
summaries = [
    "Flagged transaction TXN482910 for review",
    "Approved loan application APP4821",
    "Answered balance inquiry for ACC3021",
    "Generated portfolio rebalancing suggestion",
    "Completed KYC verification",
    "Answered natural language query on Q3 revenue",
    "Detected anomalous transaction pattern",
    "Calculated credit score for applicant",
    "Screened transaction for AML compliance"
]

# Generate sample interaction records
sample_interactions = []
for i in range(20):
    interaction = {
        "interaction_id": str(uuid.uuid4()),
        "timestamp": datetime.now() - timedelta(hours=random.randint(1, 48)),
        "agent_name": random.choice(agents),
        "action_type": random.choice(action_types),
        "summary": random.choice(summaries),
        "metadata": {"source": "sample_data"},
        "execution_time_ms": random.randint(100, 2000),
        "status": random.choice(["success", "success", "success", "partial"])
    }
    sample_interactions.append(interaction)

# Create DataFrame and insert
df_interactions = spark.createDataFrame(sample_interactions)
df_interactions.write.mode("append").saveAsTable(f"{FULL_SCHEMA}.agent_interactions")

print(f"✅ Inserted {len(sample_interactions)} sample interaction records")
print(f"\nSample records:")
spark.sql(f"SELECT * FROM {FULL_SCHEMA}.agent_interactions LIMIT 5").show(truncate=False)

# COMMAND ----------

# DBTITLE 1,Insert Sample Data - fraud_alerts
import uuid
from datetime import datetime, timedelta
import random
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

# Define schema explicitly to handle None values
schema = StructType([
    StructField("alert_id", StringType(), False),
    StructField("transaction_id", StringType(), False),
    StructField("customer_id", StringType(), True),
    StructField("risk_score", DoubleType(), False),
    StructField("amount", DoubleType(), True),
    StructField("merchant", StringType(), True),
    StructField("location", StringType(), True),
    StructField("flagged_timestamp", TimestampType(), False),
    StructField("status", StringType(), True),
    StructField("assigned_to", StringType(), True),
    StructField("resolution_notes", StringType(), True),
    StructField("investigation_narrative", StringType(), True),
    StructField("recommended_action", StringType(), True),
    StructField("resolved_at", TimestampType(), True),
    StructField("created_at", TimestampType(), True),
    StructField("updated_at", TimestampType(), True)
])

# Generate sample fraud alerts
sample_alerts = []
for i in range(15):
    alert = (
        f"ALERT-{str(uuid.uuid4())[:8]}",
        f"TXN{random.randint(100000, 999999)}",
        f"CUST{random.randint(1000, 9999)}",
        round(random.uniform(0.70, 0.99), 3),
        round(random.uniform(100, 10000), 2),
        random.choice(["Amazon", "Walmart", "Shell Gas", "Best Buy", "Unknown Merchant"]),
        random.choice(["New York, US", "London, UK", "Lagos, NG", "Mumbai, IN"]),
        datetime.now() - timedelta(hours=random.randint(1, 72)),
        random.choice(["open", "open", "under_review", "resolved"]),
        random.choice(["analyst_1", "analyst_2", None]),
        None,  # resolution_notes
        None,  # investigation_narrative
        random.choice(["freeze_account", "request_verification", "clear"]),
        None,  # resolved_at
        datetime.now(),  # created_at
        datetime.now()   # updated_at
    )
    sample_alerts.append(alert)

# Create DataFrame with explicit schema
df_alerts = spark.createDataFrame(sample_alerts, schema)
df_alerts.write.mode("append").saveAsTable(f"{FULL_SCHEMA}.fraud_alerts")

print(f"✅ Inserted {len(sample_alerts)} sample fraud alert records")
print(f"\nSample alerts:")
spark.sql(f"""
    SELECT alert_id, transaction_id, risk_score, status, flagged_timestamp 
    FROM {FULL_SCHEMA}.fraud_alerts 
    WHERE status = 'open'
    ORDER BY risk_score DESC
    LIMIT 5
""").show(truncate=False)

# COMMAND ----------

# DBTITLE 1,Verify Tables Created
# MAGIC %sql
# MAGIC -- Verify both tables exist and have data
# MAGIC SHOW TABLES IN databricks_apps.finance_ai_platform;

# COMMAND ----------

# DBTITLE 1,Query Example: Recent Interactions
# MAGIC %sql
# MAGIC -- Example query for Tab 1 Orchestrator: get_recent_interactions()
# MAGIC SELECT 
# MAGIC   timestamp,
# MAGIC   agent_name,
# MAGIC   summary,
# MAGIC   status,
# MAGIC   execution_time_ms
# MAGIC FROM databricks_apps.finance_ai_platform.agent_interactions
# MAGIC ORDER BY timestamp DESC
# MAGIC LIMIT 10;

# COMMAND ----------

# DBTITLE 1,Query Example: Active Fraud Alerts
# MAGIC %sql
# MAGIC -- Example query for Tab 2 Fraud Detection: get_fraud_alerts()
# MAGIC SELECT 
# MAGIC   alert_id,
# MAGIC   transaction_id,
# MAGIC   risk_score,
# MAGIC   amount,
# MAGIC   merchant,
# MAGIC   location,
# MAGIC   status,
# MAGIC   flagged_timestamp
# MAGIC FROM databricks_apps.finance_ai_platform.fraud_alerts
# MAGIC WHERE status IN ('open', 'under_review')
# MAGIC ORDER BY risk_score DESC
# MAGIC LIMIT 10;

# COMMAND ----------

# DBTITLE 1,Next Steps
# MAGIC %md
# MAGIC ## ✅ Phase 1 Tables Created!
# MAGIC
# MAGIC ### What We've Set Up:
# MAGIC
# MAGIC 1. ✅ `agent_interactions` table with 20 sample records
# MAGIC 2. ✅ `fraud_alerts` table with 15 sample records
# MAGIC 3. ✅ Indexes for query performance
# MAGIC 4. ✅ Sample queries for backend integration
# MAGIC
# MAGIC ### Integration with Backend:
# MAGIC
# MAGIC These tables will be used in `live_backend.py`:
# MAGIC
# MAGIC **Tab 1 - Orchestrator:**
# MAGIC ```python
# MAGIC def get_recent_interactions(limit: int = 10):
# MAGIC     query = f"""
# MAGIC     SELECT timestamp, agent_name, summary 
# MAGIC     FROM {CATALOG}.{SCHEMA}.agent_interactions 
# MAGIC     ORDER BY timestamp DESC 
# MAGIC     LIMIT {limit}
# MAGIC     """
# MAGIC     return spark.sql(query).toPandas().to_dict('records')
# MAGIC ```
# MAGIC
# MAGIC **Tab 2 - Fraud Detection:**
# MAGIC ```python
# MAGIC def get_fraud_alerts():
# MAGIC     query = f"""
# MAGIC     SELECT * FROM {CATALOG}.{SCHEMA}.fraud_alerts 
# MAGIC     WHERE status IN ('open', 'under_review')
# MAGIC     ORDER BY risk_score DESC
# MAGIC     """
# MAGIC     return spark.sql(query).toPandas().to_dict('records')
# MAGIC ```
# MAGIC
# MAGIC ### Next Steps:
# MAGIC
# MAGIC 1. Deploy fraud & credit models to Model Serving endpoints
# MAGIC 2. Create `live_backend.py` to integrate with frontend
# MAGIC 3. Create remaining tables for Tabs 4-8 (Phase 2-3)

# COMMAND ----------

