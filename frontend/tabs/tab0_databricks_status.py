import streamlit as st
import pandas as pd


def render(backend):
    st.header("🔎 Databricks Resource Status")
    st.caption("Checks whether required Databricks resources and services are available.")

    health = backend.get_databricks_health()
    st.subheader("Basic connectivity")
    cols = st.columns(3)
    cols[0].metric("Workspace client", str(health.get("workspace_client", False)))
    cols[1].metric("Spark session", str(health.get("spark_session", False)))
    cols[2].metric("Host configured", str(health.get("host_configured", False)))

    st.markdown("---")
    st.subheader("Tables")
    with st.expander("Check expected Unity Catalog tables"):
        table_results = backend.check_tables()
        df_tables = pd.DataFrame(table_results)
        st.dataframe(df_tables, use_container_width=True)

    st.subheader("Model Serving Endpoints")
    with st.expander("Check model serving endpoints"):
        model_results = backend.check_model_endpoints()
        st.dataframe(pd.DataFrame(model_results), use_container_width=True)

    st.subheader("Genie Analytics")
    genie = backend.check_genie_space()
    st.write(genie)

    st.markdown("---")
    st.info("If many checks show 'not available' or 'unavailable', install/configure the Databricks SDK, set `DATABRICKS_HOST` and `DATABRICKS_TOKEN` in .env, and ensure Java/databricks-connect is installed.")
