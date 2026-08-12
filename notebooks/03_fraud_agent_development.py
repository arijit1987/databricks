# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,🚨 Fraud Detection Agent Development
# MAGIC %md
# MAGIC # 🚨 FinanceAI Platform - Fraud Detection Agent
# MAGIC
# MAGIC ## Overview
# MAGIC
# MAGIC In this notebook, we'll build an **AI-powered fraud detection agent** that can:
# MAGIC * Analyze transaction patterns in real-time
# MAGIC * Predict fraud probability for new transactions
# MAGIC * Provide explanations for fraud predictions
# MAGIC * Integrate with the Agent Bricks framework
# MAGIC
# MAGIC ### Dataset:
# MAGIC
# MAGIC * **10,000 transactions** with fraud labels (8% fraud rate)
# MAGIC * **Features**: Amount, merchant category, time patterns, customer risk profile
# MAGIC * **Labels**: Binary classification (fraud vs. legitimate)
# MAGIC
# MAGIC ### Approach:
# MAGIC
# MAGIC 1. **Exploratory Data Analysis** - Understand fraud patterns
# MAGIC 2. **Feature Engineering** - Create fraud detection features
# MAGIC 3. **Model Training** - Random Forest classifier
# MAGIC 4. **Model Evaluation** - Metrics, confusion matrix, ROC curve
# MAGIC 5. **Agent Creation** - Wrap model in an agent interface
# MAGIC 6. **MLflow Integration** - Track experiments and register model
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC Let's build a production-ready fraud detection system!

# COMMAND ----------

# DBTITLE 1,Run Setup from Notebook 00
# MAGIC %run ./00_setup_and_environment

# COMMAND ----------

# DBTITLE 1,Import Additional Libraries
# Additional imports for fraud detection
import mlflow
import mlflow.sklearn
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ML specific
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    roc_auc_score, 
    roc_curve,
    precision_recall_curve,
    average_precision_score
)
from sklearn.preprocessing import StandardScaler

print("✅ All fraud detection libraries imported!")

# COMMAND ----------

# DBTITLE 1,Section 1: Load and Explore Data
# MAGIC %md
# MAGIC ## 📈 Section 1: Load and Explore Transaction Data
# MAGIC
# MAGIC Let's load the transaction data and understand fraud patterns.

# COMMAND ----------

# DBTITLE 1,Load Transaction Data
# Load transactions from Unity Catalog
catalog = config['catalog']
db_schema = config['schema']

print(f"📊 Loading transactions from {catalog}.{db_schema}.transactions...\n")

transactions_df = spark.table(f"{catalog}.{db_schema}.transactions").toPandas()

print(f"✅ Loaded {len(transactions_df):,} transactions")
print(f"\n📅 Date range: {transactions_df['transaction_date'].min()} to {transactions_df['transaction_date'].max()}")
print(f"\n🚨 Fraud rate: {transactions_df['is_fraud'].mean():.2%}")
print(f"   - Legitimate: {(~transactions_df['is_fraud']).sum():,}")
print(f"   - Fraudulent: {transactions_df['is_fraud'].sum():,}")

# Display sample
display(transactions_df.head())

# COMMAND ----------

# DBTITLE 1,Fraud Pattern Analysis
# Analyze fraud patterns
print("🔍 Fraud Pattern Analysis:\n")

# Fraud by merchant category
print("1. Fraud Rate by Merchant Category:")
fraud_by_category = transactions_df.groupby('merchant_category')['is_fraud'].agg(['sum', 'count', 'mean'])
fraud_by_category.columns = ['fraud_count', 'total_transactions', 'fraud_rate']
fraud_by_category = fraud_by_category.sort_values('fraud_rate', ascending=False)
print(fraud_by_category.to_string())

# Transaction amount patterns
print("\n2. Average Transaction Amount:")
print(f"   - Legitimate: ${transactions_df[~transactions_df['is_fraud']]['amount'].mean():.2f}")
print(f"   - Fraudulent: ${transactions_df[transactions_df['is_fraud']]['amount'].mean():.2f}")

# Time patterns
print("\n3. Fraud by Hour of Day:")
transactions_df['hour'] = pd.to_datetime(transactions_df['transaction_date']).dt.hour
fraud_by_hour = transactions_df.groupby('hour')['is_fraud'].mean()
print(f"   - Peak fraud hours: {fraud_by_hour.nlargest(3).index.tolist()}")
print(f"   - Lowest fraud hours: {fraud_by_hour.nsmallest(3).index.tolist()}")

