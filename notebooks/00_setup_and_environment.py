# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,🚀 FinanceAI Platform - Setup and Environment
# MAGIC %md
# MAGIC # 🚀 FinanceAI Platform - Setup and Environment
# MAGIC
# MAGIC ## Project Overview
# MAGIC
# MAGIC Welcome to the **FinanceAI Platform** - a multi-agent financial intelligence system built with Databricks' latest AI technologies.
# MAGIC
# MAGIC ### What We're Building
# MAGIC
# MAGIC A comprehensive financial services platform featuring:
# MAGIC
# MAGIC * **Multiple AI Agents**: Fraud detection, credit risk, compliance, customer service
# MAGIC * **Agent Bricks Integration**: OpenAI Agents SDK for orchestration
# MAGIC * **Genie Integration**: Natural language analytics
# MAGIC * **Real-time ML Models**: Production-ready financial models
# MAGIC * **Streamlit App**: Professional multi-tab interface
# MAGIC
# MAGIC ### Development Approach
# MAGIC
# MAGIC 1. ✅ **Setup** (this notebook) - Environment and dependencies
# MAGIC 2. 📊 **Data Generation** - Create sample financial datasets
# MAGIC 3. 🧠 **Genie Setup** - Configure natural language analytics
# MAGIC 4. 🚨 **Fraud Agent** - Build fraud detection agent
# MAGIC 5. 💳 **Credit Agent** - Build credit risk agent
# MAGIC 6. 🤖 **Agent Framework** - Multi-agent orchestration
# MAGIC 7. 📱 **App Development** - Create and deploy Streamlit app
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Let's start by setting up your environment!**

# COMMAND ----------

# DBTITLE 1,Check Python Version
import sys
import platform

print(f"Python Version: {sys.version}")
print(f"Platform: {platform.platform()}")
print(f"\n✅ Python environment ready!")

# COMMAND ----------

# DBTITLE 1,Install Required Packages
# Install core dependencies
%pip install --quiet \
    databricks-agents \
    streamlit \
    pandas \
    numpy \
    scikit-learn \
    plotly \
    faker

print("\n✅ All packages installed successfully!")

# COMMAND ----------

# DBTITLE 1,Import Core Libraries
# Core libraries
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

# Databricks specific
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, lit

# ML libraries
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score

# Visualization
import plotly.express as px
import plotly.graph_objects as go

print("✅ All libraries imported successfully!")

# COMMAND ----------

# DBTITLE 1,Check Unity Catalog Access
# Check Unity Catalog availability
try:
    catalogs = spark.sql("SHOW CATALOGS").collect()
    print("✅ Unity Catalog is available!\n")
    print("Available Catalogs:")
    for catalog in catalogs:
        print(f"  - {catalog[0]}")
    
    # Set default catalog (you can change this)
    default_catalog = "databricks_apps"  # or use your preferred catalog
    print(f"\n📌 Will use catalog: {default_catalog}")
    
except Exception as e:
    print(f"⚠️ Unity Catalog access issue: {e}")
    print("You may need to configure catalog access.")

# COMMAND ----------

# DBTITLE 1,Project Configuration
# Project configuration
config = {
    "project_name": "FinanceAI Platform",
    "catalog": "databricks_apps",  # Change if needed
    "schema": "finance_ai_platform",  # Will create this schema
    "data_path": "/Workspace/Users/mearionline@gmail.com/databricks_apps/databricks/data",
    "app_path": "/Workspace/Users/mearionline@gmail.com/databricks_apps/databricks/app",
    "git_repo": "https://github.com/arijit1987/databricks.git"
}

print("📋 Project Configuration:")
for key, value in config.items():
    print(f"  {key}: {value}")

# Store config for use in other notebooks
dbutils.jobs.taskValues.set(key="config", value=json.dumps(config))
print("\n✅ Configuration saved!")

# COMMAND ----------

# DBTITLE 1,Create Unity Catalog Schema
# MAGIC %sql
# MAGIC -- Create schema for our financial data
# MAGIC CREATE SCHEMA IF NOT EXISTS databricks_apps.finance_ai_platform
# MAGIC COMMENT 'FinanceAI Platform - Financial Services Multi-Agent System';
# MAGIC
# MAGIC -- Verify schema creation
# MAGIC SHOW SCHEMAS IN databricks_apps;

# COMMAND ----------

# DBTITLE 1,Check Genie Availability
# Check if Genie/AI features are available
try:
    # Try to check for Genie Spaces (this may vary based on your Databricks version)
    print("🧠 Checking Genie and AI capabilities...\n")
    
    # Check for AI SQL functions
    ai_functions = spark.sql("""
        SHOW FUNCTIONS LIKE 'ai_%'
    """).collect()
    
    if ai_functions:
        print("✅ AI SQL Functions are available:")
        for func in ai_functions[:5]:  # Show first 5
            print(f"  - {func[0]}")
        if len(ai_functions) > 5:
            print(f"  ... and {len(ai_functions) - 5} more")
    else:
        print("⚠️ AI SQL Functions may not be available in free tier")
        print("   We'll use custom ML models instead!")
    
    print("\n📝 Note: Genie Spaces will be set up in notebook 02")
    
except Exception as e:
    print(f"ℹ️ Some AI features may require paid tier: {e}")
    print("   We'll use alternative approaches where needed!")

# COMMAND ----------

# DBTITLE 1,Environment Summary
# MAGIC %md
# MAGIC ## ✅ Environment Setup Complete!
# MAGIC
# MAGIC ### What We've Configured:
# MAGIC
# MAGIC 1. ✅ Python environment and packages
# MAGIC 2. ✅ Unity Catalog access
# MAGIC 3. ✅ Project configuration
# MAGIC 4. ✅ Database schema created
# MAGIC 5. ✅ AI capabilities checked
# MAGIC
# MAGIC ### Next Steps:
# MAGIC
# MAGIC **Proceed to the next notebook:**
# MAGIC
# MAGIC 👉 **01_generate_sample_data.ipynb**
# MAGIC
# MAGIC In the next notebook, we'll:
# MAGIC * Generate realistic financial transaction data
# MAGIC * Create customer profiles
# MAGIC * Generate loan application data
# MAGIC * Save data to Unity Catalog tables
# MAGIC * Prepare data for our AI agents
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Ready to continue?** Open the next notebook and start building! 🚀

# COMMAND ----------

