import asyncio

import streamlit as st

from app.config import get_settings
from app.rag import RAGService


@st.cache_resource
def load_service() -> RAGService:
    return RAGService(get_settings())


st.set_page_config(page_title="Study Abroad RAG Assistant", page_icon="🎓", layout="wide")
st.title("Study Abroad RAG Assistant")
st.caption("Source-grounded consulting Q&A demo")

question = st.text_input(
    "Question",
    value="What documents are required for a UK master's application?",
)
top_k = st.slider("Retrieved sources", min_value=2, max_value=8, value=4)
use_llm = st.checkbox("Use LLM when API key is configured", value=True)

if st.button("Ask", type="primary"):
    service = load_service()
    response = asyncio.run(service.ask(question, top_k=top_k, use_llm=use_llm))
    st.subheader("Answer")
    st.write(response.answer)
    st.caption(f"LLM used: {'yes' if response.used_llm else 'no'}")

    st.subheader("Sources")
    for idx, source in enumerate(response.sources, start=1):
        with st.expander(f"[{idx}] {source.title} · {source.source} · score {source.score:.3f}"):
            st.write(source.content)
