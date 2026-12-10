import os
import time
import pandas as pd
import streamlit as st

from dotenv import load_dotenv
from agent import build_agent
from database import schema
from seed_data import DB, seed

load_dotenv()

st.set_page_config(
    page_title="LogiTrack AI",
    page_icon="🚚",
    layout="wide"
)

if not DB.exists():
    seed()

st.title("LogiTrack AI")
st.caption("Your intelligent logistics and delivery tracking assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:

    st.header("Logistics Assistant")

    if st.button(
        "＋ New chat",
        type="primary",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    st.success("Local database connected")

    with st.expander("Database schema"):
        st.code(schema(), language="text")

    st.markdown("**Try asking**")

    st.write(
        "• Show delayed shipments by partner\n\n"
        "• Find the latest tracking location of each shipment\n\n"
        "• Calculate total revenue by customer city"
    )

    key = st.text_input(
        "Groq API key",
        type="password",
        value=""
    )

    api_key = key or os.getenv("GROQ_API_KEY", "")


# Render chat messages
def render(m, i):

    with st.chat_message(m["role"]):

        st.markdown(m["content"])

        r = m.get("result")

        if r:

            with st.expander("Generated SQL"):
                st.code(r["sql"], language="sql")

            df = pd.DataFrame(
                r["rows"],
                columns=r["columns"]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"{len(df)} displayed rows · "
                f"{m.get('elapsed', 0):.2f}s"
                + (
                    " · Results capped at 500"
                    if r["truncated"]
                    else ""
                )
            )

            if (
                len(df.columns) == 2
                and 1 < len(df) <= 30
                and pd.api.types.is_numeric_dtype(df.iloc[:, 1])
                and df.iloc[:, 0].is_unique
            ):
                st.bar_chart(
                    df.set_index(df.columns[0]),
                    color="#2563EB"
                )

            st.download_button(
                "Download CSV",
                df.to_csv(index=False),
                "results.csv",
                "text/csv",
                key=f"csv{i}"
            )

        elif m.get("sql"):

            with st.expander("Attempted SQL"):
                st.code(m["sql"], language="sql")


# Display previous conversations
for i, m in enumerate(st.session_state.messages):
    render(m, i)


# Chat input
if q := st.chat_input(
    "Ask about shipments, customers or deliveries..."
):

    if not api_key or api_key == "your_key_here":

        st.error(
            "Enter your Groq API key in the sidebar or .env file."
        )

        st.stop()

    history = [
        {
            "role": m["role"],
            "content": m["content"],
            "sql": (m.get("result") or {}).get("sql", "")
        }
        for m in st.session_state.messages[-10:]
    ]

    m = {
        "role": "user",
        "content": q
    }

    st.session_state.messages.append(m)

    render(m, len(st.session_state.messages) - 1)

    start = time.monotonic()

    with st.spinner("Analyzing your question..."):

        try:

            s = build_agent(api_key=api_key).invoke({
                "question": q,
                "history": history
            })

            m = {
                "role": "assistant",
                "content": s["answer"],
                "result": s.get("result", {}),
                "sql": s.get("sql", ""),
                "elapsed": time.monotonic() - start
            }

        except Exception as e:

            st.exception(e)

            m = {
                "role": "assistant",
                "content": "Agent unavailable. Check the error details."
            }

    st.session_state.messages.append(m)

    render(m, len(st.session_state.messages) - 1)