# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Overview
# MAGIC %md
# MAGIC # 📊 Create Investment, Compliance & Performance Tables
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC This notebook creates **6 Unity Catalog tables** for Phase 3 of the FinanceAI Platform:
# MAGIC
# MAGIC ### Tab 5 - Investment Portfolio (2 tables):
# MAGIC 1. **portfolios** - User investment portfolios with asset allocations
# MAGIC 2. **watchlist** - User watchlists for tracking assets and price alerts
# MAGIC
# MAGIC ### Tab 6 - Compliance Monitoring (1 table):
# MAGIC 3. **compliance_checks** - AML/KYC compliance checks and risk assessments
# MAGIC
# MAGIC ### Tab 7 - Performance Analytics (2 tables):
# MAGIC 4. **performance_reports** - Portfolio performance metrics and analytics
# MAGIC 5. **model_metrics** - ML model performance tracking across all agents
# MAGIC
# MAGIC ### Tab 5 - Investment Recommendations (1 table):
# MAGIC 6. **investment_recommendations** - AI-generated investment advice and actions
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **After creation**, add these tables to your existing Genie Space for natural language querying.

# COMMAND ----------

# DBTITLE 1,Run Setup from Notebook 00
# MAGIC %run ./00_setup_and_environment

# COMMAND ----------

# DBTITLE 1,Create Table 1: Portfolios
print("📊 Creating portfolios table...\n")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {config['catalog']}.{config['schema']}.portfolios (
    user_id STRING NOT NULL,
    portfolio_id STRING NOT NULL,
    portfolio_name STRING NOT NULL,
    total_value DECIMAL(18, 2),
    cash_balance DECIMAL(18, 2),
    asset_allocation STRING,  -- JSON: {{"stocks": 60, "bonds": 30, "cash": 10}}
    risk_profile STRING,       -- Conservative, Moderate, Aggressive
    target_allocation STRING,  -- JSON: target asset mix
    last_rebalanced TIMESTAMP,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP
)
USING DELTA
COMMENT 'User investment portfolios with asset allocations and risk profiles'
""")

print(f"✅ Table created: {config['catalog']}.{config['schema']}.portfolios")

# COMMAND ----------

# DBTITLE 1,Insert Sample Portfolio Data
from datetime import datetime, timedelta
import json

print("📥 Inserting sample portfolio data...\n")

# Sample portfolios with different risk profiles
portfolio_data = [
    ("USR001", "PORT001", "Retirement Portfolio", 250000.00, 15000.00, 
     json.dumps({"stocks": 50, "bonds": 40, "cash": 10}), "Conservative",
     json.dumps({"stocks": 50, "bonds": 40, "cash": 10}),
     datetime.now() - timedelta(days=60), datetime.now() - timedelta(days=180), datetime.now()),
    
    ("USR002", "PORT002", "Growth Portfolio", 180000.00, 8000.00,
     json.dumps({"stocks": 75, "bonds": 15, "cash": 10}), "Aggressive",
     json.dumps({"stocks": 80, "bonds": 15, "cash": 5}),
     datetime.now() - timedelta(days=30), datetime.now() - timedelta(days=90), datetime.now()),
    
    ("USR003", "PORT003", "Balanced Portfolio", 320000.00, 20000.00,
     json.dumps({"stocks": 60, "bonds": 30, "cash": 10}), "Moderate",
     json.dumps({"stocks": 60, "bonds": 30, "cash": 10}),
     datetime.now() - timedelta(days=45), datetime.now() - timedelta(days=365), datetime.now()),
    
    ("USR004", "PORT004", "Income Portfolio", 450000.00, 25000.00,
     json.dumps({"stocks": 30, "bonds": 60, "cash": 10}), "Conservative",
     json.dumps({"stocks": 30, "bonds": 60, "cash": 10}),
     datetime.now() - timedelta(days=90), datetime.now() - timedelta(days=730), datetime.now()),
    
    ("USR005", "PORT005", "Tech Growth Portfolio", 95000.00, 5000.00,
     json.dumps({"stocks": 90, "bonds": 5, "cash": 5}), "Aggressive",
     json.dumps({"stocks": 90, "bonds": 5, "cash": 5}),
     datetime.now() - timedelta(days=15), datetime.now() - timedelta(days=45), datetime.now())
]

from pyspark.sql.types import StructType, StructField, StringType, DecimalType, TimestampType
from decimal import Decimal

portfolio_schema = StructType([
    StructField("user_id", StringType(), False),
    StructField("portfolio_id", StringType(), False),
    StructField("portfolio_name", StringType(), False),
    StructField("total_value", DecimalType(18, 2)),
    StructField("cash_balance", DecimalType(18, 2)),
    StructField("asset_allocation", StringType()),
    StructField("risk_profile", StringType()),
    StructField("target_allocation", StringType()),
    StructField("last_rebalanced", TimestampType()),
    StructField("created_at", TimestampType(), False),
    StructField("updated_at", TimestampType())
])

# Convert float values to Decimal for DecimalType columns
portfolio_data_converted = [
    (row[0], row[1], row[2], Decimal(str(row[3])), Decimal(str(row[4])), 
     row[5], row[6], row[7], row[8], row[9], row[10])
    for row in portfolio_data
]

portfolio_df = spark.createDataFrame(portfolio_data_converted, portfolio_schema)
portfolio_df.write.mode("append").saveAsTable(f"{config['catalog']}.{config['schema']}.portfolios")

print(f"✅ Inserted {len(portfolio_data)} sample portfolios")
print(f"   - Risk Profiles: Conservative (2), Moderate (1), Aggressive (2)")
print(f"   - Total Portfolio Value: ${sum([p[3] for p in portfolio_data]):,.2f}")

# COMMAND ----------

# DBTITLE 1,Create Table 2: Watchlist
print("👁️ Creating watchlist table...\n")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {config['catalog']}.{config['schema']}.watchlist (
    user_id STRING NOT NULL,
    watchlist_id STRING NOT NULL,
    symbol STRING NOT NULL,
    asset_type STRING NOT NULL,  -- Stock, ETF, Crypto, Bond
    asset_name STRING,
    current_price DECIMAL(18, 4),
    price_alert_high DECIMAL(18, 4),
    price_alert_low DECIMAL(18, 4),
    notes STRING,
    added_at TIMESTAMP NOT NULL,
    last_updated TIMESTAMP
)
USING DELTA
COMMENT 'User watchlists for tracking assets and price alerts'
""")

