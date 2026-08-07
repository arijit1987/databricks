import streamlit as st
import pandas as pd


def render(backend):
    st.header("💬 Customer Service Agent")
    st.caption("Agent Bricks with tools + ai_extract()")

    sub1, sub2 = st.tabs(["Chatbot", "Account Lookup"])

    with sub1:
        st.subheader("Conversational Assistant")
        if "cs_chat_history" not in st.session_state:
            st.session_state.cs_chat_history = []

        for role, msg in st.session_state.cs_chat_history:
            with st.chat_message(role):
                st.write(msg)

        prompt = st.chat_input("Ask about your account, a transaction, or a product...")
        if prompt:
            st.session_state.cs_chat_history.append(("user", prompt))
            with st.chat_message("user"):
                st.write(prompt)
            reply = backend.send_chat_message("session-1", prompt)
            st.session_state.cs_chat_history.append(("assistant", reply))
            with st.chat_message("assistant"):
                st.write(reply)

    with sub2:
        st.subheader("Account Inquiries")
        account_id = st.text_input("Account ID", value="ACC1234")
        if st.button("Look up account"):
            account = backend.lookup_account(account_id)
            st.json(account)

            st.subheader("Recent Transactions")
            history = backend.get_transaction_history(account_id)
            st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)

            st.subheader("Recommended Products")
            for rec in backend.get_product_recommendations(account_id):
                st.write(f"**{rec['product']}** — {rec['reason']}")
