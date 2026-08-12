# 🚀 Phase 1 Quick Start Guide

## Prerequisites
- ✅ Databricks workspace access
- ✅ Unity Catalog enabled
- ✅ Serverless compute or cluster attached

---

## Step-by-Step Execution

### 1️⃣ Run Existing Notebooks (if not already done)

**Notebook 00:** [00_setup_and_environment](#notebook-1876243331661161)
* Creates catalog `databricks_apps` and schema `finance_ai_platform`
* Run all cells

**Notebook 01:** [01_generate_sample_data](#notebook-1876243331661158)
* Creates sample data tables: `customers`, `transactions`, `loan_applications`
* Run all cells (~30 seconds)

**Notebook 03:** [03_fraud_agent_development](#notebook-1876243331661162)
* Trains fraud detection model
* Registers model: `databricks_apps.finance_ai_platform.fraud_detection_model`
* Run all cells (~2-3 minutes)

**Notebook 04:** [04_credit_agent_development](#notebook-1876243331661159)
* Trains credit risk model
* Registers model: `databricks_apps.finance_ai_platform.credit_risk_model`
* Run all cells (~2-3 minutes)

---

### 2️⃣ Run New Phase 1 Notebooks

**Notebook 07:** [07_create_phase1_tables](#notebook-1433889813100596)
* Creates Unity Catalog tables: `agent_interactions`, `fraud_alerts`
* Inserts sample data
* **Status:** Click to run all cells

**Notebook 08:** [08_deploy_model_endpoints](#notebook-1433889813100597)
* Deploys fraud & credit models to Model Serving
* Creates endpoints: `fraud-detection-endpoint`, `credit-risk-endpoint`
* **Status:** Click to run all cells
* ⚠️ **Wait 10-15 minutes** for endpoints to reach `READY` status

---

### 3️⃣ Configure Frontend

1. **Create `.env` file** in `frontend/` directory:

```bash
# Copy from .env.example
cd /Workspace/Users/mearionline@gmail.com/databricks_apps/databricks/frontend
cp .env.example .env
```

2. **Edit `.env`** with your values:

```bash
# Your Databricks workspace
DATABRICKS_HOST=https://YOUR-WORKSPACE.cloud.databricks.com
DATABRICKS_TOKEN=dapiYOUR_TOKEN_HERE

# Model endpoints (these names are fixed)
FRAUD_MODEL_ENDPOINT=fraud-detection-endpoint
CREDIT_MODEL_ENDPOINT=credit-risk-endpoint

# Genie Space ID (from notebook 02 output)
GENIE_SPACE_ID=your_space_id_here

# Switch to live backend
BACKEND_MODE=live
```

3. **Install dependencies:**

```bash
pip install databricks-sdk mlflow databricks-connect
```

---

### 4️⃣ Test Backend Connection

Run this quick test:

```python
import sys
sys.path.append('/Workspace/Users/mearionline@gmail.com/databricks_apps/databricks/frontend')

from backend import live_backend

# Test connection
agents = live_backend.get_agent_registry()
print(f"✅ Found {len(agents)} agents")

interactions = live_backend.get_recent_interactions(limit=3)
print(f"✅ Retrieved {len(interactions)} recent interactions")

print("\n🎉 Backend connection working!")
```

---

### 5️⃣ Launch Streamlit App

```bash
cd /Workspace/Users/mearionline@gmail.com/databricks_apps/databricks/frontend
streamlit run app.py
```

**Expected output:**
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

---

## ✅ Verification

### Check Tables
```sql
-- Should have 20+ rows
SELECT COUNT(*) FROM databricks_apps.finance_ai_platform.agent_interactions;

-- Should have 15+ rows
SELECT COUNT(*) FROM databricks_apps.finance_ai_platform.fraud_alerts;
```

### Check Endpoints
Go to **Machine Learning > Serving** in Databricks UI:
* `fraud-detection-endpoint` - Status should be **🟢 READY**
* `credit-risk-endpoint` - Status should be **🟢 READY**

### Test Tabs
* **Tab 1:** Should show 6 agents (2 online, 4 offline)
* **Tab 2:** Should show live transactions and fraud alerts
* **Tab 3:** Should show loan applications
* **Tab 4-8:** Should show "NotImplementedError Phase 2" (expected)

---

## 🐛 Common Issues

### Issue: "Module 'backend.live_backend' has no attribute 'query_table'"
**Fix:** The `live_backend.py` file may not have been created. Re-run the file creation step.

### Issue: "Could not initialize Databricks clients"
**Fix:** 
1. Check `.env` file exists and has correct values
2. Verify `DATABRICKS_HOST` starts with `https://`
3. Verify `DATABRICKS_TOKEN` is valid (test in UI)

### Issue: "Table not found: agent_interactions"
**Fix:** Run notebook 07 first

### Issue: "Endpoint not found"
**Fix:** 
1. Run notebook 08
2. Wait 10-15 minutes for deployment
3. Check status in Machine Learning > Serving UI

### Issue: Frontend still shows stub data
**Fix:** Confirm `BACKEND_MODE=live` in `.env` file

---

## 📊 What's Working After Phase 1

| Tab | Feature | Status |
|-----|---------|--------|
| Tab 1 | Agent registry | ✅ Live data |
| Tab 1 | Recent interactions | ✅ Live data |
| Tab 2 | Transaction feed | ✅ Live data |
| Tab 2 | Fraud alerts | ✅ Live data |
| Tab 2 | Score transaction | 🟡 Fallback logic |
| Tab 2 | Investigate | 🟡 Simple narrative |
| Tab 3 | Loan applications | ✅ Live data |
| Tab 3 | Credit score | 🟡 Rule-based |
| Tab 3 | Default prediction | 🟡 Fallback logic |
| Tab 3 | SHAP explanation | 🟡 Mock values |
| Tab 4-8 | All features | ⏳ Phase 2 |

**Legend:**
* ✅ Fully implemented with live Databricks data
* 🟡 Working but using simplified logic (not ML model yet)
* ⏳ Not yet implemented (raises NotImplementedError)

---

## 🎯 Next: Phase 2

Once Phase 1 is verified and working:

1. Choose priority agent:
   * Customer Service (Tab 4)
   * Investment Advisory (Tab 5)
   * Genie Analytics (Tab 7)

2. Create corresponding notebook
3. Implement backend functions in `live_backend.py`
4. Test and iterate

---

**Status:** Ready to execute Phase 1! 🚀

**Estimated Time:** 
* Notebook execution: ~10 minutes
* Endpoint deployment wait: ~15 minutes
* Configuration: ~5 minutes
* **Total: ~30 minutes**