print(f"✅ Table created: {config['catalog']}.{config['schema']}.watchlist")

# COMMAND ----------

# DBTITLE 1,Insert Sample Watchlist Data
print("📥 Inserting sample watchlist data...\n")

# Sample watchlist entries
watchlist_data = [
    ("USR001", "WATCH001", "AAPL", "Stock", "Apple Inc.", 178.50, 190.00, 165.00,
     "Tech giant, strong fundamentals", datetime.now() - timedelta(days=30), datetime.now()),
    
    ("USR001", "WATCH002", "MSFT", "Stock", "Microsoft Corp", 412.30, 450.00, 390.00,
     "Cloud leader", datetime.now() - timedelta(days=25), datetime.now()),
    
    ("USR002", "WATCH003", "TSLA", "Stock", "Tesla Inc.", 245.80, 280.00, 220.00,
     "EV market leader, volatile", datetime.now() - timedelta(days=15), datetime.now()),
    
    ("USR002", "WATCH004", "SPY", "ETF", "S&P 500 ETF", 524.60, None, 500.00,
     "Benchmark tracking", datetime.now() - timedelta(days=60), datetime.now()),
    
    ("USR003", "WATCH005", "BTC-USD", "Crypto", "Bitcoin", 67500.00, 75000.00, 60000.00,
     "Crypto allocation consideration", datetime.now() - timedelta(days=10), datetime.now()),
    
    ("USR003", "WATCH006", "VTI", "ETF", "Total Stock Market ETF", 258.40, None, None,
     "Broad market exposure", datetime.now() - timedelta(days=45), datetime.now()),
    
    ("USR004", "WATCH007", "AGG", "ETF", "Core Bond ETF", 98.75, None, 96.00,
     "Fixed income core holding", datetime.now() - timedelta(days=90), datetime.now()),
    
    ("USR005", "WATCH008", "NVDA", "Stock", "NVIDIA Corp", 875.20, 950.00, 800.00,
     "AI chip leader", datetime.now() - timedelta(days=5), datetime.now())
]

