import streamlit as st
import os
from databricks import sdk

# Page config
st.set_page_config(
    page_title="FinanceAI - Auth Test",
    page_icon="🔐",
    layout="wide"
)

st.title("🔐 FinanceAI Platform - Authentication Test")
st.markdown("Testing service principal + user authentication")
st.markdown("---")

# Service Principal Configuration (for backend operations)
try:
    sp_cfg = sdk.config.Config(
        host=os.getenv("DATABRICKS_HOST"),
        token=os.getenv("DATABRICKS_TOKEN")
    )
    st.success("✅ Service Principal Config Created")
    st.code(f"""
Service Principal:
  Host: {os.getenv("DATABRICKS_HOST", "Not Set")}
  Token: {"Present" if os.getenv("DATABRICKS_TOKEN") else "Missing"}
  HTTP Path: {os.getenv("DATABRICKS_HTTP_PATH", "Not Set")}
""")
except Exception as e:
    st.error(f"❌ Service Principal Config Error: {str(e)}")
    sp_cfg = None

st.markdown("---")

# User Headers (forwarded by Databricks Apps)
st.subheader("👤 User Information from Headers")

with st.expander("🔍 View Headers", expanded=True):
    try:
        # Get user email from forwarded header
        user_email = st.context.headers.get("X-Forwarded-Email")
        
        # Get user access token from forwarded header
        user_token = st.context.headers.get("X-Forwarded-Access-Token")
        
        # Get all headers for debugging
        all_headers = dict(st.context.headers)
        
        if user_email:
            st.success(f"✅ User Email: {user_email}")
        else:
            st.warning("⚠️ X-Forwarded-Email header not found")
        
        if user_token:
            st.success(f"✅ User Token: Present (length: {len(user_token)})")
        else:
            st.warning("⚠️ X-Forwarded-Access-Token header not found")
        
        st.markdown("**All Headers:**")
        for key, value in all_headers.items():
            if 'token' in key.lower() or 'auth' in key.lower():
                st.text(f"{key}: [REDACTED]")
            else:
                st.text(f"{key}: {value}")
                
    except Exception as e:
        st.error(f"❌ Error accessing headers: {str(e)}")
        user_email = None
        user_token = None

st.markdown("---")

# Test Service Principal Access
st.subheader("🧪 Test Service Principal Access")

if st.button("Test SP Connection", type="primary"):
    if sp_cfg:
        try:
            # Try to create a WorkspaceClient with SP config
            w = sdk.WorkspaceClient(config=sp_cfg)
            
            # Simple API call to test authentication
            current_user = w.current_user.me()
            
            st.success(f"✅ Service Principal Connection Successful!")
            st.json({
                "user_name": current_user.user_name,
                "active": current_user.active,
                "id": current_user.id
            })
            
        except Exception as e:
            st.error(f"❌ Service Principal Connection Failed: {str(e)}")
    else:
        st.error("❌ Service Principal config not available")

st.markdown("---")

# Simple Status Display
st.subheader("📊 Status Summary")

col1, col2, col3 = st.columns(3)

with col1:
    if sp_cfg:
        st.metric("Service Principal", "✅ OK", "Configured")
    else:
        st.metric("Service Principal", "❌ Error", "Not configured")

with col2:
    if user_email:
        st.metric("User Email", "✅ OK", user_email[:20] + "...")
    else:
        st.metric("User Email", "❌ Missing", "No header")

with col3:
    if user_token:
        st.metric("User Token", "✅ OK", "Present")
    else:
        st.metric("User Token", "❌ Missing", "No header")

st.markdown("---")

# Footer
st.info("""
**Authentication Pattern:**

1. **Service Principal** (from environment variables)
   - Used for backend operations
   - Configured via app.yaml valueFrom

2. **User Identity** (from X-Forwarded-Email header)
   - User's email address
   - Forwarded by Databricks Apps

3. **User Token** (from X-Forwarded-Access-Token header)
   - User's access token
   - Used for user-specific operations

If you see this page, the app is running!
""")

st.markdown("---")
st.markdown(
    '<div style="text-align: center; color: gray;">'
    'FinanceAI Platform - Authentication Test | Built with Databricks'
    '</div>',
    unsafe_allow_html=True
)
