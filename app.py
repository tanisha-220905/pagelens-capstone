import hashlib
import os
from pathlib import Path

import streamlit as st

from core import (parse_document, retrieve, extractive_answer,
                  extractive_summary, generate, generate_gemini)

st.set_page_config(page_title="PageLens", page_icon="📚", layout="wide")
st.title("PageLens")
st.caption("Document analysis and grounded question answering")

def get_key(name):
    key = os.environ.get(name, "")
    if key:
        return key
    try:
        return str(st.secrets.get(name, ""))
    except FileNotFoundError:
        return ""

gemini_key = get_key("GEMINI_API_KEY")
openai_key = get_key("OPENAI_API_KEY")
with st.sidebar:
    st.header("Document")
    upload = st.file_uploader("Upload a PDF or text file", type=["pdf", "txt"])
    st.caption("Use non-confidential documents. Scanned PDFs require OCR first.")
    st.divider()
    st.header("Answer settings")
    modes = ["Offline extraction"]
    if gemini_key:
        modes.append("Gemini generation")
    if openai_key:
        modes.append("OpenAI generation")
    mode = st.selectbox("Answer mode", modes, index=1 if gemini_key else 0)
    use_ai = mode != "Offline extraction"
    if not gemini_key:
        st.caption("For Gemini generation, an administrator can configure GEMINI_API_KEY.")
    if use_ai:
        provider = "Google Gemini" if mode == "Gemini generation" else "OpenAI"
        st.warning(f"Relevant excerpts and your question will be sent to {provider}.")


def generate_answer(question, sources, summary=False):
    if mode == "Gemini generation":
        return generate_gemini(question, sources, gemini_key,
                               os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite"), summary)
    return generate(question, sources, openai_key,
                    os.environ.get("OPENAI_MODEL", "gpt-4o-mini"), summary)

if upload:
    name, data = upload.name, upload.getvalue()
else:
    name = "campus_handbook.txt"
    data = (Path(__file__).parent / "sample" / name).read_bytes()

try:
    chunks = parse_document(data, name)
except Exception as exc:
    st.error(f"Could not read document: {exc}")
    st.stop()

fingerprint = hashlib.sha256(data + name.encode()).hexdigest()
if st.session_state.get("document_id") != fingerprint:
    st.session_state.document_id = fingerprint
    st.session_state.messages = []
    st.session_state.pop("summary_result", None)

with st.container(border=True):
    left, middle, right = st.columns([3, 1, 1])
    left.markdown(f"**{name}**")
    left.caption("Uploaded document" if upload else "Fictional sample document")
    middle.metric("Pages", max(c.page for c in chunks))
    right.metric("Sections", len(chunks))

ask, summary, details = st.tabs(["Ask questions", "Summary", "Document details"])
with ask:
    st.subheader("Ask the document")
    st.caption("Answers use retrieved passages. Open the sources to verify them.")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["text"])
            for source in message.get("sources", []):
                with st.expander(source.label):
                    st.text(source.text)
    question = st.chat_input("Ask a question about this document")
    if question:
        ranked = retrieve(question, chunks)
        sources = [c for c, _ in ranked]
        answer = extractive_answer(question, ranked)
        if use_ai and sources:
            try:
                with st.spinner("Generating a grounded answer"):
                    answer = generate_answer(question, sources)
            except Exception:
                st.warning("Generation failed. Showing an offline answer.")
        st.session_state.messages.extend([
            {"role": "user", "text": question},
            {"role": "assistant", "text": answer, "sources": sources},
        ])
        st.rerun()
    if st.session_state.messages and st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
with summary:
    st.subheader("Document summary")
    if st.button("Generate summary"):
        result = extractive_summary(chunks)
        if use_ai:
            try:
                # Spread a bounded context across the document.
                selected = chunks if len(chunks) <= 8 else [
                    chunks[round(i * (len(chunks)-1) / 7)] for i in range(8)]
                with st.spinner("Generating summary"):
                    result = generate_answer("", selected, summary=True)
                result += "\n\n*Based on selected excerpts.*"
            except Exception:
                st.warning("Generation failed. Showing an offline summary.")
        st.session_state.summary_result = result
    if st.session_state.get("summary_result"):
        st.markdown(st.session_state.summary_result)
with details:
    st.subheader("Extracted sections")
    for chunk in chunks:
        with st.expander(chunk.label):
            st.text(chunk.text)

st.caption("PageLens · Verify answers against the original document.")