from pyspark.sql.types import StructType, StructField, StringType, DecimalType, TimestampType
from decimal import Decimal

watchlist_schema = StructType([
    StructField("user_id", StringType(), False),
    StructField("watchlist_id", StringType(), False),
    StructField("symbol", StringType(), False),
    StructField("asset_type", StringType(), False),
    StructField("asset_name", StringType()),
    StructField("current_price", DecimalType(18, 4)),
    StructField("price_alert_high", DecimalType(18, 4)),
    StructField("price_alert_low", DecimalType(18, 4)),
    StructField("notes", StringType()),
    StructField("added_at", TimestampType(), False),
    StructField("last_updated", TimestampType())
])

# Convert float values to Decimal for DecimalType columns
watchlist_data_converted = [
    (row[0], row[1], row[2], row[3], row[4], 
     Decimal(str(row[5])) if row[5] is not None else None,
     Decimal(str(row[6])) if row[6] is not None else None,
     Decimal(str(row[7])) if row[7] is not None else None,
     row[8], row[9], row[10])
    for row in watchlist_data
]

watchlist_df = spark.createDataFrame(watchlist_data_converted, watchlist_schema)
watchlist_df.write.mode("append").saveAsTable(f"{config['catalog']}.{config['schema']}.watchlist")

print(f"✅ Inserted {len(watchlist_data)} watchlist entries")
print(f"   - Asset Types: Stocks (4), ETFs (3), Crypto (1)")

# COMMAND ----------

# DBTITLE 1,Create Table 3: Model Metrics
print("📊 Creating model_metrics table...\n")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {config['catalog']}.{config['schema']}.model_metrics (
    model_name STRING NOT NULL,
    model_version STRING NOT NULL,
    metric_name STRING NOT NULL,
    metric_value DOUBLE NOT NULL,
    dataset STRING,              -- train, test, validation
    evaluation_date TIMESTAMP NOT NULL,
    environment STRING,          -- dev, staging, production
    notes STRING
)
USING DELTA
COMMENT 'ML model performance metrics tracking across all agents'
""")

print(f"✅ Table created: {config['catalog']}.{config['schema']}.model_metrics")

# COMMAND ----------

# DBTITLE 1,Insert Sample Model Metrics Data
print("📥 Inserting sample model metrics data...\n")

# Sample metrics for fraud, credit, and satisfaction models
metrics_data = [
    # Fraud Detection Model
    ("fraud_detection_model", "1", "accuracy", 0.947, "test", datetime.now() - timedelta(days=5), "production", "Phase 1 deployment"),
    ("fraud_detection_model", "1", "precision", 0.923, "test", datetime.now() - timedelta(days=5), "production", "Phase 1 deployment"),
    ("fraud_detection_model", "1", "recall", 0.956, "test", datetime.now() - timedelta(days=5), "production", "Phase 1 deployment"),
    ("fraud_detection_model", "1", "f1_score", 0.939, "test", datetime.now() - timedelta(days=5), "production", "Phase 1 deployment"),
    
    # Credit Risk Model
    ("credit_risk_model", "1", "accuracy", 0.889, "test", datetime.now() - timedelta(days=4), "production", "Phase 1 deployment"),
    ("credit_risk_model", "1", "auc_roc", 0.912, "test", datetime.now() - timedelta(days=4), "production", "Phase 1 deployment"),
    ("credit_risk_model", "1", "precision", 0.875, "test", datetime.now() - timedelta(days=4), "production", "Phase 1 deployment"),
    ("credit_risk_model", "1", "recall", 0.901, "test", datetime.now() - timedelta(days=4), "production", "Phase 1 deployment"),
    
    # Customer Satisfaction Model
    ("customer_satisfaction_model", "1", "accuracy", 1.000, "test", datetime.now() - timedelta(days=1), "production", "Phase 2 deployment"),
    ("customer_satisfaction_model", "1", "precision", 1.000, "test", datetime.now() - timedelta(days=1), "production", "Phase 2 deployment"),
    ("customer_satisfaction_model", "1", "recall", 1.000, "test", datetime.now() - timedelta(days=1), "production", "Phase 2 deployment"),
    ("customer_satisfaction_model", "1", "f1_score", 1.000, "test", datetime.now() - timedelta(days=1), "production", "Phase 2 deployment")
]

from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

metrics_schema = StructType([
    StructField("model_name", StringType(), False),
    StructField("model_version", StringType(), False),
    StructField("metric_name", StringType(), False),
    StructField("metric_value", DoubleType(), False),
    StructField("dataset", StringType()),
    StructField("evaluation_date", TimestampType(), False),
    StructField("environment", StringType()),
    StructField("notes", StringType())
])

metrics_df = spark.createDataFrame(metrics_data, metrics_schema)
metrics_df.write.mode("append").saveAsTable(f"{config['catalog']}.{config['schema']}.model_metrics")

print(f"✅ Inserted {len(metrics_data)} model metrics")
print(f"   - Models tracked: fraud_detection (4 metrics), credit_risk (4 metrics), customer_satisfaction (4 metrics)")

# COMMAND ----------

# DBTITLE 1,Create Table 4: Compliance Checks
print("⚖️ Creating compliance_checks table...\n")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {config['catalog']}.{config['schema']}.compliance_checks (
    check_id STRING NOT NULL,
    user_id STRING NOT NULL,
    check_type STRING NOT NULL,  -- AML, KYC, Transaction_Velocity, Geographic_Risk
    status STRING NOT NULL,      -- Pass, Fail, Review, Pending
    risk_level STRING,           -- Low, Medium, High, Critical
    findings STRING,             -- JSON: detailed findings
    recommended_action STRING,
    checked_at TIMESTAMP NOT NULL,
    resolved_at TIMESTAMP,
    resolver STRING,
    notes STRING
)
USING DELTA
COMMENT 'AML/KYC compliance checks and risk assessments'
""")

