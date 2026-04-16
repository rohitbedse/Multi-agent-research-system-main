import streamlit as st
from graph_pipeline import build_graph

st.set_page_config(page_title="AI Research System", layout="wide")

st.title("🧠 Multi-Agent Research System")

topic = st.text_input("Enter Topic")

if st.button("Generate Report"):
    if topic:
        graph = build_graph()

        with st.spinner("Researching..."):
            result = graph.invoke({"topic": topic})

        st.subheader("📄 Final Report")
        st.write(result["writer"])

        st.subheader("🧪 Critic Feedback")
        st.write(result["critic"])
    else:
        st.warning("Please enter a topic.")