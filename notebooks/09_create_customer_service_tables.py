# Databricks notebook source
# DBTITLE 1,Customer Service Tables Setup
# MAGIC %md
# MAGIC # 🎧 FinanceAI Platform - Customer Service Tables
# MAGIC
# MAGIC ## Purpose
# MAGIC This notebook creates Unity Catalog tables for the **Customer Service Agent** (Tab 4).
# MAGIC
# MAGIC ### Tables Created:
# MAGIC 1. **support_tickets** - Customer support tickets and issue tracking
# MAGIC 2. **customer_interactions** - Customer service interaction history
# MAGIC 3. **knowledge_base** - FAQ and solution articles
# MAGIC 4. **customer_feedback** - Satisfaction ratings and feedback
# MAGIC
# MAGIC ### Use Cases:
# MAGIC * Track and resolve customer issues
# MAGIC * Analyze customer sentiment
# MAGIC * Generate AI-powered responses
# MAGIC * Monitor customer satisfaction
# MAGIC * Identify common problems
# MAGIC * Measure resolution time and SLA compliance

# COMMAND ----------

# DBTITLE 1,Setup Configuration
# Project configuration
CATALOG = "databricks_apps"
SCHEMA = "finance_ai_platform"

print(f"📋 Configuration:")
print(f"  Catalog: {CATALOG}")
print(f"  Schema: {SCHEMA}")
print(f"\n✅ Will create customer service tables in {CATALOG}.{SCHEMA}")

# COMMAND ----------

# DBTITLE 1,Create Support Tickets Table
# MAGIC %sql
# MAGIC -- Create support tickets table
# MAGIC CREATE OR REPLACE TABLE databricks_apps.finance_ai_platform.support_tickets (
# MAGIC   ticket_id STRING NOT NULL,
# MAGIC   customer_id STRING NOT NULL,
# MAGIC   subject STRING,
# MAGIC   description STRING,
# MAGIC   category STRING,  -- Account, Transaction, Loan, Technical, Billing, Other
# MAGIC   priority STRING,  -- Low, Medium, High, Critical
# MAGIC   status STRING,  -- Open, In Progress, Resolved, Closed
# MAGIC   assigned_to STRING,
# MAGIC   created_at TIMESTAMP,
# MAGIC   updated_at TIMESTAMP,
# MAGIC   resolved_at TIMESTAMP,
# MAGIC   resolution_time_hours DOUBLE,
# MAGIC   sentiment_score DOUBLE,  -- -1 to 1 (negative to positive)
# MAGIC   tags ARRAY<STRING>,
# MAGIC   resolution_notes STRING,
# MAGIC   satisfaction_rating INT  -- 1-5 stars
# MAGIC )
# MAGIC USING DELTA
# MAGIC COMMENT 'Customer support tickets for tracking and resolution';
# MAGIC
# MAGIC SELECT '✅ Support tickets table created' as status;

# COMMAND ----------

# DBTITLE 1,Create Customer Interactions Table
# MAGIC %sql
# MAGIC -- Create customer interactions table
# MAGIC CREATE OR REPLACE TABLE databricks_apps.finance_ai_platform.customer_interactions (
# MAGIC   interaction_id STRING NOT NULL,
# MAGIC   ticket_id STRING,
# MAGIC   customer_id STRING NOT NULL,
# MAGIC   interaction_type STRING,  -- Chat, Email, Phone, Self-Service
# MAGIC   channel STRING,  -- Web, Mobile, Phone, Email
# MAGIC   agent_id STRING,
# MAGIC   interaction_timestamp TIMESTAMP,
# MAGIC   duration_seconds INT,
# MAGIC   customer_message STRING,
# MAGIC   agent_response STRING,
# MAGIC   ai_suggested_response STRING,
# MAGIC   ai_confidence_score DOUBLE,
# MAGIC   sentiment_score DOUBLE,
# MAGIC   resolution_provided BOOLEAN,
# MAGIC   escalated BOOLEAN,
# MAGIC   metadata STRING  -- JSON for additional context
# MAGIC )
# MAGIC USING DELTA
# MAGIC COMMENT 'History of all customer service interactions';
# MAGIC
# MAGIC SELECT '✅ Customer interactions table created' as status;

# COMMAND ----------