print(f"✅ Table created: {catalog}.{schema}.compliance_checks")

# COMMAND ----------

# DBTITLE 1,Insert Sample Compliance Data
print("📥 Inserting sample compliance check data...\n")

# Sample compliance checks
compliance_data = [
    ("CHK001", "USR001", "KYC", "Pass", "Low", 
     json.dumps({"identity_verified": True, "address_verified": True, "documents": ["passport", "utility_bill"]}),
     "No action required", datetime.now() - timedelta(days=180), datetime.now() - timedelta(days=180), "AUTO", "Initial verification"),
    
    ("CHK002", "USR002", "AML", "Review", "Medium",
     json.dumps({"large_transaction_count": 3, "source_of_funds": "unclear", "jurisdictions": ["US", "CH"]}),
     "Request source of funds documentation", datetime.now() - timedelta(days=7), None, None, "High value transactions flagged"),
    
    ("CHK003", "USR003", "Transaction_Velocity", "Pass", "Low",
     json.dumps({"daily_transaction_count": 5, "weekly_average": 12, "threshold": 50}),
     "No action required", datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=1), "AUTO", "Normal activity"),
    
    ("CHK004", "USR004", "Geographic_Risk", "Pass", "Low",
     json.dumps({"locations": ["US", "CA"], "risk_countries": [], "vpn_detected": False}),
     "No action required", datetime.now() - timedelta(days=15), datetime.now() - timedelta(days=15), "AUTO", "Standard geography"),
    
    ("CHK005", "USR005", "AML", "Fail", "High",
     json.dumps({"suspicious_pattern": "structuring", "amount_range": "9000-9500", "frequency": "daily"}),
     "File SAR and freeze account", datetime.now() - timedelta(days=2), None, None, "Potential structuring detected"),
    
    ("CHK006", "USR002", "KYC", "Review", "Medium",
     json.dumps({"expired_documents": ["drivers_license"], "last_update": "2024-01-15"}),
     "Request updated identification", datetime.now() - timedelta(days=30), None, None, "Annual KYC refresh"),
    
    ("CHK007", "USR001", "Transaction_Velocity", "Pass", "Low",
     json.dumps({"daily_transaction_count": 8, "weekly_average": 15, "threshold": 50}),
     "No action required", datetime.now(), datetime.now(), "AUTO", "Normal activity"),
    
    ("CHK008", "USR003", "AML", "Pass", "Low",
     json.dumps({"pep_screening": "clear", "sanctions_screening": "clear", "adverse_media": "none"}),
     "No action required", datetime.now() - timedelta(days=90), datetime.now() - timedelta(days=90), "AUTO", "Quarterly AML screening")
]