# COMMAND ----------

# DBTITLE 1,Visualize Fraud Patterns
# Visualize fraud patterns
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Create visualizations
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=(
        'Fraud Rate by Merchant Category',
        'Transaction Amount Distribution',
        'Fraud Rate by Hour',
        'Fraud vs Legitimate Transactions'
    ),
    specs=[[{'type': 'bar'}, {'type': 'box'}],
           [{'type': 'bar'}, {'type': 'pie'}]]
)

# 1. Fraud rate by category
fraud_by_cat = transactions_df.groupby('merchant_category')['is_fraud'].mean().sort_values(ascending=False)
fig.add_trace(
    go.Bar(x=fraud_by_cat.index, y=fraud_by_cat.values, name='Fraud Rate'),
    row=1, col=1
)

# 2. Amount distribution
fig.add_trace(
    go.Box(y=transactions_df[~transactions_df['is_fraud']]['amount'], name='Legitimate'),
    row=1, col=2
)
fig.add_trace(
    go.Box(y=transactions_df[transactions_df['is_fraud']]['amount'], name='Fraud'),
    row=1, col=2
)

# 3. Fraud by hour
fraud_by_hour = transactions_df.groupby('hour')['is_fraud'].mean()
fig.add_trace(
    go.Bar(x=fraud_by_hour.index, y=fraud_by_hour.values, name='Fraud Rate'),
    row=2, col=1
)

# 4. Overall fraud distribution
fraud_counts = transactions_df['is_fraud'].value_counts()
fig.add_trace(
    go.Pie(labels=['Legitimate', 'Fraud'], values=[fraud_counts[False], fraud_counts[True]]),
    row=2, col=2
)

fig.update_layout(height=800, showlegend=False, title_text="Fraud Pattern Analysis")
fig.show()

# COMMAND ----------

# DBTITLE 1,Section 2: Feature Engineering
# MAGIC %md
# MAGIC ## ⚙️ Section 2: Feature Engineering for Fraud Detection
# MAGIC
# MAGIC Create powerful features for fraud detection including time patterns, amount anomalies, and customer behavior.

# COMMAND ----------

# DBTITLE 1,Engineer Fraud Detection Features
print("⚙️ Engineering fraud detection features...\n")

# Create a copy for feature engineering
df = transactions_df.copy()

# 1. Time-based features
df['transaction_datetime'] = pd.to_datetime(df['transaction_date'])
df['hour'] = df['transaction_datetime'].dt.hour
df['day_of_week'] = df['transaction_datetime'].dt.dayofweek
df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
df['is_night'] = df['hour'].isin(range(22, 24)) | df['hour'].isin(range(0, 6))
df['is_night'] = df['is_night'].astype(int)

# 2. Amount-based features
df['amount_log'] = np.log1p(df['amount'])
df['amount_rounded'] = (df['amount'] % 1 < 0.01).astype(int)  # Suspiciously round amounts

# 3. Merchant category encoding (one-hot)
merchant_dummies = pd.get_dummies(df['merchant_category'], prefix='merchant')
df = pd.concat([df, merchant_dummies], axis=1)

# 4. Customer-level aggregations (per customer behavior)
print("Creating customer-level features...")
customer_stats = df.groupby('customer_id').agg({
    'amount': ['mean', 'std', 'count'],
    'is_fraud': 'sum'
}).reset_index()
customer_stats.columns = ['customer_id', 'customer_avg_amount', 'customer_std_amount', 
                          'customer_transaction_count', 'customer_fraud_count']

df = df.merge(customer_stats, on='customer_id', how='left')

# 5. Deviation from customer's normal behavior
df['amount_deviation'] = np.abs(df['amount'] - df['customer_avg_amount']) / (df['customer_std_amount'] + 1)

# 6. Fraud history indicator
df['has_fraud_history'] = (df['customer_fraud_count'] > 0).astype(int)

print(f"✅ Feature engineering complete!")
print(f"\n📈 Total features created: {len(df.columns)}")
print(f"\nNew features added:")
new_features = ['hour', 'day_of_week', 'is_weekend', 'is_night', 'amount_log', 
                'amount_rounded', 'amount_deviation', 'has_fraud_history']