# DBTITLE 1,Create Knowledge Base Table
# MAGIC %sql
# MAGIC -- Create knowledge base table
# MAGIC CREATE OR REPLACE TABLE databricks_apps.finance_ai_platform.knowledge_base (
# MAGIC   article_id STRING NOT NULL,
# MAGIC   title STRING,
# MAGIC   content STRING,
# MAGIC   category STRING,
# MAGIC   tags ARRAY<STRING>,
# MAGIC   related_issues ARRAY<STRING>,
# MAGIC   created_at TIMESTAMP,
# MAGIC   updated_at TIMESTAMP,
# MAGIC   views_count INT,
# MAGIC   helpful_count INT,
# MAGIC   not_helpful_count INT,
# MAGIC   effectiveness_score DOUBLE,
# MAGIC   is_active BOOLEAN,
# MAGIC   author STRING
# MAGIC )
# MAGIC USING DELTA
# MAGIC COMMENT 'Knowledge base articles and FAQ for customer service';
# MAGIC
# MAGIC SELECT '✅ Knowledge base table created' as status;

# COMMAND ----------

# DBTITLE 1,Create Customer Feedback Table
# MAGIC %sql
# MAGIC -- Create customer feedback table
# MAGIC CREATE OR REPLACE TABLE databricks_apps.finance_ai_platform.customer_feedback (
# MAGIC   feedback_id STRING NOT NULL,
# MAGIC   customer_id STRING NOT NULL,
# MAGIC   ticket_id STRING,
# MAGIC   interaction_id STRING,
# MAGIC   rating INT,  -- 1-5 stars
# MAGIC   feedback_type STRING,  -- Service Quality, Agent Performance, Resolution Time, Overall Experience
# MAGIC   feedback_text STRING,
# MAGIC   sentiment_score DOUBLE,
# MAGIC   nps_score INT,  -- Net Promoter Score 0-10
# MAGIC   submitted_at TIMESTAMP,
# MAGIC   response_from_agent STRING,
# MAGIC   follow_up_required BOOLEAN
# MAGIC )
# MAGIC USING DELTA
# MAGIC COMMENT 'Customer satisfaction ratings and feedback';
# MAGIC
# MAGIC SELECT '✅ Customer feedback table created' as status;

# COMMAND ----------

# DBTITLE 1,Insert Sample Support Tickets
from datetime import datetime, timedelta
import random

print("📝 Generating sample support tickets...\n")

# Sample ticket categories and their typical issues
ticket_templates = [
    {"category": "Account", "subjects": ["Cannot login to account", "Password reset issue", "Account locked", "Update contact information"]},
    {"category": "Transaction", "subjects": ["Transaction declined", "Duplicate charge", "Missing transaction", "Refund request"]},
    {"category": "Loan", "subjects": ["Loan application status", "Payment schedule change", "Interest rate inquiry", "Early payoff question"]},
    {"category": "Technical", "subjects": ["Mobile app not working", "Website error", "Cannot download statement", "Slow performance"]},
    {"category": "Billing", "subjects": ["Incorrect fee charged", "Statement not received", "Dispute charge", "Fee waiver request"]}
]

statuses = ["Open", "In Progress", "Resolved", "Closed"]
priorities = ["Low", "Medium", "High", "Critical"]

# Generate 100 sample tickets
tickets_data = []
for i in range(1, 101):
    ticket_template = random.choice(ticket_templates)
    category = ticket_template["category"]
    subject = random.choice(ticket_template["subjects"])
    
    status = random.choice(statuses)
    priority = random.choice(priorities)
    
    created_at = datetime.now() - timedelta(days=random.randint(0, 90))
    
    # Calculate resolution time if resolved
    resolution_time = None
    resolved_at = None
    if status in ["Resolved", "Closed"]:
        resolution_time = random.uniform(0.5, 48.0)  # 0.5 to 48 hours
        resolved_at = created_at + timedelta(hours=resolution_time)
    
    # Sentiment score (-1 to 1)
    sentiment = random.uniform(-0.8, 0.8)
    if priority == "Critical":
        sentiment = random.uniform(-0.9, -0.2)  # Critical issues tend to be negative
    
    # Satisfaction rating (only for resolved tickets)
    satisfaction = None
    if status in ["Resolved", "Closed"]:
        satisfaction = random.randint(3, 5) if sentiment > 0 else random.randint(1, 3)
    
    tickets_data.append((
        f"TICKET_{i:06d}",
        f"CUST_{random.randint(1, 1000):06d}",
        subject,
        f"Customer reported: {subject}. Needs assistance with {category.lower()} issue.",
        category,
        priority,
        status,
        f"AGENT_{random.randint(1, 20):03d}" if status != "Open" else None,
        created_at,
        created_at + timedelta(hours=random.uniform(0, 72)),
        resolved_at,
        resolution_time,
        round(sentiment, 3),
        [category, priority.lower(), random.choice(["urgent", "follow-up", "escalated", "standard"])],
        f"Issue resolved: {subject}" if status in ["Resolved", "Closed"] else None,
        satisfaction
    ))