from pyspark.sql.types import StructType, StructField, StringType, TimestampType

compliance_schema = StructType([
    StructField("check_id", StringType(), False),
    StructField("user_id", StringType(), False),
    StructField("check_type", StringType(), False),
    StructField("status", StringType(), False),
    StructField("risk_level", StringType()),
    StructField("findings", StringType()),
    StructField("recommended_action", StringType()),
    StructField("checked_at", TimestampType(), False),
    StructField("resolved_at", TimestampType()),
    StructField("resolver", StringType()),
    StructField("notes", StringType())
])

compliance_df = spark.createDataFrame(compliance_data, compliance_schema)
compliance_df.write.mode("append").saveAsTable(f"{config['catalog']}.{config['schema']}.compliance_checks")

print(f"✅ Inserted {len(compliance_data)} compliance checks")
print(f"   - Check Types: KYC (2), AML (3), Transaction_Velocity (2), Geographic_Risk (1)")
print(f"   - Statuses: Pass (5), Review (2), Fail (1)")

# COMMAND ----------

# DBTITLE 1,Create Table 5: Performance Reports
print("📈 Creating performance_reports table...\n")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {config['catalog']}.{config['schema']}.performance_reports (
    report_id STRING NOT NULL,
    portfolio_id STRING NOT NULL,
    period STRING NOT NULL,         -- Daily, Weekly, Monthly, Quarterly, Annual, YTD
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    roi DECIMAL(10, 4),            -- Return on Investment %
    total_return DECIMAL(18, 2),    -- Absolute return in dollars
    sharpe_ratio DECIMAL(10, 4),
    sortino_ratio DECIMAL(10, 4),
    max_drawdown DECIMAL(10, 4),
    volatility DECIMAL(10, 4),
    alpha DECIMAL(10, 4),
    beta DECIMAL(10, 4),
    benchmark_return DECIMAL(10, 4), -- S&P 500 or other benchmark
    metrics STRING,                  -- JSON: additional metrics
    generated_at TIMESTAMP NOT NULL
)
USING DELTA
COMMENT 'Portfolio performance metrics and analytics'
""")

print(f"✅ Table created: {catalog}.{schema}.performance_reports")

# COMMAND ----------

# DBTITLE 1,Insert Sample Performance Reports
from datetime import date

print("📥 Inserting sample performance reports...\n")

# Sample performance reports
performance_data = [
    ("PERF001", "PORT001", "Quarterly", date(2026, 5, 1), date(2026, 8, 1), 
     4.25, 10625.00, 0.85, 0.92, 5.8, 8.2, 0.5, 0.88, 6.1,
     json.dumps({"dividend_yield": 2.1, "expense_ratio": 0.15}),
     datetime.now() - timedelta(days=10)),
    
    ("PERF002", "PORT002", "Quarterly", date(2026, 5, 1), date(2026, 8, 1),
     8.75, 15750.00, 1.15, 1.28, 12.3, 15.6, 2.3, 1.22, 6.1,
     json.dumps({"tech_allocation": 65, "sector_concentration": "high"}),
     datetime.now() - timedelta(days=10)),
    
    ("PERF003", "PORT003", "Monthly", date(2026, 7, 1), date(2026, 8, 1),
     2.1, 6720.00, 0.95, 1.05, 3.2, 6.8, 0.8, 0.95, 2.2,
     json.dumps({"rebalanced": True, "dividend_income": 850}),
     datetime.now() - timedelta(days=5)),
    
    ("PERF004", "PORT004", "YTD", date(2026, 1, 1), date(2026, 8, 1),
     3.8, 17100.00, 0.72, 0.78, 4.1, 5.5, -0.2, 0.75, 6.5,
     json.dumps({"income_focus": True, "fixed_income_return": 4.2}),
     datetime.now() - timedelta(days=3)),
    
    ("PERF005", "PORT005", "Quarterly", date(2026, 5, 1), date(2026, 8, 1),
     15.2, 14440.00, 1.42, 1.55, 18.5, 22.1, 8.8, 1.45, 6.1,
     json.dumps({"high_risk": True, "tech_heavy": True}),
     datetime.now() - timedelta(days=10))
]

from pyspark.sql.types import StructType, StructField, StringType, DecimalType, DateType, TimestampType
from decimal import Decimal

perf_schema = StructType([
    StructField("report_id", StringType(), False),
    StructField("portfolio_id", StringType(), False),
    StructField("period", StringType(), False),
    StructField("start_date", DateType(), False),
    StructField("end_date", DateType(), False),
    StructField("roi", DecimalType(10, 4)),
    StructField("total_return", DecimalType(18, 2)),
    StructField("sharpe_ratio", DecimalType(10, 4)),
    StructField("sortino_ratio", DecimalType(10, 4)),
    StructField("max_drawdown", DecimalType(10, 4)),
    StructField("volatility", DecimalType(10, 4)),
    StructField("alpha", DecimalType(10, 4)),
    StructField("beta", DecimalType(10, 4)),
    StructField("benchmark_return", DecimalType(10, 4)),
    StructField("metrics", StringType()),
    StructField("generated_at", TimestampType(), False)
])

# Convert float values to Decimal for DecimalType columns
performance_data_converted = [
    (row[0], row[1], row[2], row[3], row[4],
     Decimal(str(row[5])) if row[5] is not None else None,
     Decimal(str(row[6])) if row[6] is not None else None,
     Decimal(str(row[7])) if row[7] is not None else None,
     Decimal(str(row[8])) if row[8] is not None else None,
     Decimal(str(row[9])) if row[9] is not None else None,
     Decimal(str(row[10])) if row[10] is not None else None,
     Decimal(str(row[11])) if row[11] is not None else None,
     Decimal(str(row[12])) if row[12] is not None else None,
     Decimal(str(row[13])) if row[13] is not None else None,
     row[14], row[15])
    for row in performance_data
]

perf_df = spark.createDataFrame(performance_data_converted, perf_schema)
perf_df.write.mode("append").saveAsTable(f"{config['catalog']}.{config['schema']}.performance_reports")

print(f"✅ Inserted {len(performance_data)} performance reports")
print(f"   - Best ROI: PORT005 (15.2% quarterly)")
print(f"   - Best Sharpe Ratio: PORT005 (1.42)")
print(f"   - Most Conservative: PORT004 (0.72 Sharpe)")

# COMMAND ----------

# DBTITLE 1,Create Table 6: Investment Recommendations
print("💡 Creating investment_recommendations table...\n")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {config['catalog']}.{config['schema']}.investment_recommendations (
    recommendation_id STRING NOT NULL,
    user_id STRING NOT NULL,
    portfolio_id STRING,
    symbol STRING NOT NULL,
    asset_name STRING,
    action STRING NOT NULL,         -- Buy, Sell, Hold, Rebalance
    quantity DECIMAL(18, 4),
    target_price DECIMAL(18, 4),
    confidence DECIMAL(5, 2),       -- 0-100%
    reasoning STRING,               -- AI-generated explanation
    expected_return DECIMAL(10, 4),
    risk_rating STRING,             -- Low, Medium, High
    time_horizon STRING,            -- Short, Medium, Long
    created_at TIMESTAMP NOT NULL,
    expires_at TIMESTAMP,
    status STRING                   -- Pending, Accepted, Rejected, Expired
)
USING DELTA
COMMENT 'AI-generated investment recommendations and actions'
""")

