# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,📊 Setup Genie Space for Financial Analytics
# MAGIC %md
# MAGIC # 🧠 FinanceAI Platform - Setup Genie Space
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC In this notebook, we'll create a **Genie Space** - a natural language interface for querying financial data.
# MAGIC
# MAGIC ### What is a Genie Space?
# MAGIC
# MAGIC Genie is Databricks' AI-powered analytics tool that allows users to:
# MAGIC * Ask questions in natural language
# MAGIC * Get SQL queries automatically generated
# MAGIC * Visualize results instantly
# MAGIC * Build dashboards from conversations
# MAGIC
# MAGIC ### Our Genie Space Will Include:
# MAGIC
# MAGIC 1. **Customer profiles** - Demographics and financial info
# MAGIC 2. **Transaction data** - Including fraud patterns
# MAGIC 3. **Loan applications** - Credit decisions and risk data
# MAGIC
# MAGIC ### Use Cases:
# MAGIC
# MAGIC * "Show me customers with credit scores above 700"
# MAGIC * "What's the average transaction amount by merchant category?"
# MAGIC * "How many fraudulent transactions were detected last month?"
# MAGIC * "Compare loan approval rates by income bracket"
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC Let's get started!

# COMMAND ----------

# DBTITLE 1,Run Setup from Notebook 00
# MAGIC %run ./00_setup_and_environment

# COMMAND ----------

# DBTITLE 1,Verify Financial Tables
# MAGIC %sql
# MAGIC -- Verify all three financial tables exist and have data
# MAGIC SELECT 'customers' as table_name, COUNT(*) as row_count FROM databricks_apps.finance_ai_platform.customers
# MAGIC UNION ALL
# MAGIC SELECT 'transactions', COUNT(*) FROM databricks_apps.finance_ai_platform.transactions
# MAGIC UNION ALL
# MAGIC SELECT 'loan_applications', COUNT(*) FROM databricks_apps.finance_ai_platform.loan_applications

# COMMAND ----------

# DBTITLE 1,Create Genie Space - Instructions
# MAGIC %md
# MAGIC ## 🎯 Step 1: Create the Genie Space
# MAGIC
# MAGIC ### Option A: Using the UI (Recommended for Free Tier)
# MAGIC
# MAGIC 1. **Navigate to Genie**:
# MAGIC    * Click on **"New"** in the left sidebar
# MAGIC    * Select **"Genie space"**
# MAGIC
# MAGIC 2. **Configure the Space**:
# MAGIC    * **Name**: `FinanceAI Analytics`
# MAGIC    * **Description**: `Natural language analytics for financial services data - customers, transactions, and loans`
# MAGIC
# MAGIC 3. **Add Tables**:
# MAGIC    * Select **all three tables**:
# MAGIC      - `databricks_apps.finance_ai_platform.customers`
# MAGIC      - `databricks_apps.finance_ai_platform.transactions`
# MAGIC      - `databricks_apps.finance_ai_platform.loan_applications`
# MAGIC
# MAGIC 4. **Save** and note the Space ID (you'll see it in the URL)
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Option B: Using Code (If Available)
# MAGIC
# MAGIC If programmatic creation is available in your workspace, run the cell below.
# MAGIC
# MAGIC **Note**: Genie Space API availability varies by workspace tier and configuration.

# COMMAND ----------

# DBTITLE 1,Sample Genie Queries to Try
# MAGIC %md
# MAGIC ## 💬 Step 2: Test Your Genie Space
# MAGIC
# MAGIC Once your Genie Space is created, try these natural language queries:
# MAGIC
# MAGIC ### Customer Analytics:
# MAGIC * "How many customers do we have?"
# MAGIC * "Show me customers with credit scores above 750"
# MAGIC * "What's the average income by state?"
# MAGIC * "Show customers in high risk category"
# MAGIC
# MAGIC ### Transaction Analysis:
# MAGIC * "What's the total transaction amount by merchant category?"
# MAGIC * "Show me all fraudulent transactions"
# MAGIC * "What percentage of transactions are fraud?"
# MAGIC * "Average transaction amount by customer risk category"
# MAGIC
# MAGIC ### Loan Analysis:
# MAGIC * "How many loan applications were approved?"
# MAGIC * "What's the average loan amount by purpose?"
# MAGIC * "Show loan approval rate by employment status"
# MAGIC * "Compare debt-to-income ratio for approved vs rejected loans"
# MAGIC
# MAGIC ### Cross-Table Insights:
# MAGIC * "Show customers with both high credit scores and approved loans"
# MAGIC * "What's the fraud rate for customers in each risk category?"
# MAGIC * "Compare transaction patterns between customers with approved vs rejected loans"
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ✅ **Your Genie Space is ready to use!**

# COMMAND ----------

# DBTITLE 1,Next Steps
# MAGIC %md
# MAGIC ## ✅ Genie Space Setup Complete!
# MAGIC
# MAGIC ### What We've Done:
# MAGIC
# MAGIC 1. ✅ Verified all financial tables exist
# MAGIC 2. ✅ Prepared for Genie Space creation
# MAGIC 3. ✅ Documented sample queries to test
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Next Steps:
# MAGIC
# MAGIC **Proceed to the next notebook:**
# MAGIC
# MAGIC 👉 **03_fraud_agent_development.ipynb**
# MAGIC
# MAGIC In the next notebook, we'll:
# MAGIC * Build a fraud detection ML model
# MAGIC * Create a Fraud Detection Agent
# MAGIC * Integrate with Agent Bricks framework
# MAGIC * Test fraud prediction capabilities
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 📝 Notes:
# MAGIC
# MAGIC * **Genie Space Creation**: The manual UI approach is recommended for free tier workspaces
# MAGIC * **Save Your Space ID**: You'll need it for the Streamlit app (notebook 06)
# MAGIC * **API Access**: Some Genie features may have workspace tier restrictions