# Create DataFrame with explicit schema to handle None values
from pyspark.sql.types import StructType, StructField, StringType, TimestampType, DoubleType, ArrayType, IntegerType

schema = StructType([
    StructField("ticket_id", StringType(), False),
    StructField("customer_id", StringType(), False),
    StructField("subject", StringType(), True),
    StructField("description", StringType(), True),
    StructField("category", StringType(), True),
    StructField("priority", StringType(), True),
    StructField("status", StringType(), True),
    StructField("assigned_to", StringType(), True),
    StructField("created_at", TimestampType(), True),
    StructField("updated_at", TimestampType(), True),
    StructField("resolved_at", TimestampType(), True),
    StructField("resolution_time_hours", DoubleType(), True),
    StructField("sentiment_score", DoubleType(), True),
    StructField("tags", ArrayType(StringType()), True),
    StructField("resolution_notes", StringType(), True),
    StructField("satisfaction_rating", IntegerType(), True)
])

tickets_df = spark.createDataFrame(tickets_data, schema)

tickets_df.write.mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.support_tickets")

print(f"✅ Inserted {len(tickets_data)} sample support tickets")
print(f"\n📊 Ticket Summary:")
print(f"  - Open: {sum(1 for t in tickets_data if t[6] == 'Open')}")
print(f"  - In Progress: {sum(1 for t in tickets_data if t[6] == 'In Progress')}")
print(f"  - Resolved: {sum(1 for t in tickets_data if t[6] == 'Resolved')}")
print(f"  - Closed: {sum(1 for t in tickets_data if t[6] == 'Closed')}")

# COMMAND ----------

# DBTITLE 1,Insert Sample Knowledge Base Articles
print("📚 Generating sample knowledge base articles...\n")

# Sample knowledge base articles
kb_articles = [
    {
        "article_id": "KB_001",
        "title": "How to Reset Your Password",
        "content": "To reset your password: 1) Click 'Forgot Password' on login page, 2) Enter your email, 3) Check your inbox for reset link, 4) Create a new strong password with at least 8 characters including uppercase, lowercase, numbers, and symbols.",
        "category": "Account",
        "tags": ["password", "login", "security", "account-access"],
        "related_issues": ["Cannot login", "Account locked", "Forgot password"]
    },
    {
        "article_id": "KB_002",
        "title": "Understanding Transaction Declines",
        "content": "Transactions may be declined for several reasons: insufficient funds, incorrect card details, security holds, or merchant restrictions. Check your available balance, verify card information, and contact us if the issue persists.",
        "category": "Transaction",
        "tags": ["declined", "transaction", "payment", "troubleshooting"],
        "related_issues": ["Transaction declined", "Payment failed", "Card not working"]
    },
    {
        "article_id": "KB_003",
        "title": "Loan Application Process",
        "content": "Our loan application process: 1) Complete online application (10 minutes), 2) Submit required documents, 3) Credit check and review (24-48 hours), 4) Receive decision, 5) Review and sign loan agreement if approved. You can check status anytime in your dashboard.",
        "category": "Loan",
        "tags": ["loan", "application", "credit", "approval"],
        "related_issues": ["Loan status", "Application pending", "Loan approval"]
    },
    {
        "article_id": "KB_004",
        "title": "Mobile App Troubleshooting",
        "content": "If you're experiencing issues with the mobile app: 1) Ensure you have the latest version from the app store, 2) Clear app cache in settings, 3) Check your internet connection, 4) Try uninstalling and reinstalling the app, 5) Contact support if issues persist.",
        "category": "Technical",
        "tags": ["mobile", "app", "troubleshooting", "technical"],
        "related_issues": ["App not working", "Cannot open app", "App crash"]
    },
    {
        "article_id": "KB_005",
        "title": "Disputing a Charge",
        "content": "To dispute a charge: 1) Log into your account, 2) Find the transaction in your history, 3) Click 'Dispute this charge', 4) Select reason (fraud, incorrect amount, duplicate, etc.), 5) Provide details and evidence, 6) Submit dispute. We'll investigate within 10 business days.",
        "category": "Billing",
        "tags": ["dispute", "charge", "billing", "refund"],
        "related_issues": ["Incorrect charge", "Fraud", "Refund request"]
    },
    {
        "article_id": "KB_006",
        "title": "Setting Up Direct Deposit",
        "content": "Set up direct deposit: 1) Get your account and routing numbers from Settings > Account Details, 2) Provide these to your employer's payroll department, 3) Complete their direct deposit form, 4) Most direct deposits process within 1-2 pay cycles.",
        "category": "Account",
        "tags": ["direct-deposit", "payroll", "account", "setup"],
        "related_issues": ["Direct deposit setup", "Routing number", "Payroll"]
    },
    {
        "article_id": "KB_007",
        "title": "Understanding Your Credit Score",
        "content": "Your credit score (300-850) reflects your creditworthiness. Factors include: payment history (35%), credit utilization (30%), credit history length (15%), new credit (10%), credit mix (10%). Check your free credit score monthly in the app and get personalized tips to improve it.",
        "category": "Loan",
        "tags": ["credit-score", "credit", "financial-health", "education"],
        "related_issues": ["Credit score question", "How to improve credit", "Credit report"]
    },
    {
        "article_id": "KB_008",
        "title": "Security Best Practices",
        "content": "Protect your account: 1) Use strong, unique passwords, 2) Enable two-factor authentication, 3) Never share your password or PIN, 4) Be cautious of phishing emails, 5) Review transactions regularly, 6) Use secure networks, 7) Log out after each session.",
        "category": "Account",
        "tags": ["security", "safety", "fraud-prevention", "best-practices"],
        "related_issues": ["Account security", "Fraud prevention", "Suspicious activity"]
    }
]

