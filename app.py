
import streamlit as st

from router import route_question

st.set_page_config(
    page_title="AI Education Assistant New",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Education Assistant New")

st.write("Ask any question about Python, SQL, ML or Data Science.")

question = st.text_area(
    "Enter your question:",
    placeholder="Explain Python decorators with practical examples..."
)

if st.button("Generate Answer"):

    if question.strip():

        with st.spinner("Generating your answer..."):

            try:
                answer = route_question(question)

                st.success("Answer Generated Successfully!")

                st.markdown(answer)

            except Exception as e:
                st.error(f"Error: {e}")

    else:
        st.warning("Please enter a question.")