print(f"✅ Table created: {config['catalog']}.{config['schema']}.investment_recommendations")

# COMMAND ----------

# DBTITLE 1,Insert Sample Investment Recommendations
print("📥 Inserting sample investment recommendations...\n")

# Sample recommendations
recommendations_data = [
    ("REC001", "USR001", "PORT001", "VTI", "Total Stock Market ETF", "Buy", 50.00, 258.40, 85.5,
     "Diversify stock holdings with broad market exposure. Current allocation in individual stocks is high.",
     7.2, "Low", "Long", datetime.now() - timedelta(days=5), datetime.now() + timedelta(days=25), "Pending"),
    
    ("REC002", "USR002", "PORT002", "AGG", "Core Bond ETF", "Buy", 100.00, 98.75, 78.0,
     "Reduce portfolio volatility by adding fixed income. Current bond allocation (15%) below aggressive target.",
     4.5, "Low", "Medium", datetime.now() - timedelta(days=3), datetime.now() + timedelta(days=27), "Pending"),
    
    ("REC003", "USR002", "PORT002", "TSLA", "Tesla Inc.", "Sell", 20.00, 245.80, 72.0,
     "Take profits and reduce concentration risk. TSLA represents 12% of portfolio (above 10% threshold).",
     None, "Medium", "Short", datetime.now() - timedelta(days=2), datetime.now() + timedelta(days=28), "Accepted"),
    
    ("REC004", "USR003", "PORT003", "AAPL", "Apple Inc.", "Hold", None, None, 88.5,
     "Maintain current position. Strong fundamentals, within target allocation.",
     6.8, "Low", "Long", datetime.now() - timedelta(days=7), datetime.now() + timedelta(days=23), "Accepted"),
    
    ("REC005", "USR004", "PORT004", "BND", "Total Bond Market ETF", "Buy", 150.00, 72.15, 91.0,
     "Enhance income generation. Current yield 3.2%, recommended increase to 4.5% for retirement goals.",
     5.1, "Low", "Long", datetime.now() - timedelta(days=1), datetime.now() + timedelta(days=29), "Pending"),
    
    ("REC006", "USR005", "PORT005", "NVDA", "NVIDIA Corp", "Buy", 10.00, 875.20, 68.0,
     "AI sector exposure. High growth potential but increases portfolio risk. Limit to 5% allocation.",
     22.5, "High", "Medium", datetime.now(), datetime.now() + timedelta(days=30), "Pending"),
    
    ("REC007", "USR003", "PORT003", "SPY", "S&P 500 ETF", "Rebalance", 25.00, 524.60, 82.0,
     "Quarterly rebalancing needed. Current allocation 58%, target 60%. Add shares to maintain balance.",
     7.5, "Low", "Long", datetime.now() - timedelta(days=4), datetime.now() + timedelta(days=26), "Pending"),
    
    ("REC008", "USR001", "PORT001", "TLT", "Long-Term Treasury ETF", "Buy", 30.00, 92.30, 75.5,
     "Interest rate environment favorable for long-duration bonds. Adds stability to conservative portfolio.",
     6.2, "Medium", "Long", datetime.now() - timedelta(days=10), datetime.now() + timedelta(days=20), "Expired")
]