# Add metadata
for i, article in enumerate(kb_articles):
    article["created_at"] = datetime.now() - timedelta(days=random.randint(30, 180))
    article["updated_at"] = article["created_at"] + timedelta(days=random.randint(0, 30))
    article["views_count"] = random.randint(50, 500)
    article["helpful_count"] = random.randint(30, 400)
    article["not_helpful_count"] = random.randint(5, 50)
    article["effectiveness_score"] = round(article["helpful_count"] / (article["helpful_count"] + article["not_helpful_count"]), 3)
    article["is_active"] = True
    article["author"] = f"AGENT_{random.randint(1, 10):03d}"

kb_data = [(a["article_id"], a["title"], a["content"], a["category"], a["tags"],
            a["related_issues"], a["created_at"], a["updated_at"], a["views_count"],
            a["helpful_count"], a["not_helpful_count"], a["effectiveness_score"],
            a["is_active"], a["author"]) for a in kb_articles]

# Create DataFrame with explicit schema
from pyspark.sql.types import BooleanType

kb_schema = StructType([
    StructField("article_id", StringType(), False),
    StructField("title", StringType(), True),
    StructField("content", StringType(), True),
    StructField("category", StringType(), True),
    StructField("tags", ArrayType(StringType()), True),
    StructField("related_issues", ArrayType(StringType()), True),
    StructField("created_at", TimestampType(), True),
    StructField("updated_at", TimestampType(), True),
    StructField("views_count", IntegerType(), True),
    StructField("helpful_count", IntegerType(), True),
    StructField("not_helpful_count", IntegerType(), True),
    StructField("effectiveness_score", DoubleType(), True),
    StructField("is_active", BooleanType(), True),
    StructField("author", StringType(), True)
])

kb_df = spark.createDataFrame(kb_data, kb_schema)

kb_df.write.mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.knowledge_base")

print(f"✅ Inserted {len(kb_articles)} knowledge base articles")
print(f"\n📚 Article Categories:")
for cat in set(a["category"] for a in kb_articles):
    count = sum(1 for a in kb_articles if a["category"] == cat)
    print(f"  - {cat}: {count} articles")

# COMMAND ----------

# DBTITLE 1,Verify Tables Created
print("\n" + "="*60)
print("📋 CUSTOMER SERVICE TABLES SUMMARY")
print("="*60 + "\n")

tables = [
    "support_tickets",
    "customer_interactions",
    "knowledge_base",
    "customer_feedback"
]

for table in tables:
    try:
        df = spark.table(f"{CATALOG}.{SCHEMA}.{table}")
        count = df.count()
        print(f"✅ {table:25s} - {count:,} rows")
    except Exception as e:
        print(f"❌ {table:25s} - Error: {e}")

print("\n" + "="*60)
print("✅ Customer Service tables ready for Tab 4!")
print("="*60)
print("\n📝 Next: Create notebook 05_customer_service_agent")

# COMMAND ----------