for feat in new_features:
    print(f"  - {feat}")

# COMMAND ----------

# DBTITLE 1,Prepare Training Data
print("📋 Preparing training data...\n")

# Select features for modeling (exclude original categorical columns)
feature_cols = [
    'amount', 'amount_log', 'amount_rounded', 'amount_deviation',
    'hour', 'day_of_week', 'is_weekend', 'is_night',
    'customer_avg_amount', 'customer_std_amount', 'customer_transaction_count',
    'has_fraud_history'
] + [col for col in df.columns if col.startswith('merchant_') and col not in ['merchant_name', 'merchant_category']]

print(f"Selected {len(feature_cols)} features for modeling:\n")
for i, feat in enumerate(feature_cols[:15], 1):  # Show first 15
    print(f"  {i}. {feat}")
if len(feature_cols) > 15:
    print(f"  ... and {len(feature_cols) - 15} more")

# Prepare X and y
X = df[feature_cols].fillna(0)  # Handle any missing values
y = df['is_fraud'].astype(int)

# Train/test split (stratified to maintain fraud ratio)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n✅ Data split complete:")
print(f"  - Training set: {len(X_train):,} transactions ({y_train.sum():,} fraud)")
print(f"  - Test set: {len(X_test):,} transactions ({y_test.sum():,} fraud)")
print(f"  - Train fraud rate: {y_train.mean():.2%}")
print(f"  - Test fraud rate: {y_test.mean():.2%}")

# COMMAND ----------

# DBTITLE 1,Section 3: Train Fraud Detection Model
# MAGIC %md
# MAGIC ## 🤖 Section 3: Train Fraud Detection Model
# MAGIC
# MAGIC We'll train a **Random Forest classifier** - excellent for fraud detection due to:
# MAGIC * Handles imbalanced data well
# MAGIC * Captures non-linear patterns
# MAGIC * Provides feature importance
# MAGIC * Robust to outliers

# COMMAND ----------

# DBTITLE 1,Train Random Forest Model
print("🚀 Training Random Forest fraud detection model...\n")

# Start MLflow run
mlflow.set_experiment("/Users/" + dbutils.notebook.entry_point.getDbutils().notebook().getContext().userName().get() + "/fraud-detection")

with mlflow.start_run(run_name="fraud_detection_rf") as run:
    
    # Model parameters
    params = {
        'n_estimators': 100,
        'max_depth': 10,
        'min_samples_split': 20,
        'min_samples_leaf': 10,
        'class_weight': 'balanced',  # Handle imbalanced data
        'random_state': 42,
        'n_jobs': -1
    }
    
    # Log parameters
    mlflow.log_params(params)
    
    # Train model
    model = RandomForestClassifier(**params)
    model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Calculate metrics
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    avg_precision = average_precision_score(y_test, y_pred_proba)
    
    # Log metrics
    mlflow.log_metric("roc_auc", roc_auc)
    mlflow.log_metric("avg_precision", avg_precision)
    
    # Log model
    mlflow.sklearn.log_model(model, "model")
    
    print(f"✅ Model training complete!")
    print(f"\n📊 Key Metrics:")
    print(f"  - ROC AUC Score: {roc_auc:.4f}")
    print(f"  - Average Precision: {avg_precision:.4f}")
    print(f"\n📁 MLflow Run ID: {run.info.run_id}")

# COMMAND ----------

# DBTITLE 1,Evaluate Model Performance
print("📊 Model Evaluation Report\n" + "="*50 + "\n")

# Classification report
print("Classification Report:\n")
print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))

# Confusion matrix
print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(f"\n                Predicted")
print(f"              Legit  Fraud")
print(f"Actual Legit   {cm[0,0]:4d}  {cm[0,1]:4d}")
print(f"       Fraud   {cm[1,0]:4d}  {cm[1,1]:4d}")

# Key metrics
tn, fp, fn, tp = cm.ravel()
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

print(f"\n🎯 Key Performance Indicators:")
print(f"  - True Positives (Caught Fraud): {tp}")
print(f"  - False Positives (False Alarms): {fp}")
print(f"  - False Negatives (Missed Fraud): {fn}")
print(f"  - True Negatives (Correct Legit): {tn}")
print(f"\n  - Precision: {precision:.4f} ({precision:.1%} of fraud predictions are correct)")
print(f"  - Recall: {recall:.4f} ({recall:.1%} of actual fraud is caught)")
print(f"  - F1-Score: {f1:.4f}")