from pyspark.sql.types import StructType, StructField, StringType, DecimalType, TimestampType
from decimal import Decimal

rec_schema = StructType([
    StructField("recommendation_id", StringType(), False),
    StructField("user_id", StringType(), False),
    StructField("portfolio_id", StringType()),
    StructField("symbol", StringType(), False),
    StructField("asset_name", StringType()),
    StructField("action", StringType(), False),
    StructField("quantity", DecimalType(18, 4)),
    StructField("target_price", DecimalType(18, 4)),
    StructField("confidence", DecimalType(5, 2)),
    StructField("reasoning", StringType()),
    StructField("expected_return", DecimalType(10, 4)),
    StructField("risk_rating", StringType()),
    StructField("time_horizon", StringType()),
    StructField("created_at", TimestampType(), False),
    StructField("expires_at", TimestampType()),
    StructField("status", StringType())
])

# Convert float values to Decimal for DecimalType columns
recommendations_data_converted = [
    (row[0], row[1], row[2], row[3], row[4], row[5],
     Decimal(str(row[6])) if row[6] is not None else None,  # quantity
     Decimal(str(row[7])) if row[7] is not None else None,  # target_price
     Decimal(str(row[8])) if row[8] is not None else None,  # confidence
     row[9],
     Decimal(str(row[10])) if row[10] is not None else None,  # expected_return
     row[11], row[12], row[13], row[14], row[15])
    for row in recommendations_data
]

rec_df = spark.createDataFrame(recommendations_data_converted, rec_schema)
rec_df.write.mode("append").saveAsTable(f"{config['catalog']}.{config['schema']}.investment_recommendations")

