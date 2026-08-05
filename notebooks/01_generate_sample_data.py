# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,📊 FinanceAI Platform - Generate Sample Financial Data
# MAGIC %md
# MAGIC # 📊 FinanceAI Platform - Generate Sample Financial Data
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC This notebook generates realistic financial datasets for training and testing our AI agents:
# MAGIC
# MAGIC * **Transactions Dataset**: 10,000+ financial transactions with fraud patterns
# MAGIC * **Customer Profiles**: 1,000+ customer records with demographics
# MAGIC * **Loan Applications**: 500+ loan applications with approval outcomes
# MAGIC
# MAGIC All data will be saved to Unity Catalog:
# MAGIC - `databricks_apps.finance_ai_platform.transactions`
# MAGIC - `databricks_apps.finance_ai_platform.customers`
# MAGIC - `databricks_apps.finance_ai_platform.loan_applications`
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Let's generate realistic financial data!**

# COMMAND ----------

# DBTITLE 1,Run Setup from Notebook 00
# MAGIC %run ./00_setup_and_environment

# COMMAND ----------

# DBTITLE 1,Import Libraries
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from faker import Faker
import random

# Databricks specific
from pyspark.sql import SparkSession
import pyspark.sql.types as T
from pyspark.sql.functions import col

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Initialize Faker
fake = Faker()
Faker.seed(42)

print("✅ Libraries imported successfully!")

# COMMAND ----------

# DBTITLE 1,Load Configuration
# Config already loaded from notebook 00 via %run
# Just verify it's available
print(f"📋 Using: {catalog}.{schema}")
print(f"📁 Data path: {config['data_path']}")
print("✅ Configuration verified!")

# COMMAND ----------

# DBTITLE 1,Section 1: Generate Customer Profiles
# MAGIC %md
# MAGIC ## 👥 Section 1: Generate Customer Profiles
# MAGIC
# MAGIC Creating 1,000+ customer profiles with:
# MAGIC - Demographics (age, gender, location)
# MAGIC - Financial profile (income, credit score)
# MAGIC - Account information
# MAGIC - Risk categories

# COMMAND ----------

# DBTITLE 1,Generate Customer Data
# Generate customer profiles
num_customers = 1000

print(f"Generating {num_customers} customer profiles...\n")

customers_data = []

for i in range(num_customers):
    customer = {
        'customer_id': f'CUST_{i+1:06d}',
        'first_name': fake.first_name(),
        'last_name': fake.last_name(),
        'email': fake.email(),
        'phone': fake.phone_number(),
        'date_of_birth': fake.date_of_birth(minimum_age=18, maximum_age=80),
        'gender': random.choice(['M', 'F', 'Other']),
        'address': fake.street_address(),
        'city': fake.city(),
        'state': fake.state_abbr(),
        'zip_code': fake.zipcode(),
        'country': 'USA',
        'account_open_date': fake.date_between(start_date='-10y', end_date='today'),
        'annual_income': np.random.randint(20000, 200000),
        'credit_score': np.random.randint(300, 850),
        'employment_status': random.choice(['Employed', 'Self-Employed', 'Unemployed', 'Retired']),
        'account_balance': round(np.random.uniform(0, 50000), 2),
        'risk_category': random.choice(['Low', 'Medium', 'High']),
        'kyc_verified': random.choice([True, False])
    }
    customers_data.append(customer)

# Create pandas DataFrame
customers_df = pd.DataFrame(customers_data)

print(f"✅ Generated {len(customers_df)} customer profiles")
print(f"\nSample data:")
print(customers_df.head(3))

# COMMAND ----------

# DBTITLE 1,Save Customers to Unity Catalog
# Convert to Spark DataFrame and save
print(f"\nSaving customers to {catalog}.{schema}.customers...\n")

customers_spark_df = spark.createDataFrame(customers_df)

# Write to Unity Catalog
customers_spark_df.write \
    .mode("overwrite") \
    .option("mergeSchema", "true") \
    .saveAsTable(f"{catalog}.{schema}.customers")

print(f"✅ Saved {customers_spark_df.count()} customers to Unity Catalog")

# Verify
result = spark.sql(f"SELECT COUNT(*) as count FROM {catalog}.{schema}.customers").collect()[0]
print(f"✅ Verification: {result['count']} records in table")

# COMMAND ----------

# DBTITLE 1,Section 2: Generate Transaction Data
# MAGIC %md
# MAGIC ## 💳 Section 2: Generate Transaction Data
# MAGIC
# MAGIC Creating 10,000+ transactions with:
# MAGIC - Normal transaction patterns
# MAGIC - Fraudulent transaction patterns (5-10%)
# MAGIC - Features for fraud detection model
# MAGIC - Realistic merchant categories and amounts

# COMMAND ----------

# DBTITLE 1,Generate Transaction Data
# Generate transactions
num_transactions = 10000
fraud_rate = 0.08  # 8% fraud rate

print(f"Generating {num_transactions} transactions...\n")