# COMMAND ----------

# DBTITLE 1,Visualize Model Performance
# Create performance visualizations
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=(
        'ROC Curve',
        'Precision-Recall Curve',
        'Feature Importance (Top 15)',
        'Prediction Score Distribution'
    )
)

# 1. ROC Curve
fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
fig.add_trace(
    go.Scatter(x=fpr, y=tpr, name=f'ROC (AUC={roc_auc:.3f})', mode='lines'),
    row=1, col=1
)
fig.add_trace(
    go.Scatter(x=[0, 1], y=[0, 1], name='Random', mode='lines', line=dict(dash='dash')),
    row=1, col=1
)

# 2. Precision-Recall Curve
precision_curve, recall_curve, _ = precision_recall_curve(y_test, y_pred_proba)
fig.add_trace(
    go.Scatter(x=recall_curve, y=precision_curve, name=f'PR (AP={avg_precision:.3f})', mode='lines'),
    row=1, col=2
)

# 3. Feature Importance
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False).head(15)

fig.add_trace(
    go.Bar(x=feature_importance['importance'], y=feature_importance['feature'], orientation='h'),
    row=2, col=1
)

# 4. Score distribution
fig.add_trace(
    go.Histogram(x=y_pred_proba[y_test==0], name='Legitimate', opacity=0.7, nbinsx=50),
    row=2, col=2
)
fig.add_trace(
    go.Histogram(x=y_pred_proba[y_test==1], name='Fraud', opacity=0.7, nbinsx=50),
    row=2, col=2
)

# Update layout
fig.update_xaxes(title_text="False Positive Rate", row=1, col=1)
fig.update_yaxes(title_text="True Positive Rate", row=1, col=1)
fig.update_xaxes(title_text="Recall", row=1, col=2)
fig.update_yaxes(title_text="Precision", row=1, col=2)
fig.update_xaxes(title_text="Importance", row=2, col=1)
fig.update_xaxes(title_text="Fraud Probability", row=2, col=2)
fig.update_yaxes(title_text="Count", row=2, col=2)

fig.update_layout(height=900, showlegend=True, title_text="Fraud Detection Model Performance")
fig.show()

print("\n📈 Visualization complete!")

# COMMAND ----------

# DBTITLE 1,Section 4: Create Fraud Detection Agent
# MAGIC %md
# MAGIC ## 🤖 Section 4: Create Fraud Detection Agent
# MAGIC
# MAGIC Wrap our model in an **agent class** that provides:
# MAGIC * Easy prediction interface
# MAGIC * Fraud risk scoring
# MAGIC * Explanation of predictions
# MAGIC * Integration with Agent Bricks framework

# COMMAND ----------