print(f"✅ Inserted {len(recommendations_data)} investment recommendations")
print(f"   - Actions: Buy (5), Sell (1), Hold (1), Rebalance (1)")
print(f"   - Avg Confidence: {sum([r[8] for r in recommendations_data])/len(recommendations_data):.1f}%")

# COMMAND ----------

# DBTITLE 1,Verify All Tables Created
# MAGIC %sql
# MAGIC -- Verify all 6 new tables exist and have data
# MAGIC SELECT 'portfolios' as table_name, COUNT(*) as row_count FROM databricks_apps.finance_ai_platform.portfolios
# MAGIC UNION ALL
# MAGIC SELECT 'watchlist', COUNT(*) FROM databricks_apps.finance_ai_platform.watchlist
# MAGIC UNION ALL
# MAGIC SELECT 'model_metrics', COUNT(*) FROM databricks_apps.finance_ai_platform.model_metrics
# MAGIC UNION ALL
# MAGIC SELECT 'compliance_checks', COUNT(*) FROM databricks_apps.finance_ai_platform.compliance_checks
# MAGIC UNION ALL
# MAGIC SELECT 'performance_reports', COUNT(*) FROM databricks_apps.finance_ai_platform.performance_reports
# MAGIC UNION ALL
# MAGIC SELECT 'investment_recommendations', COUNT(*) FROM databricks_apps.finance_ai_platform.investment_recommendations
# MAGIC ORDER BY table_name

# COMMAND ----------

# DBTITLE 1,Summary & Next Steps
# MAGIC %md
# MAGIC ## ✅ Phase 3 Tables Created Successfully!
# MAGIC
# MAGIC ### Tables Summary:
# MAGIC
# MAGIC | Table | Row Count | Purpose |
# MAGIC | --- | --- | --- |
# MAGIC | **portfolios** | 5 | User investment portfolios with allocations |
# MAGIC | **watchlist** | 8 | Asset tracking with price alerts |
# MAGIC | **model_metrics** | 12 | ML model performance tracking |
# MAGIC | **compliance_checks** | 8 | AML/KYC compliance assessments |
# MAGIC | **performance_reports** | 5 | Portfolio performance analytics |
# MAGIC | **investment_recommendations** | 8 | AI-generated investment advice |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 📁 Unity Catalog Location:
# MAGIC
# MAGIC **Catalog:** `databricks_apps`  
# MAGIC **Schema:** `finance_ai_platform`
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🧾 Next Steps:
# MAGIC
# MAGIC 1. **Add to Genie Space:**
# MAGIC    - Navigate to your existing Genie Space
# MAGIC    - Add all 6 new tables for natural language querying
# MAGIC    - Test queries like: "Show me aggressive portfolios with ROI > 10%"
# MAGIC
# MAGIC 2. **Proceed to Notebook 11:**
# MAGIC    - Build the Investment Portfolio Agent
# MAGIC    - Implement Modern Portfolio Theory optimization
# MAGIC    - Create portfolio recommendations
# MAGIC
# MAGIC 3. **Continue Phase 3:**
# MAGIC    - Notebook 12: Compliance Monitoring Agent
# MAGIC    - Notebook 13: Performance Analytics Agent
# MAGIC    - Notebook 14: Deploy All Agents
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 📊 Sample Genie Queries to Try:
# MAGIC
# MAGIC **Investment:**
# MAGIC * "Show me all aggressive portfolios"
# MAGIC * "What's the total value across all portfolios?"
# MAGIC * "Show watchlist items with price alerts set"
# MAGIC
# MAGIC **Compliance:**
# MAGIC * "Show all failed or pending compliance checks"
# MAGIC * "Which users have high risk compliance issues?"
# MAGIC * "List all AML checks from the last 30 days"
# MAGIC
# MAGIC **Performance:**
# MAGIC * "Show portfolios with the highest Sharpe ratio"
# MAGIC * "What are the top performing portfolios by ROI?"
# MAGIC * "Show model metrics for fraud detection"
# MAGIC
# MAGIC **Recommendations:**
# MAGIC * "Show all pending buy recommendations"
# MAGIC * "Which recommendations have highest confidence?"
# MAGIC * "Show recommendations for aggressive portfolios"