customer_ids = customers_df['customer_id'].tolist()
merchant_categories = ['Grocery', 'Gas Station', 'Restaurant', 'Online Retail', 'Electronics', 
                      'Pharmacy', 'Travel', 'Entertainment', 'Utilities', 'Other']

transactions_data = []

for i in range(num_transactions):
    # Random customer
    customer_id = random.choice(customer_ids)
    
    # Is this a fraud transaction?
    is_fraud = random.random() < fraud_rate
    
    # Transaction timestamp (last 6 months)
    transaction_date = fake.date_time_between(start_date='-6m', end_date='now')
    
    # Amount based on fraud status
    if is_fraud:
        # Fraudulent transactions tend to be larger or unusual
        amount = round(np.random.choice([
            np.random.uniform(500, 5000),  # Large amounts
            np.random.uniform(0.01, 1),    # Micro transactions
            np.random.uniform(100, 300)    # Round numbers
        ]), 2)
    else:
        # Normal transactions
        amount = round(np.random.lognormal(4, 1), 2)  # Log-normal distribution
        amount = min(amount, 1000)  # Cap at $1000
    
    # Location
    if is_fraud:
        # Fraudulent transactions might be from unusual locations
        location = random.choice([fake.city(), 'Foreign Country', 'Unknown'])
    else:
        location = fake.city()
    
    transaction = {
        'transaction_id': f'TXN_{i+1:08d}',
        'customer_id': customer_id,
        'transaction_date': transaction_date,
        'amount': amount,
        'merchant_name': fake.company(),
        'merchant_category': random.choice(merchant_categories),
        'transaction_type': random.choice(['Purchase', 'Withdrawal', 'Transfer', 'Payment']),
        'location': location,
        'latitude': float(fake.latitude()),
        'longitude': float(fake.longitude()),
        'device_type': random.choice(['Mobile', 'Desktop', 'ATM', 'POS']),
        'is_online': random.choice([True, False]),
        'hour_of_day': transaction_date.hour,
        'day_of_week': transaction_date.strftime('%A'),
        'is_fraud': is_fraud,
        'fraud_score': round(random.uniform(0.7, 0.99), 3) if is_fraud else round(random.uniform(0, 0.3), 3)
    }
    transactions_data.append(transaction)

# Create DataFrame
transactions_df = pd.DataFrame(transactions_data)

print(f"✅ Generated {len(transactions_df)} transactions")
print(f"   - Normal transactions: {(~transactions_df['is_fraud']).sum()}")
print(f"   - Fraudulent transactions: {transactions_df['is_fraud'].sum()}")
print(f"\nSample data:")
print(transactions_df.head(3))

# COMMAND ----------

# DBTITLE 1,Save Transactions to Unity Catalog
# Convert to Spark DataFrame and save
print(f"\nSaving transactions to {catalog}.{schema}.transactions...\n")

transactions_spark_df = spark.createDataFrame(transactions_df)

# Write to Unity Catalog
transactions_spark_df.write \
    .mode("overwrite") \
    .option("mergeSchema", "true") \
    .saveAsTable(f"{catalog}.{schema}.transactions")

print(f"✅ Saved {transactions_spark_df.count()} transactions to Unity Catalog")

# Verify fraud distribution
fraud_stats = spark.sql(f"""
    SELECT 
        is_fraud,
        COUNT(*) as count,
        ROUND(AVG(amount), 2) as avg_amount
    FROM {catalog}.{schema}.transactions
    GROUP BY is_fraud
""").toPandas()

print(f"\n✅ Fraud distribution:")
print(fraud_stats)

# COMMAND ----------

# DBTITLE 1,Section 3: Generate Loan Applications
# MAGIC %md
# MAGIC ## 💰 Section 3: Generate Loan Applications
# MAGIC
# MAGIC Creating 500+ loan applications with:
# MAGIC - Applicant information
# MAGIC - Loan details (amount, term, purpose)
# MAGIC - Employment and financial data
# MAGIC - Approval status and credit decision

# COMMAND ----------

# DBTITLE 1,Generate Loan Application Data
# Generate loan applications
num_loans = 500
approval_rate = 0.65  # 65% approval rate

print(f"Generating {num_loans} loan applications...\n")

loan_purposes = ['Home Purchase', 'Refinance', 'Auto Loan', 'Personal Loan', 
                'Business Loan', 'Education', 'Debt Consolidation']

loan_applications_data = []