# DBTITLE 1,Define FraudDetectionAgent Class
class FraudDetectionAgent:
    """
    Fraud Detection Agent - AI-powered fraud risk assessment
    
    Capabilities:
    - Predict fraud probability for transactions
    - Explain predictions with feature importance
    - Provide risk scores and recommendations
    - Batch and real-time prediction support
    """
    
    def __init__(self, model, feature_cols, threshold=0.5):
        """
        Initialize the fraud detection agent.
        
        Args:
            model: Trained sklearn model
            feature_cols: List of feature column names
            threshold: Fraud probability threshold (default 0.5)
        """
        self.model = model
        self.feature_cols = feature_cols
        self.threshold = threshold
        self.feature_importances = dict(zip(feature_cols, model.feature_importances_))
    
    def predict_fraud(self, transaction_data):
        """
        Predict if a transaction is fraudulent.
        
        Args:
            transaction_data: Dict or DataFrame with transaction features
            
        Returns:
            Dict with prediction, probability, and risk level
        """
        # Convert to DataFrame if dict
        if isinstance(transaction_data, dict):
            df = pd.DataFrame([transaction_data])
        else:
            df = transaction_data.copy()
        
        # Ensure all features are present
        for col in self.feature_cols:
            if col not in df.columns:
                df[col] = 0
        
        # Select features in correct order
        X = df[self.feature_cols]
        
        # Predict
        fraud_proba = self.model.predict_proba(X)[:, 1][0]
        is_fraud = fraud_proba >= self.threshold
        
        # Determine risk level
        if fraud_proba >= 0.8:
            risk_level = "CRITICAL"
        elif fraud_proba >= 0.5:
            risk_level = "HIGH"
        elif fraud_proba >= 0.3:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            'is_fraud': bool(is_fraud),
            'fraud_probability': float(fraud_proba),
            'risk_level': risk_level,
            'confidence': float(max(fraud_proba, 1 - fraud_proba))
        }
    
    def explain_prediction(self, transaction_data, top_n=5):
        """
        Explain why a transaction was flagged as fraud.
        
        Args:
            transaction_data: Dict or DataFrame with transaction features
            top_n: Number of top contributing features to show
            
        Returns:
            Dict with prediction and explanations
        """
        # Get prediction
        result = self.predict_fraud(transaction_data)
        
        # Convert to DataFrame if dict
        if isinstance(transaction_data, dict):
            df = pd.DataFrame([transaction_data])
        else:
            df = transaction_data.copy()
        
        # Get feature contributions (approximate using feature importance * feature value)
        contributions = {}
        for col in self.feature_cols:
            if col in df.columns:
                value = df[col].iloc[0] if len(df) > 0 else 0
                importance = self.feature_importances.get(col, 0)
                contributions[col] = importance * abs(value)
        
        # Sort by contribution
        top_features = sorted(contributions.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        result['top_risk_factors'] = [
            {'feature': feat, 'contribution': float(contrib)} 
            for feat, contrib in top_features
        ]
        
        return result
    
    def get_recommendation(self, transaction_data):
        """
        Get actionable recommendation based on fraud prediction.
        
        Args:
            transaction_data: Dict or DataFrame with transaction features
            
        Returns:
            Dict with recommendation and actions
        """
        result = self.predict_fraud(transaction_data)
        
        if result['risk_level'] == 'CRITICAL':
            recommendation = "BLOCK - Immediate action required"
            actions = [
                "Block transaction immediately",
                "Flag account for review",
                "Contact customer for verification",
                "Escalate to fraud investigation team"
            ]
        elif result['risk_level'] == 'HIGH':
            recommendation = "REVIEW - Manual review required"
            actions = [
                "Hold transaction for manual review",
                "Request additional verification",
                "Monitor account activity"
            ]
        elif result['risk_level'] == 'MEDIUM':
            recommendation = "MONITOR - Enhanced monitoring"
            actions = [
                "Allow transaction",
                "Add to monitoring watchlist",
                "Track for patterns"
            ]
        else:
            recommendation = "APPROVE - Low risk"
            actions = [
                "Approve transaction",
                "Standard processing"
            ]
        
        result['recommendation'] = recommendation
        result['actions'] = actions
        
        return result

print("✅ FraudDetectionAgent class defined!")

# COMMAND ----------

# DBTITLE 1,Initialize Agent
# Initialize the fraud detection agent
print("🤖 Initializing Fraud Detection Agent...\n")

fraud_agent = FraudDetectionAgent(
    model=model,
    feature_cols=feature_cols,
    threshold=0.5
)

print("✅ Fraud Detection Agent initialized!")
print(f"\n🎯 Agent Configuration:")
print(f"  - Model: Random Forest Classifier")
print(f"  - Features: {len(feature_cols)}")
print(f"  - Fraud Threshold: {fraud_agent.threshold}")
print(f"  - Top Risk Factors: {list(fraud_agent.feature_importances.keys())[:5]}")

# COMMAND ----------

# DBTITLE 1,Section 5: Test Agent
# MAGIC %md
# MAGIC ## ✅ Section 5: Test the Fraud Detection Agent
# MAGIC
# MAGIC Test the agent with real transactions from our test set.

# COMMAND ----------

# DBTITLE 1,Test Agent - Legitimate Transaction
print("💳 Testing Agent - Legitimate Transaction\n" + "="*50 + "\n")

# Get a legitimate transaction from test set
legit_idx = X_test[y_test == 0].index[0]
legit_transaction = X_test.loc[legit_idx].to_dict()

print("Transaction Details:")
print(f"  - Amount: ${df.loc[legit_idx, 'amount']:.2f}")
print(f"  - Merchant: {df.loc[legit_idx, 'merchant_category']}")
print(f"  - Hour: {int(df.loc[legit_idx, 'hour'])}:00")
print(f"  - Customer: {df.loc[legit_idx, 'customer_id']}")

# Get prediction
result = fraud_agent.predict_fraud(legit_transaction)

print(f"\n🤖 Agent Prediction:")
print(f"  - Is Fraud: {result['is_fraud']}")
print(f"  - Fraud Probability: {result['fraud_probability']:.4f}")
print(f"  - Risk Level: {result['risk_level']}")
print(f"  - Confidence: {result['confidence']:.4f}")

# Get explanation
explanation = fraud_agent.explain_prediction(legit_transaction)
print(f"\n🔍 Top Risk Factors:")
for i, factor in enumerate(explanation['top_risk_factors'], 1):
    print(f"  {i}. {factor['feature']}: {factor['contribution']:.4f}")

# Get recommendation
recommendation = fraud_agent.get_recommendation(legit_transaction)
print(f"\n✅ Recommendation: {recommendation['recommendation']}")
print(f"\nActions:")
for action in recommendation['actions']:
    print(f"  - {action}")

# COMMAND ----------

# DBTITLE 1,Test Agent - Fraudulent Transaction
print("🚨 Testing Agent - Fraudulent Transaction\n" + "="*50 + "\n")

# Get a fraudulent transaction from test set
fraud_idx = X_test[y_test == 1].index[0]
fraud_transaction = X_test.loc[fraud_idx].to_dict()

print("Transaction Details:")
print(f"  - Amount: ${df.loc[fraud_idx, 'amount']:.2f}")
print(f"  - Merchant: {df.loc[fraud_idx, 'merchant_category']}")
print(f"  - Hour: {int(df.loc[fraud_idx, 'hour'])}:00")
print(f"  - Customer: {df.loc[fraud_idx, 'customer_id']}")

# Get prediction
result = fraud_agent.predict_fraud(fraud_transaction)

print(f"\n🤖 Agent Prediction:")
print(f"  - Is Fraud: {result['is_fraud']}")
print(f"  - Fraud Probability: {result['fraud_probability']:.4f}")
print(f"  - Risk Level: {result['risk_level']}")
print(f"  - Confidence: {result['confidence']:.4f}")

# Get explanation
explanation = fraud_agent.explain_prediction(fraud_transaction)
print(f"\n🔍 Top Risk Factors:")
for i, factor in enumerate(explanation['top_risk_factors'], 1):
    print(f"  {i}. {factor['feature']}: {factor['contribution']:.4f}")

# Get recommendation
recommendation = fraud_agent.get_recommendation(fraud_transaction)
print(f"\n❗ Recommendation: {recommendation['recommendation']}")
print(f"\nActions:")
for action in recommendation['actions']:
    print(f"  - {action}")

# COMMAND ----------

# DBTITLE 1,Test Agent - Batch Predictions
print("📋 Testing Agent - Batch Predictions\n" + "="*50 + "\n")

# Test on a batch of transactions
batch_size = 10
batch_transactions = X_test.head(batch_size)

print(f"Processing {batch_size} transactions...\n")

batch_results = []
for idx in batch_transactions.index:
    transaction = batch_transactions.loc[idx].to_dict()
    result = fraud_agent.predict_fraud(transaction)
    result['actual_fraud'] = bool(y_test.loc[idx])
    result['transaction_id'] = df.loc[idx, 'transaction_id']
    result['amount'] = df.loc[idx, 'amount']
    batch_results.append(result)

# Display results
results_df = pd.DataFrame(batch_results)
print("📊 Batch Prediction Results:\n")
print(results_df[['transaction_id', 'amount', 'fraud_probability', 'risk_level', 'is_fraud', 'actual_fraud']].to_string(index=False))

# Accuracy on batch
correct = sum([r['is_fraud'] == r['actual_fraud'] for r in batch_results])
print(f"\n✅ Batch Accuracy: {correct}/{batch_size} ({correct/batch_size:.1%})")

# COMMAND ----------

# DBTITLE 1,Section 6: Save Model to Unity Catalog
# MAGIC %md
# MAGIC ## 💾 Section 6: Save Model to Unity Catalog
# MAGIC
# MAGIC Register the model in Unity Catalog for production use.

# COMMAND ----------

# DBTITLE 1,Register Model in Unity Catalog
print("💾 Registering model in Unity Catalog...\n")

# Model name in Unity Catalog
model_name = f"{catalog}.{db_schema}.fraud_detection_model"

try:
    # Log model to MLflow with Unity Catalog
    with mlflow.start_run(run_name="fraud_model_registration") as run:
        
        # Create model info dict
        model_info = {
            'model_type': 'RandomForestClassifier',
            'features': feature_cols,
            'threshold': fraud_agent.threshold,
            'metrics': {
                'roc_auc': roc_auc,
                'avg_precision': avg_precision,
                'test_accuracy': (y_pred == y_test).mean()
            }
        }
        
        # Create signature for Unity Catalog registration
        signature = mlflow.models.infer_signature(X_train, y_train)
        input_example = X_train[:5]
        
        # Log model with signature and example (required for UC)
        mlflow.sklearn.log_model(
            model,
            "model",
            registered_model_name=model_name,
            signature=signature,
            input_example=input_example
        )
        
        # Log model info
        mlflow.log_params(model_info)
        
        print(f"✅ Model registered successfully!")
        print(f"\n📁 Model Details:")
        print(f"  - Name: {model_name}")
        print(f"  - Run ID: {run.info.run_id}")
        print(f"  - ROC AUC: {roc_auc:.4f}")
        print(f"  - Features: {len(feature_cols)}")
        
except Exception as e:
    print(f"⚠️ Note: Unity Catalog model registration may not be available in free tier")
    print(f"Error: {str(e)}")
    print(f"\n💾 Model is still saved in MLflow and can be loaded from the run.")

# COMMAND ----------

# DBTITLE 1,Summary and Next Steps
# MAGIC %md
# MAGIC ## ✅ Fraud Detection Agent Complete!
# MAGIC
# MAGIC ### What We've Built:
# MAGIC
# MAGIC 1. ✅ **Data Exploration** - Analyzed 10,000 transactions with 8% fraud rate
# MAGIC 2. ✅ **Feature Engineering** - Created 20+ fraud detection features
# MAGIC 3. ✅ **ML Model Training** - Random Forest classifier with class balancing
# MAGIC 4. ✅ **Model Evaluation** - ROC AUC, precision-recall, confusion matrix
# MAGIC 5. ✅ **Agent Creation** - FraudDetectionAgent class with:
# MAGIC    - Fraud prediction
# MAGIC    - Risk scoring (LOW/MEDIUM/HIGH/CRITICAL)
# MAGIC    - Explanation generation
# MAGIC    - Actionable recommendations
# MAGIC 6. ✅ **Testing** - Validated on real transactions
# MAGIC 7. ✅ **Model Registry** - Saved to MLflow/Unity Catalog
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Agent Capabilities:
# MAGIC
# MAGIC 🤖 **FraudDetectionAgent** can:
# MAGIC * Predict fraud probability for any transaction
# MAGIC * Classify risk level (LOW to CRITICAL)
# MAGIC * Explain predictions with top risk factors
# MAGIC * Provide actionable recommendations (APPROVE/MONITOR/REVIEW/BLOCK)
# MAGIC * Support both single and batch predictions
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Next Steps:
# MAGIC
# MAGIC **Proceed to the next notebook:**
# MAGIC
# MAGIC 👉 **04_credit_agent_development.ipynb**
# MAGIC
# MAGIC In the next notebook, we'll:
# MAGIC * Build a credit risk assessment model
# MAGIC * Create a Credit Risk Agent
# MAGIC * Predict loan approval probability
# MAGIC * Integrate with the fraud agent for comprehensive risk analysis
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 📝 Usage Example:
# MAGIC
# MAGIC ```python
# MAGIC # Initialize agent
# MAGIC fraud_agent = FraudDetectionAgent(model, feature_cols)
# MAGIC
# MAGIC # Predict fraud for a transaction
# MAGIC result = fraud_agent.predict_fraud(transaction_data)
# MAGIC
# MAGIC # Get recommendation
# MAGIC recommendation = fraud_agent.get_recommendation(transaction_data)
# MAGIC ```
# MAGIC
# MAGIC **Your fraud detection agent is ready for production!** 🎉