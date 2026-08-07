import streamlit as st
import pandas as pd


def render(backend):
    st.header("🧠 Genie Analytics Agent")
    st.caption("Custom NL-to-SQL agent")

    sub1, sub2 = st.tabs(["Ask Genie", "Automated Insights"])

    with sub1:
        question = st.text_input("Ask a question about your data", placeholder="What were total sales by region last quarter?")
        if st.button("Ask") and question:
            result = backend.ask_genie(question)
            st.write(result["summary"])
            with st.expander("Generated SQL"):
                st.code(result["sql_query"], language="sql")
            st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True, hide_index=True)

    with sub2:
        st.subheader("Automated Insights")
        for insight in backend.get_automated_insights():
            with st.container(border=True):
                st.markdown(f"**{insight['title']}**")
                st.caption(insight["detail"])