for i in range(num_loans):
    # Random customer
    customer = customers_df.sample(1).iloc[0]
    
    # Loan amount based on income
    max_loan = customer['annual_income'] * 3
    loan_amount = round(np.random.uniform(5000, min(max_loan, 500000)), 2)
    
    # Loan term (months)
    loan_term = random.choice([12, 24, 36, 48, 60, 84, 120, 180, 240, 360])
    
    # Interest rate based on credit score
    if customer['credit_score'] >= 750:
        interest_rate = round(np.random.uniform(3.0, 5.0), 2)
    elif customer['credit_score'] >= 650:
        interest_rate = round(np.random.uniform(5.0, 8.0), 2)
    else:
        interest_rate = round(np.random.uniform(8.0, 15.0), 2)
    
    # Approval decision based on multiple factors
    approval_score = (
        (customer['credit_score'] / 850) * 0.4 +
        (min(customer['annual_income'], 150000) / 150000) * 0.3 +
        (1 if customer['employment_status'] in ['Employed', 'Self-Employed'] else 0) * 0.2 +
        (1 - (loan_amount / max_loan)) * 0.1
    )
    
    is_approved = approval_score > 0.5 or random.random() < approval_rate
    
    loan = {
        'loan_id': f'LOAN_{i+1:06d}',
        'customer_id': customer['customer_id'],
        'application_date': fake.date_between(start_date='-2y', end_date='today'),
        'loan_amount': loan_amount,
        'loan_term_months': loan_term,
        'loan_purpose': random.choice(loan_purposes),
        'interest_rate': interest_rate,
        'monthly_payment': round((loan_amount * (interest_rate/100/12)) / (1 - (1 + interest_rate/100/12)**(-loan_term)), 2),
        'applicant_income': customer['annual_income'],
        'applicant_credit_score': customer['credit_score'],
        'employment_status': customer['employment_status'],
        'employment_length_years': np.random.randint(0, 30),
        'debt_to_income_ratio': round(np.random.uniform(0.1, 0.6), 2),
        'has_co_applicant': random.choice([True, False]),
        'property_value': round(loan_amount * np.random.uniform(1.2, 3.0), 2) if 'Home' in random.choice(loan_purposes) else None,
        'down_payment': round(loan_amount * np.random.uniform(0.1, 0.3), 2) if 'Home' in random.choice(loan_purposes) else 0,
        'is_approved': is_approved,
        'approval_score': round(approval_score, 3),
        'decision_date': fake.date_between(start_date='-2y', end_date='today'),
        'loan_status': random.choice(['Active', 'Closed', 'Default']) if is_approved else 'Rejected'
    }
    loan_applications_data.append(loan)

# Create DataFrame
loan_applications_df = pd.DataFrame(loan_applications_data)

print(f"✅ Generated {len(loan_applications_df)} loan applications")
print(f"   - Approved: {loan_applications_df['is_approved'].sum()}")
print(f"   - Rejected: {(~loan_applications_df['is_approved']).sum()}")
print(f"\nSample data:")
print(loan_applications_df.head(3))

# COMMAND ----------

# DBTITLE 1,Save Loan Applications to Unity Catalog
# Convert to Spark DataFrame and save
print(f"\nSaving loan applications to {catalog}.{schema}.loan_applications...\n")

loan_applications_spark_df = spark.createDataFrame(loan_applications_df)

# Write to Unity Catalog
loan_applications_spark_df.write \
    .mode("overwrite") \
    .option("mergeSchema", "true") \
    .saveAsTable(f"{catalog}.{schema}.loan_applications")

print(f"✅ Saved {loan_applications_spark_df.count()} loan applications to Unity Catalog")

# Verify approval distribution
approval_stats = spark.sql(f"""
    SELECT 
        is_approved,
        COUNT(*) as count,
        ROUND(AVG(loan_amount), 2) as avg_loan_amount,
        ROUND(AVG(applicant_credit_score), 0) as avg_credit_score
    FROM {catalog}.{schema}.loan_applications
    GROUP BY is_approved
""").toPandas()

print(f"\n✅ Approval statistics:")
print(approval_stats)

# COMMAND ----------

# DBTITLE 1,Summary and Verification
# MAGIC %md
# MAGIC ## ✅ Data Generation Complete!
# MAGIC
# MAGIC ### Summary:
# MAGIC
# MAGIC **Tables Created in Unity Catalog:**
# MAGIC
# MAGIC 1. `databricks_apps.finance_ai_platform.customers` - Customer profiles
# MAGIC 2. `databricks_apps.finance_ai_platform.transactions` - Financial transactions with fraud labels
# MAGIC 3. `databricks_apps.finance_ai_platform.loan_applications` - Loan applications with approvals
# MAGIC
# MAGIC ### Next Steps:
# MAGIC
# MAGIC 👉 **Proceed to notebook 02_setup_genie_space**
# MAGIC
# MAGIC In the next notebook, we'll:
# MAGIC * Create a Genie Space for natural language analytics
# MAGIC * Connect it to our financial tables
# MAGIC * Test natural language queries
# MAGIC * Enable the Genie agent for our app
# MAGIC
# MAGIC ---

# COMMAND ----------

# DBTITLE 1,Verify All Tables
# MAGIC %sql
# MAGIC -- Verify all tables exist and have data
# MAGIC SELECT 'customers' as table_name, COUNT(*) as row_count FROM databricks_apps.finance_ai_platform.customers
# MAGIC UNION ALL
# MAGIC SELECT 'transactions', COUNT(*) FROM databricks_apps.finance_ai_platform.transactions
# MAGIC UNION ALL
# MAGIC SELECT 'loan_applications', COUNT(*) FROM databricks_apps.finance_ai_platform.loan_applications;

# COMMAND ----------

